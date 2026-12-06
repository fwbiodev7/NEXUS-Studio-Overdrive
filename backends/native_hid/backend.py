"""Native HID backend for NEXUS RGB."""
from typing import List
from backends.base import BackendInterface, DeviceController
from backends.native_hid.win_hid import enumerate_hid_interfaces
from devices.elg_kaus.device import ElgKausController, is_valid_kaus_config_interface
from devices.elg_kaus.protocol import KAUS_PIDS, KAUS_VID


class NativeHidBackend(BackendInterface):
    def __init__(self):
        self._controllers: List[DeviceController] = []
        self._status = "ready"

    @property
    def name(self) -> str:
        return "native_hid"

    @property
    def status(self) -> str:
        return self._status

    def discover(self) -> List[DeviceController]:
        self.shutdown()
        found: List[DeviceController] = []
        for iface in enumerate_hid_interfaces(KAUS_VID, KAUS_PIDS):
            if is_valid_kaus_config_interface(iface):
                found.append(ElgKausController(iface))
        self._controllers = found
        self._status = f"active ({len(found)} device(s))"
        return found

    def shutdown(self) -> None:
        for c in self._controllers:
            try:
                c.disconnect()
            except Exception:
                pass
        self._controllers = []
