"""Central DeviceManager with cross-backend deduplication and read-only PC inventory."""
import subprocess
from typing import Dict, List, Optional, Set
from backends.base import BackendInterface, DeviceController
from backends.native_hid.win_hid import enumerate_hid_interfaces
from core.capability_manager.models import CapabilityState, DeviceCapabilities, DeviceInfo


class DeviceManager:
    def __init__(self, backends: Optional[List[BackendInterface]] = None):
        self._backends: List[BackendInterface] = backends or []
        self._controllers: Dict[str, DeviceController] = {}
        self._inventory_only: List[DeviceInfo] = []
        self._warnings: List[str] = []

    @property
    def backends(self) -> List[BackendInterface]:
        return list(self._backends)

    @property
    def controllers(self) -> Dict[str, DeviceController]:
        return dict(self._controllers)

    @property
    def all_devices(self) -> List[DeviceInfo]:
        devs = [c.info for c in self._controllers.values()]
        devs.extend(self._inventory_only)
        return devs

    @property
    def warnings(self) -> List[str]:
        return list(self._warnings)

    def refresh(self) -> List[DeviceInfo]:
        self._controllers.clear()
        self._inventory_only.clear()
        self._warnings.clear()
        seen_hw_keys: Set[str] = set()

        for backend in self._backends:
            for ctrl in backend.discover():
                info = ctrl.info
                if info.hardware_key and info.hardware_key in seen_hw_keys:
                    self._warnings.append(
                        f"Duplicate hardware {info.hardware_key} skipped on backend '{backend.name}'."
                    )
                    continue
                if info.hardware_key:
                    seen_hw_keys.add(info.hardware_key)
                self._controllers[info.device_id] = ctrl

        self._detect_uncontrolled_hardware(seen_hw_keys)
        self._check_competing_services()
        return self.all_devices

    def _detect_uncontrolled_hardware(self, seen_hw_keys: Set[str]) -> None:
        # Check ASUS Aura USB (0B05:19AF) if not already claimed by OpenRGB
        if "0B05:19AF" not in seen_hw_keys and not any("A520M" in c.info.name or "Aura" in c.info.name for c in self._controllers.values()):
            aura_ifaces = enumerate_hid_interfaces(0x0B05, {0x19AF})
            if aura_ifaces:
                self._inventory_only.append(DeviceInfo(
                    device_id="inv_asus_aura_0b05_19af",
                    name="ASUS TUF GAMING A520M-PLUS II (Aura USB 0B05:19AF)",
                    category="motherboard",
                    backend="inventory_only",
                    connection="Internal USB (HID)",
                    vid=0x0B05,
                    pid=0x19AF,
                    connected=True,
                    controllable=False,
                    hardware_key="0B05:19AF",
                    capabilities=DeviceCapabilities(
                        static_color=CapabilityState.SUPPORTED,
                        custom_rgb=CapabilityState.SUPPORTED,
                        preset_effects=CapabilityState.SUPPORTED,
                        individual_zones=CapabilityState.SUPPORTED,
                    ),
                    zones=["Motherboard Onboard / 12V RGB / 5V ARGB Headers"],
                    notes="Detected via HID. Start OpenRGB SDK Server (127.0.0.1:6742) to enable control.",
                ))

        # Check USB Keyboard (1A2C:96F5)
        kbd_ifaces = enumerate_hid_interfaces(0x1A2C, {0x96F5})
        if kbd_ifaces:
            self._inventory_only.append(DeviceInfo(
                device_id="inv_kbd_1a2c_96f5",
                name="Teclado Gamer USB Semico (1A2C:96F5)",
                category="keyboard",
                backend="inventory_only",
                connection="USB",
                vid=0x1A2C,
                pid=0x96F5,
                connected=True,
                controllable=False,
                hardware_key="1A2C:96F5",
                capabilities=DeviceCapabilities(),
                notes="Controlador OEM Semico detectado (MI_01&COL07 FF01). Sem protocolo RGB documentado; somente leitura.",
            ))

        # Include Gigabyte RTX 3050 Gaming OC if not claimed by OpenRGB
        if not any(c.info.category == "gpu" for c in self._controllers.values()):
            self._inventory_only.append(DeviceInfo(
                device_id="inv_gpu_gigabyte_rtx3050",
                name="Gigabyte GeForce RTX 3050 Gaming OC 8G",
                category="gpu",
                backend="inventory_only",
                connection="PCIe (10DE:2584 / 1458:4134)",
                connected=True,
                controllable=False,
                hardware_key="1458:4134",
                capabilities=DeviceCapabilities(
                    static_color=CapabilityState.PENDING_VALIDATION,
                    custom_rgb=CapabilityState.PENDING_VALIDATION,
                ),
                zones=["Logo Lateral Gigabyte / AORUS"],
                notes="RGB físico confirmado (RGB Fusion 2.0). Requer OpenRGB com permissão I2C/PawnIO elevada ou GCC.",
            ))

    def _check_competing_services(self) -> None:
        try:
            out = subprocess.check_output(
                ["sc", "query", "SignalRgb.Service"],
                stderr=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=1.5,
            )
            if "RUNNING" in out:
                self._warnings.append(
                    "SignalRgb.Service is RUNNING and may compete for HID/RGB access (e.g. ASUS Aura 0B05:19AF)."
                )
        except Exception:
            pass

    def shutdown(self) -> None:
        for b in self._backends:
            try:
                b.shutdown()
            except Exception:
                pass
        self._controllers.clear()
