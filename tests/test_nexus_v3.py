"""NEXUS Studio 3.0 automated test suite & benchmark."""
import json
import sys
import time
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.capability_manager.models import RgbColor
from core.effects.library import EFFECT_LIBRARY, evaluate_effect
from core.effects.studio import (
    Keyframe,
    StudioLayer,
    StudioScene,
    TimelineClip,
    apply_curve,
    blend_colors,
    evaluate_scene,
)
from core.library.manager import export_nexusfx, import_nexusfx, migrate_v2_profiles
from core.performance.monitor import HardwareMonitor
from core.plugins.base import NexusPlugin, PluginMetadata, PluginRegistry
from core.sync.manager import GamingSyncWatcher, thermal_color
from ui.pixel_sprites import render_pixel_sprite
from ui.pixel_themes import PIXEL_THEMES, build_theme_qss


def test_effect_determinism_and_count():
    assert len(EFFECT_LIBRARY) == 62
    for e in EFFECT_LIBRARY:
        pal = [RgbColor.from_hex(h) for h in e.palette]
        c1 = evaluate_effect(e.effect_id, pal, 2.5, 45, 0.3, 0.7, 30.0, e.seed)
        c2 = evaluate_effect(e.effect_id, pal, 2.5, 45, 0.3, 0.7, 30.0, e.seed)
        assert c1 == c2


def test_timeline_keyframes_curves_and_7_blends():
    for curve in ("linear", "ease_in", "ease_out", "ease_in_out", "smoothstep"):
        assert apply_curve(0.0, curve) == pytest.approx(0.0)
        assert apply_curve(1.0, curve) == pytest.approx(1.0)

    a, b = RgbColor(100, 150, 200), RgbColor(50, 80, 120)
    for mode in ("normal", "add", "screen", "multiply", "overlay", "max", "min"):
        out = blend_colors(a, b, mode, 0.5)
        assert isinstance(out, RgbColor)

    clip = TimelineClip("c1", 0.0, 5.0, "wave", ["#00FF66", "#001B10"], [Keyframe(0.0, 0.1, 20, "linear"), Keyframe(5.0, 0.9, 60, "smoothstep")])
    layer = StudioLayer("l1", "Test", "wave", ["#00FF66"], "normal", 1.0, 50, clips=[clip])
    scene = StudioScene("s1", "Scene", [layer], duration_sec=5.0, loop=True)
    assert isinstance(evaluate_scene(scene, 2.5, 0.4, 0.5), RgbColor)


def test_nexusfx_and_v2_migration(tmp_path):
    eff = EFFECT_LIBRARY[0]
    fx_path = export_nexusfx(eff, tmp_path / "sample.nexusfx")
    loaded = import_nexusfx(fx_path)
    assert loaded.effect_id == eff.effect_id and loaded.palette == eff.palette

    bad = tmp_path / "bad.nexusfx"
    bad.write_text('{"format": "unknown"}', encoding="utf-8")
    with pytest.raises(ValueError):
        import_nexusfx(bad)

    pdir = tmp_path / "profiles"
    pdir.mkdir()
    (pdir / "v2.json").write_text('{"preset_id": "v2", "name": "V2"}', encoding="utf-8")
    assert migrate_v2_profiles(pdir) == 1
    assert json.loads((pdir / "v2.json").read_text(encoding="utf-8"))["schema_version"] == "3.0"


def test_plugin_registry_security():
    reg = PluginRegistry()

    class Untrusted(NexusPlugin):
        @property
        def metadata(self): return PluginMetadata("ext", "Ext", "1.0", "X", trusted_builtin=False)
        def initialize(self): return True
        def read_state(self): return {}
        def shutdown(self): pass

    with pytest.raises(PermissionError):
        reg.register(Untrusted())


def test_hardware_monitor_and_sync():
    mon = HardwareMonitor()
    snap = mon.sample()
    assert 0.0 <= snap.cpu_percent <= 100.0
    assert snap.ram_total_gb > 0
    mon.shutdown()

    assert thermal_color(35.0) == RgbColor(0, 232, 120)
    assert thermal_color(85.0) == RgbColor(239, 98, 107)
    w = GamingSyncWatcher({"nonexistent_game_xyz.exe": "gaming"})
    assert w.check_running() is None


def test_studio_scene_throughput_benchmark():
    layer = StudioLayer("l1", "Bench", "dl_deus_das_historias", ["#001B10", "#00FF66", "#D9FFE8"], "normal", 1.0, 45)
    scene = StudioScene("bench", "Bench", [layer], duration_sec=10.0)
    t0 = time.perf_counter()
    for i in range(500):
        evaluate_scene(scene, i * 0.02, 0.5, 0.5)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert elapsed_ms < 500.0  # 500 frames under 500ms


def test_pixel_core_sprites_and_themes():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    for kind in ("mouse", "ram", "motherboard", "gpu", "keyboard", "cat_idle_0", "cat_idle_1"):
        pix = render_pixel_sprite(kind, "#00FF66", scale=3)
        assert not pix.isNull() and pix.width() > 0
    assert len(PIXEL_THEMES) == 6
    for tid in PIXEL_THEMES:
        qss = build_theme_qss(tid)
        assert "QMainWindow" in qss
