"""Automated unit tests (mocked hardware) for NEXUS RGB & ELG KAUS module."""
import sys
from pathlib import Path
from typing import List, Optional

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backends.base import BackendInterface, DeviceController
from backends.native_hid.win_hid import HidInterfaceInfo
from backends.openrgb.backend import _pack_pkt
from core.capability_manager.models import ApplyResult, ApplyStatus, CapabilityState, RgbColor
from core.device_manager.manager import DeviceManager
from core.lighting_engine.engine import LightingEngine
from core.profiles.presets import ProfileManager
from devices.elg_kaus.device import ElgKausController, is_valid_kaus_config_interface
from devices.elg_kaus.protocol import (
    KAUS_PID_24G,
    KAUS_PID_USB,
    KAUS_REPORT_LEN,
    KAUS_USAGE_PAGE,
    KAUS_VID,
    build_dpi_packet,
    build_lighting_mode_packet,
    build_query_packet,
    build_system_packet,
)


class MockTransport:
    def __init__(self):
        self.is_open = False
        self.written: List[bytes] = []

    def open(self) -> bool:
        self.is_open = True
        return True

    def close(self) -> None:
        self.is_open = False

    def write_output_report(self, payload: bytes) -> int:
        self.written.append(payload)
        return len(payload)


def _make_iface(vid=KAUS_VID, pid=KAUS_PID_24G, usage_page=KAUS_USAGE_PAGE, usage=0, out_len=KAUS_REPORT_LEN):
    return HidInterfaceInfo(
        vid=vid, pid=pid, version=0x0212, mi="MI_02", col="COL02",
        usage_page=usage_page, usage=usage, input_len=33, output_len=out_len,
        feature_len=0, manufacturer="Telink", product="MAPLE AGIT MOUSE", path="mock://kaus",
    )


def test_kaus_interface_safety_validator():
    assert is_valid_kaus_config_interface(_make_iface(pid=KAUS_PID_USB))
    assert is_valid_kaus_config_interface(_make_iface(pid=KAUS_PID_24G))
    assert not is_valid_kaus_config_interface(_make_iface(vid=0x1234))
    assert not is_valid_kaus_config_interface(_make_iface(usage_page=0x0001))  # mouse cursor endpoint
    assert not is_valid_kaus_config_interface(_make_iface(usage_page=0xFFEF))  # COL01
    assert not is_valid_kaus_config_interface(_make_iface(out_len=64))


def test_kaus_protocol_packets():
    q = build_query_packet()
    assert len(q) == 33 and q[:3] == b"\x0c\x1f\xff"

    m = build_lighting_mode_packet(6)
    assert len(m) == 33 and m[:6] == b"\x0c\x21\x0b\x00\x00\x06"

    dpi = build_dpi_packet([800, 1600, 2400, 3200], active_index=1)
    assert len(dpi) == 33 and dpi[:6] == b"\x0c\x63\x10\x00\x06\x01"
    assert dpi[6:8] == (800).to_bytes(2, "little")

    sys_pkt = build_system_packet()
    assert len(sys_pkt) == 33 and sys_pkt[:4] == b"\x0c\x61\x0b\x00"


def test_kaus_controller_honest_rgb_and_mode():
    tr = MockTransport()
    ctrl = ElgKausController(_make_iface(), transport=tr)
    assert ctrl.info.capabilities.custom_rgb == CapabilityState.UNSUPPORTED
    res_color = ctrl.apply_color(RgbColor.from_hex("#00FF66"))
    assert res_color.status == ApplyStatus.UNSUPPORTED
    assert len(tr.written) == 0  # Must NOT write unsupported color packets

    res_mode = ctrl.apply_mode(0)
    assert res_mode.status == ApplyStatus.SENT
    assert len(tr.written) == 1
    assert tr.written[0][:6] == b"\x0c\x21\x0b\x00\x00\x00"


def test_cross_backend_deduplication_and_engine(tmp_path):
    class FakeBackend(BackendInterface):
        def __init__(self, bname, ctrls):
            self._name = bname
            self._ctrls = ctrls
        @property
        def name(self): return self._name
        @property
        def status(self): return "active"
        def discover(self): return self._ctrls
        def shutdown(self): pass

    c1 = ElgKausController(_make_iface(), transport=MockTransport())
    c2 = ElgKausController(_make_iface(), transport=MockTransport())
    dm = DeviceManager(backends=[FakeBackend("b1", [c1]), FakeBackend("b2", [c2])])
    dm.refresh()
    assert len(dm.controllers) == 1
    assert any("Duplicate hardware" in w for w in dm.warnings)

    pm = ProfileManager(tmp_path / "profiles")
    presets = pm.list_presets()
    assert any(p.name == "Deus das Histórias" and p.primary_hex == "#00FF66" for p in presets)

    eng = LightingEngine(dm)
    results = eng.apply_global_color(RgbColor.from_hex("#00FF66"))
    assert any(r.device_id == c1.info.device_id and r.status == ApplyStatus.UNSUPPORTED for r in results)


def test_openrgb_packet_framing():
    pkt = _pack_pkt(0, 40, b"\x03\x00\x00\x00")
    assert pkt[:4] == b"ORGB" and len(pkt) == 20
