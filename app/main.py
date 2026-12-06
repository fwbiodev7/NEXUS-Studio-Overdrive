"""NEXUS RGB 2.0 — Universal Control Hub entry point."""
import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backends.native_hid.backend import NativeHidBackend
from backends.openrgb.backend import OpenRgbBackend
from backends.windows_dynamic_lighting.backend import WindowsDynamicLightingBackend
from core.device_manager.manager import DeviceManager
from core.integrations.managers import OpenRgbManager, SignalRgbConflictManager
from core.lighting_engine.engine import LightingEngine
from core.profiles.presets import ProfileManager
from ui.main_window import NexusMainWindow


def main() -> int:
    app = QApplication(sys.argv)
    dm = DeviceManager(backends=[
        NativeHidBackend(),
        OpenRgbBackend(),
        WindowsDynamicLightingBackend(),
    ])
    engine = LightingEngine(dm)
    profiles = ProfileManager(ROOT / "profiles")
    win = NexusMainWindow(
        dm,
        engine,
        profiles,
        ROOT,
        openrgb_mgr=OpenRgbManager(),
        signal_mgr=SignalRgbConflictManager(ROOT / "research" / "signalrgb_state.txt"),
    )
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
