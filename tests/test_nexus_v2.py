"""Expanded automated test suite for NEXUS RGB 2.0."""
import os
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backends.base import BackendInterface
from backends.native_hid.win_hid import HidInterfaceInfo
from backends.openrgb.backend import OpenRgbDeviceController, _pack_pkt
from core.capability_manager.models import (
    ApplyStatus,
    CapabilityState,
    DeviceCapabilities,
    DeviceInfo,
    RgbColor,
    SpatialNode,
    ZoneInfo,
)
from core.device_manager.manager import DeviceManager
from core.i18n.pt_br import translate_cap, translate_status
from core.integrations.managers import OpenRgbManager, SignalRgbConflictManager
from core.effects.library import EFFECT_LIBRARY, evaluate_effect
from core.effects.studio import StudioLayer, StudioPresetStore, StudioScene, blend_colors, evaluate_scene
from core.lighting_engine.engine import EFFECT_NAMES, LightingEngine, compute_effect_color
from core.profiles.presets import ProfileManager
from devices.elg_kaus.device import ElgKausController
from devices.elg_kaus.protocol import KAUS_PID_24G, KAUS_REPORT_LEN, KAUS_USAGE_PAGE, KAUS_VID, build_button_map_packet


class MockTransport:
    def __init__(self, fail_write: bool = False):
        self.is_open = False
        self.written = []
        self.fail_write = fail_write

    def open(self) -> bool:
        self.is_open = True
        return True

    def close(self) -> None:
        self.is_open = False

    def write_output_report(self, payload: bytes) -> int:
        if self.fail_write:
            raise OSError("Simulated disconnect")
        self.written.append(payload)
        return len(payload)


def _kaus_iface():
    return HidInterfaceInfo(
        vid=KAUS_VID, pid=KAUS_PID_24G, version=0x0212, mi="MI_02", col="COL02",
        usage_page=KAUS_USAGE_PAGE, usage=0, input_len=33, output_len=KAUS_REPORT_LEN,
        feature_len=0, manufacturer="Telink", product="MAPLE AGIT MOUSE", path="mock://kaus",
    )


def test_hex_and_color_validation():
    c = RgbColor.from_hex("#00ff66")
    assert c.to_hex() == "#00FF66"
    assert c.scaled(50) == RgbColor(0, 127, 51)
    with pytest.raises(ValueError):
        RgbColor.from_hex("bad")
    with pytest.raises(ValueError):
        RgbColor(256, 0, 0)


def test_kaus_dpi_system_and_disconnect_handling():
    tr = MockTransport()
    ctrl = ElgKausController(_kaus_iface(), transport=tr)
    r1 = ctrl.apply_dpi([800, 1600, 2400, 3200], 1)
    r2 = ctrl.apply_system_settings(lod=2)
    assert r1.status == ApplyStatus.SENT and r2.status == ApplyStatus.SENT
    assert len(tr.written) == 2

    tr_fail = MockTransport(fail_write=True)
    ctrl_fail = ElgKausController(_kaus_iface(), transport=tr_fail)
    r_fail = ctrl_fail.apply_mode(1)
    assert r_fail.status == ApplyStatus.FAILED


def test_profiles_crud_and_spatial_persistence(tmp_path):
    pm = ProfileManager(tmp_path / "profiles")
    presets = pm.list_presets()
    names = {p.name for p in presets}
    assert {"Deus das Histórias", "Gothic Eclipse", "Cyberpunk", "Arcane", "Stealth", "Pure White", "Frost", "Inferno"}.issubset(names)

    custom = pm.save_custom("Meu Verde", "#00FF66", "#7CFFB2", 95, 40, "static")
    assert custom.preset_id == "meu_verde"
    dup = pm.duplicate_preset("meu_verde", "Meu Verde Copy")
    assert dup.preset_id == "meu_verde_copy"
    assert pm.delete_preset("meu_verde_copy")
    assert not pm.delete_preset("deus_das_historias")  # builtins protected

    nodes = {"dev1": SpatialNode("dev1", 0.2, 0.3, 0.2, 0.3)}
    pm.save_spatial_layout(nodes)
    loaded = pm.load_spatial_layout()
    assert loaded["dev1"].x == pytest.approx(0.2)


def test_effects_computation_and_realtime_guard():
    p, s = RgbColor(0, 255, 102), RgbColor(124, 255, 178)
    for eid, _ in EFFECT_NAMES:
        col = compute_effect_color(eid, p, s, 1.25, 50, 0.4)
        assert isinstance(col, RgbColor)

    class FailingBackend(BackendInterface):
        @property
        def name(self): return "failing"
        @property
        def status(self): return "unavailable"
        def discover(self): return []
        def shutdown(self): pass

    dm = DeviceManager([FailingBackend()])
    dm.refresh()
    eng = LightingEngine(dm)
    res = eng.start_effect("wave", p, s)
    assert all(r.status == ApplyStatus.UNSUPPORTED for r in res)
    eng.stop_effect()


def test_openrgb_zone_packet_and_i18n():
    class FakeSock:
        def __init__(self): self.sent = []
        def sendall(self, data): self.sent.append(data)

    sock = FakeSock()
    info = DeviceInfo(
        device_id="openrgb_1", name="ASUS TUF", category="motherboard", backend="openrgb",
        connection="USB", connected=True, controllable=True,
        capabilities=DeviceCapabilities(static_color=CapabilityState.SUPPORTED, custom_rgb=CapabilityState.SUPPORTED, realtime_direct=CapabilityState.SUPPORTED),
        zones=["Aura Mainboard", "ARGB1"],
        zone_details=[ZoneInfo(0, "Aura Mainboard", 4), ZoneInfo(1, "ARGB1", 12)],
    )
    ctrl = OpenRgbDeviceController(1, info, 16, lambda: sock)
    res = ctrl.apply_zone_color(1, RgbColor(0, 255, 102), 100)
    assert res.status == ApplyStatus.SENT
    assert len(sock.sent) == 2
    assert translate_status("sent") == "ENVIADO"
    assert translate_cap("supported") == "Suportado"


def test_managers_read_only():
    om = OpenRgbManager(port=65500)
    assert not om.is_server_reachable(timeout=0.1)
    assert om.stop_managed_server()["ok"] is False
    sm = SignalRgbConflictManager()
    assert len(sm.affected_devices()) >= 2


def test_expanded_library_studio_and_kaus_buttons(tmp_path):
    assert len(EFFECT_LIBRARY) >= 40
    dl = [e for e in EFFECT_LIBRARY if e.category == "Coleção DARKLIGHT"]
    assert len(dl) == 6
    for e in EFFECT_LIBRARY:
        pal = [RgbColor.from_hex(h) for h in e.palette]
        c = evaluate_effect(e.effect_id, pal, 1.5, e.default_speed or 50, 0.3, 0.7)
        assert isinstance(c, RgbColor)

    b = blend_colors(RgbColor(10, 20, 30), RgbColor(100, 200, 50), "add", 0.5)
    assert b == RgbColor(60, 120, 55)

    store = StudioPresetStore(tmp_path / "studio")
    scenes = store.list_scenes()
    assert len(scenes) >= 1
    c_scene = evaluate_scene(scenes[0], 2.0, 0.5, 0.5)
    assert isinstance(c_scene, RgbColor)

    pkt = build_button_map_packet([0x00011000, 0x00021000, 0x00041000, 0x00101000, 0x00081000])
    assert len(pkt) == 33 and pkt[:4] == b"\x0c\x08\x14\x00"
    tr = MockTransport()
    ctrl = ElgKausController(_kaus_iface(), transport=tr)
    res = ctrl.apply_buttons([0x00011000, 0x00021000, 0x00041000, 0x00101000, 0x00081000])
    assert res.status == ApplyStatus.SENT
