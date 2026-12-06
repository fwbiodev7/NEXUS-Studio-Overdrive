"""Headless/offscreen QWebEngineView verification and screenshot capture for NEXUS Studio 4.0."""
import json
import os
import sys
import time
from pathlib import Path

import gc
import psutil
os.environ.setdefault(
    "QTWEBENGINE_CHROMIUM_FLAGS",
    "--disable-extensions --disable-background-networking --disable-gpu-shader-disk-cache "
    "--renderer-process-limit=1 --disk-cache-size=1 --media-cache-size=1 --js-flags=--max-old-space-size=96",
)
from PySide6.QtCore import QTimer, QUrl
from PySide6.QtWebEngineCore import QWebEngineProfile
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.api_server import NexusBackendRuntime, start_api_server


def main() -> int:
    out_dir = ROOT / "docs" / "screenshots_v4"
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    app = QApplication(sys.argv)
    QWebEngineProfile.defaultProfile().setHttpCacheType(QWebEngineProfile.HttpCacheType.NoCache)
    runtime = NexusBackendRuntime(ROOT)
    srv, port = start_api_server(runtime, ROOT / "frontend" / "dist", port=0)
    t_backend = time.perf_counter() - t0

    view = QWebEngineView()
    view.resize(1366, 768)
    # Keep window off-screen so it doesn't disturb user, yet still renders Chromium frames
    view.move(-3200, -3200)
    view.show()

    shots = [
        ("01_command_center_1366x768.png", "Command Center", 1366, 768),
        ("02_pixel_room_1366x768.png", "Pixel Room", 1366, 768),
        ("03_lighting_studio_1366x768.png", "Lighting Studio", 1366, 768),
        ("04_nexus_worlds_1366x768.png", "NEXUS Worlds", 1366, 768),
        ("05_control_center_1366x768.png", "Control Center", 1366, 768),
        ("06_nexus_sync_1366x768.png", "NEXUS Sync", 1366, 768),
        ("07_nexus_bridge_1366x768.png", "NEXUS Bridge", 1366, 768),
        ("08_command_center_1920x1080.png", "Command Center", 1920, 1080),
    ]

    results = {"backend_startup_s": round(t_backend, 3), "screenshots": []}
    t_load_start = time.perf_counter()

    def capture_next(idx: int) -> None:
        if idx >= len(shots):
            proc = psutil.Process(os.getpid())
            py_rss_mb = proc.memory_info().rss / (1024 * 1024)
            children_rss_mb = sum(
                c.memory_info().rss for c in proc.children(recursive=True)
            ) / (1024 * 1024)
            results["python_rss_mb"] = round(py_rss_mb, 2)
            results["webengine_children_rss_mb"] = round(children_rss_mb, 2)
            results["total_rss_mb"] = round(py_rss_mb + children_rss_mb, 2)
            results["device_count"] = len(runtime.dm.all_devices)
            results["controllable_count"] = sum(1 for d in runtime.dm.all_devices if d.controllable)
            print(json.dumps(results, indent=2, ensure_ascii=False))
            srv.shutdown()
            srv.server_close()
            runtime.shutdown()
            view.close()
            app.quit()
            return

        fname, label, w, h = shots[idx]
        view.resize(w, h)
        js = f"""
        (() => {{
            const btns = Array.from(document.querySelectorAll('button'));
            const target = btns.find(b => b.textContent && b.textContent.includes({json.dumps(label)}));
            if (target) {{ target.click(); return true; }}
            return false;
        }})();
        """
        view.page().runJavaScript(js)

        def grab_shot():
            pix = view.grab()
            dest = out_dir / fname
            pix.save(str(dest), "PNG")
            results["screenshots"].append({"file": str(dest), "size": f"{pix.width()}x{pix.height()}"})
            capture_next(idx + 1)

        QTimer.singleShot(450, grab_shot)

    def on_loaded(ok: bool) -> None:
        results["page_loaded"] = ok
        results["ui_load_s"] = round(time.perf_counter() - t_load_start, 3)
        QTimer.singleShot(600, lambda: capture_next(0))

    view.loadFinished.connect(on_loaded)
    view.setUrl(QUrl(f"http://127.0.0.1:{port}/"))
    QTimer.singleShot(25000, app.quit)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
