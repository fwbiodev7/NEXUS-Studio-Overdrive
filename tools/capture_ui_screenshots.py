"""Render NEXUS RGB 2.0 UI offscreen and save screenshots of key pages for visual inspection."""
import os
import sys
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "offscreen"
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication
from backends.native_hid.backend import NativeHidBackend
from backends.openrgb.backend import OpenRgbBackend
from backends.windows_dynamic_lighting.backend import WindowsDynamicLightingBackend
from core.device_manager.manager import DeviceManager
from core.lighting_engine.engine import LightingEngine
from core.profiles.presets import ProfileManager
from ui.main_window import NexusMainWindow


def main():
    app = QApplication([])
    for f in (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\segoeuib.ttf"):
        if Path(f).exists():
            QFontDatabase.addApplicationFont(f)
    dm = DeviceManager([NativeHidBackend(), OpenRgbBackend(), WindowsDynamicLightingBackend()])
    win = NexusMainWindow(dm, LightingEngine(dm), ProfileManager(ROOT / "profiles"), ROOT)
    win.show()
    app.processEvents()

    out_dir = ROOT / "docs" / "screenshots"
    out_dir.mkdir(parents=True, exist_ok=True)

    for idx, name in [
        (0, "01_inicio"),
        (1, "02_meu_setup"),
        (2, "03_iluminacao"),
        (3, "04_control_center_kaus"),
        (4, "05_biblioteca"),
        (5, "06_lighting_studio"),
        (6, "07_nexus_sync"),
        (7, "08_performance"),
        (8, "09_device_lab"),
        (9, "10_perfis"),
        (11, "11_diagnostico"),
    ]:
        win.nav.setCurrentRow(idx)
        app.processEvents()
        pix = win.grab()
        out_path = out_dir / f"{name}.png"
        pix.save(str(out_path))
        print("Saved:", out_path)

    win.close()
    dm.shutdown()


if __name__ == "__main__":
    main()
