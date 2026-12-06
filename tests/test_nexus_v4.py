"""Unit and API tests for NEXUS Studio 4.0 Overdrive."""
import json
from pathlib import Path
from urllib.request import Request, urlopen

from app.api_server import NexusBackendRuntime, start_api_server
from core.bridge.esp32_sim import BRIDGE_MAGIC, NexusBridgeSimulator, encode_bridge_frame
from core.capability_manager.models import ApplyResult, ApplyStatus, CapabilityState, DeviceCapabilities, DeviceInfo, RgbColor
from core.device_manager.manager import DeviceManager
from core.effects.library import EFFECT_LIBRARY
from core.sync.policy import SyncPolicy, SyncPolicyManager
from core.worlds.themes import NEXUS_WORLDS


def test_overdrive_assets_complete():
    assets = Path(__file__).resolve().parent.parent / "frontend" / "public" / "assets"
    assert (assets / "pixel-room.webp").stat().st_size > 10_000
    assert (assets / "nyx-mascot.png").stat().st_size > 2_000
    for w in NEXUS_WORLDS:
        p = assets / "worlds" / f"{w.world_id}.webp"
        assert p.is_file() and p.stat().st_size > 500, f"Missing world banner: {w.world_id}"
    for e in EFFECT_LIBRARY:
        p = assets / "effects" / f"{e.effect_id}.webp"
        assert p.is_file() and p.stat().st_size > 200, f"Missing effect thumb: {e.effect_id}"
    for hw in ("mouse", "keyboard", "mobo", "ram", "gpu", "esp32"):
        assert (assets / "hardware" / f"{hw}.png").is_file()


def test_bridge_simulator_5v_safety_and_brg3_packet():
    sim = NexusBridgeSimulator()

    # 12V RGB must be blocked on 5V ARGB header
    blocked = sim.set_channel_color(0, RgbColor(0, 255, 102), brightness=100, voltage="12V_RGB")
    assert blocked["ok"] is False
    assert "12V" in str(blocked["message"])

    # Valid 5V ARGB green emerald
    ok = sim.set_channel_color(0, RgbColor(0, 255, 102), brightness=100, voltage="5V_ARGB")
    assert ok["ok"] is True
    frame = encode_bridge_frame(0, RgbColor(0, 255, 102), 100, 30)
    assert frame.startswith(BRIDGE_MAGIC)
    assert len(frame) == 10
    assert frame[-1] == (sum(frame[:-1]) & 0xFF)
    assert ok["frame"] == frame.hex(" ").upper()

    # Current limit protection: 60 LEDs at full white 100% = 3600mA > 2500mA
    sim.channels[0].led_count = 60
    over = sim.set_channel_color(0, RgbColor(255, 255, 255), brightness=100, voltage="5V_ARGB")
    assert over["ok"] is False
    assert "corrente" in str(over["message"]).lower()


def test_nexus_worlds_collections_and_count():
    collections = {w.collection for w in NEXUS_WORLDS}
    assert collections == {"DARKLIGHT", "Cyberpunk", "Cósmica", "Natural", "Minimalista", "Retro Pixel"}
    assert len(NEXUS_WORLDS) == 37
    assert len({w.world_id for w in NEXUS_WORLDS}) == 37


class _DummyController:
    def __init__(self, info: DeviceInfo):
        self.info = info
        self.calls: list[str] = []

    def apply_color(self, color: RgbColor, brightness: int = 100) -> ApplyResult:
        self.calls.append(f"color:{color.to_hex()}:{brightness}")
        return ApplyResult(ApplyStatus.SENT, "ok", self.info.device_id)

    def apply_mode(self, mode_id: int, brightness: int = 100, speed: int = 50, color=None) -> ApplyResult:
        self.calls.append(f"mode:{mode_id}")
        return ApplyResult(ApplyStatus.SENT, "ok", self.info.device_id)

    def turn_off_lighting(self) -> ApplyResult:
        self.calls.append("off")
        return ApplyResult(ApplyStatus.SENT, "ok", self.info.device_id)


def test_sync_policy_manager():
    dm = DeviceManager([])
    dev_rt = DeviceInfo(
        device_id="rt_1",
        name="ASUS TUF",
        category="Placa-mãe",
        backend="OpenRGB",
        connection="SDK",
        controllable=True,
        capabilities=DeviceCapabilities(realtime_direct=CapabilityState.SUPPORTED, custom_rgb=CapabilityState.SUPPORTED),
    )
    dev_kaus = DeviceInfo(
        device_id="kaus_1",
        name="ELG KAUS",
        category="Mouse",
        backend="NativeHID",
        connection="2.4GHz",
        controllable=True,
        capabilities=DeviceCapabilities(realtime_direct=CapabilityState.UNSUPPORTED, custom_rgb=CapabilityState.UNSUPPORTED),
    )
    c_rt = _DummyController(dev_rt)
    c_kaus = _DummyController(dev_kaus)
    dm._controllers = {"rt_1": c_rt, "kaus_1": c_kaus}

    mgr = SyncPolicyManager()
    assert mgr.get_policy("rt_1", True) == SyncPolicy.SYNC_FULL
    assert mgr.get_policy("kaus_1", False) == SyncPolicy.KEEP_CURRENT

    mgr.set_policy("kaus_1", SyncPolicy.NATIVE_EQUIVALENT)
    mgr.set_policy("rt_1", SyncPolicy.TURN_OFF)

    res = mgr.apply_global_with_policies(dm, RgbColor(0, 255, 102), 80)
    assert len(res) == 2
    assert c_rt.calls == ["off"]
    assert c_kaus.calls == ["mode:1"]

    mgr.set_policy("rt_1", SyncPolicy.EXCLUDE)
    res2 = mgr.apply_global_with_policies(dm, RgbColor(0, 255, 102), 80)
    assert res2[0].status == ApplyStatus.PREVIEW
    assert c_rt.calls == ["off"]


def test_v4_api_server_endpoints():
    root = Path(__file__).resolve().parent.parent
    runtime = NexusBackendRuntime(root)
    srv, port = start_api_server(runtime, root / "frontend" / "dist", port=0)
    base = f"http://127.0.0.1:{port}"
    try:
        with urlopen(f"{base}/api/state", timeout=5) as resp:
            assert resp.status == 200
            state = json.loads(resp.read().decode("utf-8"))
            assert state["app"] == "NEXUS STUDIO 4.0 — PROJECT OVERDRIVE"
            assert len(state["worlds"]) == 37

        with urlopen(f"{base}/api/metrics", timeout=5) as resp:
            assert resp.status == 200
            metrics = json.loads(resp.read().decode("utf-8"))
            assert "cpu_percent" in metrics
            assert "ram_percent" in metrics

        req_bridge = Request(
            f"{base}/api/bridge/color",
            data=json.dumps({"channel_id": 0, "hex": "#00FF66", "brightness": 90, "voltage": "5V_ARGB"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req_bridge, timeout=5) as resp:
            out = json.loads(resp.read().decode("utf-8"))
            assert out["ok"] is True
            assert out["frame"].startswith("42 52 47 33")  # "BRG3"

        req_pol = Request(
            f"{base}/api/sync/policy",
            data=json.dumps({"device_id": "test_dev", "policy": "exclude"}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req_pol, timeout=5) as resp:
            out = json.loads(resp.read().decode("utf-8"))
            assert out["ok"] is True
            assert resp.headers.get("X-Content-Type-Options") == "nosniff"
            assert resp.headers.get("X-Frame-Options") == "DENY"

        # Security: reject foreign Origin (CSRF) & DNS rebinding Host
        from urllib.error import HTTPError

        for bad_hdrs in (
            {"Origin": "https://evil.example"},
            {"Host": "evil.example:6742"},
            {"Sec-Fetch-Site": "cross-site"},
        ):
            bad_req = Request(f"{base}/api/state", headers=bad_hdrs, method="GET")
            try:
                urlopen(bad_req, timeout=5)
                raise AssertionError(f"Expected 403 for {bad_hdrs}")
            except HTTPError as err:
                assert err.code == 403

        # Security: path traversal cannot escape dist_dir
        with urlopen(f"{base}/../../Windows/win.ini", timeout=5) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            assert "[fonts]" not in body.lower()
    finally:
        srv.shutdown()
        srv.server_close()
        runtime.shutdown()
