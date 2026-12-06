"""NEXUS Sync 4.0 — Capability-aware per-device synchronization policies."""
from enum import Enum
from typing import Dict, List
from core.capability_manager.models import ApplyResult, ApplyStatus, CapabilityState, RgbColor
from core.device_manager.manager import DeviceManager


class SyncPolicy(str, Enum):
    SYNC_FULL = "sync_full"
    NATIVE_EQUIVALENT = "native_equivalent"
    KEEP_CURRENT = "keep_current"
    EXCLUDE = "exclude"
    TURN_OFF = "turn_off"


class SyncPolicyManager:
    def __init__(self):
        self._policies: Dict[str, SyncPolicy] = {}

    def get_policy(self, device_id: str, is_realtime_capable: bool = True) -> SyncPolicy:
        if device_id in self._policies:
            return self._policies[device_id]
        return SyncPolicy.SYNC_FULL if is_realtime_capable else SyncPolicy.KEEP_CURRENT

    def set_policy(self, device_id: str, policy: SyncPolicy) -> None:
        self._policies[device_id] = policy

    def all_policies(self, dm: DeviceManager) -> Dict[str, str]:
        return {
            d.device_id: self.get_policy(
                d.device_id, d.capabilities.realtime_direct == CapabilityState.SUPPORTED
            ).value
            for d in dm.all_devices
        }

    def apply_global_with_policies(
        self, dm: DeviceManager, color: RgbColor, brightness: int = 100
    ) -> List[ApplyResult]:
        results: List[ApplyResult] = []
        for dev in dm.all_devices:
            pol = self.get_policy(dev.device_id, dev.capabilities.realtime_direct == CapabilityState.SUPPORTED)
            if pol in (SyncPolicy.EXCLUDE, SyncPolicy.KEEP_CURRENT):
                results.append(ApplyResult(ApplyStatus.PREVIEW, f"Política '{pol.value}': mantido sem interrupção.", dev.device_id))
                continue
            ctrl = dm.controllers.get(dev.device_id)
            if ctrl is None:
                results.append(ApplyResult(ApplyStatus.UNSUPPORTED, "Somente leitura (sem controlador ativo).", dev.device_id))
                continue
            if pol == SyncPolicy.TURN_OFF:
                results.append(ctrl.turn_off_lighting())
            elif pol == SyncPolicy.NATIVE_EQUIVALENT and dev.capabilities.custom_rgb != CapabilityState.SUPPORTED:
                # Apply safe native mode 1 (static preset) on partially compatible peripherals
                results.append(ctrl.apply_mode(1, brightness, 50, color))
            else:
                results.append(ctrl.apply_color(color, brightness))
        return results
