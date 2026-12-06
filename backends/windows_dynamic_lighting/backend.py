"""Windows Dynamic Lighting (read-only status & capability inspection)."""
import winreg
from typing import Dict, List
from backends.base import BackendInterface, DeviceController


class WindowsDynamicLightingBackend(BackendInterface):
    def __init__(self):
        self._status = "not checked"
        self._settings: Dict[str, object] = {}

    @property
    def name(self) -> str:
        return "windows_dynamic_lighting"

    @property
    def status(self) -> str:
        return self._status

    @property
    def settings(self) -> Dict[str, object]:
        return dict(self._settings)

    def discover(self) -> List[DeviceController]:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Lighting") as key:
                vals = {}
                i = 0
                while True:
                    try:
                        k, v, _ = winreg.EnumValue(key, i)
                        vals[k] = v
                        i += 1
                    except OSError:
                        break
                self._settings = vals
                enabled = bool(vals.get("AmbientLightingEnabled", 0))
                self._status = f"available (Windows Dynamic Lighting {'enabled' if enabled else 'disabled'})"
        except OSError:
            self._status = "unavailable (registry key not found)"
            self._settings = {}
        return []

    def shutdown(self) -> None:
        pass
