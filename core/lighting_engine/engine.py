"""Universal LightingEngine coordinating devices without faking unsupported capabilities."""
from typing import Dict, List, Set
from core.capability_manager.models import ApplyResult, ApplyStatus, CapabilityState, RgbColor
from core.device_manager.manager import DeviceManager
from core.profiles.presets import LightingPreset


class LightingEngine:
    def __init__(self, device_manager: DeviceManager):
        self._dm = device_manager
        self._excluded_ids: Set[str] = set()
        self._last_results: Dict[str, ApplyResult] = {}

    def set_excluded(self, device_id: str, excluded: bool) -> None:
        if excluded:
            self._excluded_ids.add(device_id)
        else:
            self._excluded_ids.discard(device_id)

    def is_excluded(self, device_id: str) -> bool:
        return device_id in self._excluded_ids

    @property
    def last_results(self) -> Dict[str, ApplyResult]:
        return dict(self._last_results)

    def apply_global_color(self, color: RgbColor, brightness: int = 100) -> List[ApplyResult]:
        results: List[ApplyResult] = []
        for dev in self._dm.all_devices:
            if dev.device_id in self._excluded_ids:
                res = ApplyResult(ApplyStatus.PREVIEW, "Excluded from global sync.", dev.device_id)
                results.append(res)
                continue
            ctrl = self._dm.controllers.get(dev.device_id)
            if ctrl is None:
                res = ApplyResult(
                    ApplyStatus.UNSUPPORTED,
                    dev.notes or "No active controllable backend for this device.",
                    dev.device_id,
                )
                results.append(res)
                self._last_results[dev.device_id] = res
                continue
            if dev.capabilities.custom_rgb != CapabilityState.SUPPORTED:
                res = ctrl.apply_color(color, brightness)
                results.append(res)
                self._last_results[dev.device_id] = res
                continue
            res = ctrl.apply_color(color, brightness)
            results.append(res)
            self._last_results[dev.device_id] = res
        return results

    def apply_preset(self, preset: LightingPreset) -> List[ApplyResult]:
        if preset.mode == "off":
            return self.turn_off_all()
        return self.apply_global_color(preset.primary_color, preset.brightness)

    def turn_off_all(self) -> List[ApplyResult]:
        results: List[ApplyResult] = []
        for dev in self._dm.all_devices:
            if dev.device_id in self._excluded_ids:
                continue
            ctrl = self._dm.controllers.get(dev.device_id)
            if ctrl is None:
                res = ApplyResult(ApplyStatus.UNSUPPORTED, "No active controllable backend.", dev.device_id)
            else:
                res = ctrl.turn_off_lighting()
            results.append(res)
            self._last_results[dev.device_id] = res
        return results
