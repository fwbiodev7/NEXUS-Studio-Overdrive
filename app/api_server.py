"""Lightweight local HTTP+JSON API server for NEXUS Studio 4.0 Overdrive."""
from dataclasses import asdict
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import threading
from typing import Any, Dict, Optional

from backends.native_hid.backend import NativeHidBackend
from backends.openrgb.backend import OpenRgbBackend
from backends.windows_dynamic_lighting.backend import WindowsDynamicLightingBackend
from core.bridge.esp32_sim import NexusBridgeSimulator
from core.capability_manager.models import ApplyStatus, RgbColor
from core.device_manager.manager import DeviceManager
from core.effects.library import EFFECT_LIBRARY
from core.effects.studio import StudioPresetStore
from core.integrations.managers import OpenRgbManager, SignalRgbConflictManager
from core.lighting_engine.engine import LightingEngine
from core.performance.monitor import HardwareMonitor
from core.profiles.presets import ProfileManager
from core.sync.policy import SyncPolicy, SyncPolicyManager
from core.worlds.themes import NEXUS_WORLDS


class NexusBackendRuntime:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.dm = DeviceManager([NativeHidBackend(), OpenRgbBackend(), WindowsDynamicLightingBackend()])
        self.engine = LightingEngine(self.dm)
        self.profiles = ProfileManager(root_dir / "profiles")
        self.studio_store = StudioPresetStore(root_dir / "profiles" / "studio")
        self.monitor = HardwareMonitor()
        self.policies = SyncPolicyManager()
        self.bridge = NexusBridgeSimulator()
        self.openrgb_mgr = OpenRgbManager()
        self.signal_mgr = SignalRgbConflictManager(root_dir / "research" / "signalrgb_state.txt")
        self.dm.refresh()

    def get_state(self) -> Dict[str, Any]:
        devs = self.dm.all_devices
        pols = self.policies.all_policies(self.dm)
        return {
            "app": "NEXUS STUDIO 4.0 — PROJECT OVERDRIVE",
            "slogan": "Your hardware. Your rules.",
            "devices": [
                {
                    "device_id": d.device_id,
                    "name": d.name,
                    "category": d.category,
                    "backend": d.backend,
                    "connection": d.connection,
                    "controllable": d.controllable,
                    "hardware_key": d.hardware_key,
                    "zones": d.zones,
                    "capabilities": d.capabilities.to_dict(),
                    "notes": d.notes,
                    "policy": pols.get(d.device_id, "keep_current"),
                }
                for d in devs
            ],
            "warnings": self.dm.warnings,
            "backends": {b.name: b.status for b in self.dm.backends},
            "worlds": [asdict(w) for w in NEXUS_WORLDS],
            "effects": [asdict(e) for e in EFFECT_LIBRARY],
            "bridge": self.bridge.snapshot(),
            "openrgb_reachable": self.openrgb_mgr.is_server_reachable(),
            "signalrgb_status": self.signal_mgr.query_service_status(),
        }

    def shutdown(self) -> None:
        self.engine.stop_effect()
        self.monitor.shutdown()
        self.dm.shutdown()


def start_api_server(runtime: NexusBackendRuntime, dist_dir: Path, port: int = 0) -> tuple[ThreadingHTTPServer, int]:
    dist_root = dist_dir.resolve()
    max_body_bytes = 65536

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            pass

        def _is_trusted_request(self) -> bool:
            srv_port = self.server.server_address[1]
            allowed_hosts = {f"127.0.0.1:{srv_port}", f"localhost:{srv_port}"}
            host = (self.headers.get("Host") or "").strip().lower()
            if host and host not in allowed_hosts:
                return False
            origin = (self.headers.get("Origin") or "").strip().lower()
            if origin and origin not in {f"http://{h}" for h in allowed_hosts}:
                return False
            sec_site = (self.headers.get("Sec-Fetch-Site") or "").strip().lower()
            if sec_site and sec_site not in {"same-origin", "none"}:
                return False
            return True

        def _send_security_headers(self) -> None:
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self';",
            )

        def _send_json(self, payload: Any, code: int = 200) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self._send_security_headers()
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
                pass

        def _read_json(self) -> Dict[str, Any]:
            n = int(self.headers.get("Content-Length", "0"))
            if n < 0 or n > max_body_bytes:
                raise ValueError("Payload size out of allowed bounds (max 64KB).")
            raw = self.rfile.read(n) if n > 0 else b"{}"
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("JSON body must be an object.")
            return data

        def do_OPTIONS(self) -> None:
            if not self._is_trusted_request():
                return self._send_json({"error": "Forbidden"}, 403)
            self.send_response(HTTPStatus.NO_CONTENT)
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self._send_security_headers()
            self.end_headers()

        def do_GET(self) -> None:
            if not self._is_trusted_request():
                return self._send_json({"error": "Forbidden"}, 403)
            path = self.path.split("?")[0]
            if path == "/api/state":
                return self._send_json(runtime.get_state())
            if path == "/api/metrics":
                return self._send_json(asdict(runtime.monitor.sample()))
            if path == "/api/refresh":
                runtime.dm.refresh()
                return self._send_json(runtime.get_state())
            if path == "/api/diagnostics":
                return self._send_json(runtime.get_state())

            # Serve built frontend static files (strictly confined to dist_root)
            rel = "index.html" if path == "/" else path.lstrip("/")
            fpath = (dist_root / rel).resolve()
            if not fpath.is_relative_to(dist_root) or not fpath.is_file():
                fpath = dist_root / "index.html"
            if fpath.is_file():
                data = fpath.read_bytes()
                ctype, _ = mimetypes.guess_type(str(fpath))
                if fpath.suffix.lower() == ".webp":
                    ctype = "image/webp"
                self.send_response(200)
                self.send_header("Content-Type", ctype or "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self._send_security_headers()
                self.end_headers()
                try:
                    self.wfile.write(data)
                except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
                    pass
            else:
                self._send_json({"error": "Frontend dist not built"}, 404)

        def do_POST(self) -> None:
            if not self._is_trusted_request():
                return self._send_json({"error": "Forbidden"}, 403)
            path = self.path.split("?")[0]
            try:
                body = self._read_json()
                if path == "/api/lighting/global":
                    c = RgbColor.from_hex(body.get("hex", "#00FF66"))
                    b = int(body.get("brightness", 100))
                    runtime.engine.stop_effect()
                    res = runtime.policies.apply_global_with_policies(runtime.dm, c, b)
                    return self._send_json({"results": [asdict(r) for r in res]})
                if path == "/api/lighting/off":
                    res = runtime.engine.turn_off_all()
                    return self._send_json({"results": [asdict(r) for r in res]})
                if path == "/api/lighting/effect":
                    eid = body.get("effect_id", "dl_deus_das_historias")
                    eff = next((e for e in EFFECT_LIBRARY if e.effect_id == eid), EFFECT_LIBRARY[0])
                    pal = [RgbColor.from_hex(h) for h in eff.palette]
                    res = runtime.engine.start_effect(eff.effect_id, pal[0], pal[1] if len(pal) > 1 else RgbColor(0, 0, 0), int(body.get("brightness", 100)), eff.default_speed or 50)
                    return self._send_json({"results": [asdict(r) for r in res]})
                if path == "/api/sync/policy":
                    runtime.policies.set_policy(body["device_id"], SyncPolicy(body["policy"]))
                    return self._send_json({"ok": True})
                if path == "/api/kaus/mode":
                    ctrl = next((c for c in runtime.dm.controllers.values() if c.info.device_id.startswith("elg_kaus")), None)
                    if not ctrl:
                        return self._send_json({"ok": False, "message": "ELG KAUS não conectado."})
                    res = ctrl.apply_mode(int(body.get("mode_id", 0)))
                    return self._send_json({"ok": res.status == ApplyStatus.SENT, "result": asdict(res)})
                if path == "/api/kaus/dpi":
                    ctrl = next((c for c in runtime.dm.controllers.values() if c.info.device_id.startswith("elg_kaus")), None)
                    if not ctrl:
                        return self._send_json({"ok": False, "message": "ELG KAUS não conectado."})
                    res = ctrl.apply_dpi(body["stages"], int(body["active_index"]))
                    return self._send_json({"ok": res.status == ApplyStatus.SENT, "result": asdict(res)})
                if path == "/api/bridge/color":
                    c = RgbColor.from_hex(body.get("hex", "#00FF66"))
                    out = runtime.bridge.set_channel_color(int(body.get("channel_id", 0)), c, int(body.get("brightness", 100)), body.get("voltage", "5V_ARGB"))
                    return self._send_json(out)
                return self._send_json({"error": "Not found"}, 404)
            except Exception as exc:
                return self._send_json({"error": str(exc)}, 400)

    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    actual_port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True, name="NexusApiServer")
    t.start()
    return srv, actual_port
