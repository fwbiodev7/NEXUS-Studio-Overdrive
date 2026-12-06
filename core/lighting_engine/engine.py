"""Async LightingEngine v2 with software effects, spatial coordinates, and per-zone support."""
import colorsys
import math
import random
import threading
import time
from typing import Callable, Dict, List, Optional, Set
from core.capability_manager.models import ApplyResult, ApplyStatus, CapabilityState, RgbColor, SpatialNode
from core.device_manager.manager import DeviceManager
from core.profiles.presets import LightingPreset

EFFECT_NAMES = [
    ("static", "Estático"),
    ("breathing", "Respiração"),
    ("pulse", "Pulsação"),
    ("rainbow", "Arco-íris"),
    ("wave", "Onda Espacial"),
    ("gradient", "Gradiente"),
    ("transition", "Transição Suave"),
    ("alternating", "Alternância de Cores"),
    ("flame", "Chama"),
    ("stars", "Estrelas"),
    ("dissolve", "Dissolução"),
]


def _lerp_color(c1: RgbColor, c2: RgbColor, t: float) -> RgbColor:
    t = max(0.0, min(1.0, t))
    return RgbColor(
        int(c1.r + (c2.r - c1.r) * t),
        int(c1.g + (c2.g - c1.g) * t),
        int(c1.b + (c2.b - c1.b) * t),
    )


def compute_effect_color(
    effect_id: str, primary: RgbColor, secondary: RgbColor,
    t_sec: float, speed: int, spatial_x: float = 0.5,
) -> RgbColor:
    spd = 0.2 + (max(1, min(100, speed)) / 100.0) * 2.2
    phase = t_sec * spd

    if effect_id == "static":
        return primary
    if effect_id == "breathing":
        k = (math.sin(phase * 2.0) + 1.0) * 0.5
        return _lerp_color(RgbColor(0, 0, 0), primary, k)
    if effect_id == "pulse":
        k = (math.sin(phase * 2.6 + spatial_x * 1.5) + 1.0) * 0.5
        return _lerp_color(secondary, primary, k)
    if effect_id == "rainbow":
        hue = (phase * 0.18 + spatial_x * 0.35) % 1.0
        r, g, b = colorsys.hsv_to_rgb(hue, 1.0, 1.0)
        return RgbColor(int(r * 255), int(g * 255), int(b * 255))
    if effect_id == "wave":
        k = (math.sin(phase * 3.0 - spatial_x * 4.0) + 1.0) * 0.5
        return _lerp_color(secondary, primary, k)
    if effect_id == "gradient":
        return _lerp_color(primary, secondary, spatial_x)
    if effect_id == "transition":
        k = (math.sin(phase * 1.4) + 1.0) * 0.5
        return _lerp_color(primary, secondary, k)
    if effect_id == "alternating":
        return primary if int(phase * 1.5) % 2 == 0 else secondary
    if effect_id == "flame":
        flicker = 0.55 + 0.45 * math.sin(phase * 7.0 + spatial_x * 5.0) * math.cos(phase * 3.7)
        return _lerp_color(primary, secondary, max(0.0, min(1.0, flicker)))
    if effect_id == "stars":
        spark = abs(math.sin(phase * 4.3 + spatial_x * 13.7)) ** 6
        return _lerp_color(RgbColor(4, 10, 7), primary, spark)
    if effect_id == "dissolve":
        k = (math.cos(phase * 1.8 + spatial_x * 2.0) + 1.0) * 0.5
        return _lerp_color(primary, RgbColor(0, 0, 0), k * 0.7)
    return primary


class LightingEngine:
    def __init__(self, device_manager: DeviceManager):
        self._dm = device_manager
        self._excluded_ids: Set[str] = set()
        self._last_results: Dict[str, ApplyResult] = {}
        self._spatial: Dict[str, SpatialNode] = {}
        self._effect_thread: Optional[threading.Thread] = None
        self._stop_evt = threading.Event()
        self._paused = False

    def set_spatial_nodes(self, nodes: Dict[str, SpatialNode]) -> None:
        self._spatial = dict(nodes)

    def set_excluded(self, device_id: str, excluded: bool) -> None:
        if excluded:
            self._excluded_ids.add(device_id)
        else:
            self._excluded_ids.discard(device_id)

    def is_excluded(self, device_id: str) -> bool:
        return device_id in self._excluded_ids

    def set_paused(self, paused: bool) -> None:
        self._paused = paused

    @property
    def last_results(self) -> Dict[str, ApplyResult]:
        return dict(self._last_results)

    def apply_device_color(self, device_id: str, color: RgbColor, brightness: int = 100) -> ApplyResult:
        ctrl = self._dm.controllers.get(device_id)
        if ctrl is None:
            res = ApplyResult(ApplyStatus.UNSUPPORTED, "Dispositivo sem controlador ativo.", device_id)
        else:
            res = ctrl.apply_color(color, brightness)
        self._last_results[device_id] = res
        return res

    def apply_zone_color(self, device_id: str, zone_id: int, color: RgbColor, brightness: int = 100) -> ApplyResult:
        ctrl = self._dm.controllers.get(device_id)
        if ctrl is None or not hasattr(ctrl, "apply_zone_color"):
            res = ApplyResult(ApplyStatus.UNSUPPORTED, "Controle por zona indisponível neste dispositivo.", device_id)
        else:
            res = ctrl.apply_zone_color(zone_id, color, brightness)
        self._last_results[device_id] = res
        return res

    def apply_global_color(self, color: RgbColor, brightness: int = 100) -> List[ApplyResult]:
        self.stop_effect()
        results: List[ApplyResult] = []
        for dev in self._dm.all_devices:
            if dev.device_id in self._excluded_ids:
                res = ApplyResult(ApplyStatus.PREVIEW, "Excluído da sincronização global.", dev.device_id)
                results.append(res)
                continue
            ctrl = self._dm.controllers.get(dev.device_id)
            if ctrl is None:
                res = ApplyResult(ApplyStatus.UNSUPPORTED, dev.notes or "Sem backend ativo.", dev.device_id)
            else:
                res = ctrl.apply_color(color, brightness)
            results.append(res)
            self._last_results[dev.device_id] = res
        return results

    def apply_preset(self, preset: LightingPreset) -> List[ApplyResult]:
        if preset.mode == "off":
            return self.turn_off_all()
        if preset.mode == "static":
            return self.apply_global_color(preset.primary_color, preset.brightness)
        return self.start_effect(preset.mode, preset.primary_color, preset.secondary_color, preset.brightness, preset.speed)

    def start_effect(
        self, effect_id: str, primary: RgbColor, secondary: RgbColor, brightness: int = 100, speed: int = 50,
        on_frame: Optional[Callable[[Dict[str, RgbColor]], None]] = None,
    ) -> List[ApplyResult]:
        self.stop_effect()
        results: List[ApplyResult] = []
        direct_targets = []
        for dev in self._dm.all_devices:
            if dev.device_id in self._excluded_ids:
                results.append(ApplyResult(ApplyStatus.PREVIEW, "Excluído da sincronização.", dev.device_id))
                continue
            ctrl = self._dm.controllers.get(dev.device_id)
            if ctrl is None or dev.capabilities.realtime_direct != CapabilityState.SUPPORTED:
                res = ApplyResult(
                    ApplyStatus.UNSUPPORTED,
                    "Dispositivo não suporta atualização em tempo real (Direct Mode) para efeitos de software.",
                    dev.device_id,
                )
                results.append(res)
                self._last_results[dev.device_id] = res
            else:
                direct_targets.append((dev, ctrl))
                res = ApplyResult(ApplyStatus.SENT, f"Efeito '{effect_id}' iniciado em tempo real.", dev.device_id)
                results.append(res)
                self._last_results[dev.device_id] = res

        if not direct_targets:
            return results

        self._stop_evt.clear()
        start_t = time.monotonic()

        def _loop():
            while not self._stop_evt.is_set():
                if self._paused:
                    self._stop_evt.wait(0.2)
                    continue
                t_sec = time.monotonic() - start_t
                frame_colors: Dict[str, RgbColor] = {}
                for idx, (dev, ctrl) in enumerate(direct_targets):
                    sx = self._spatial[dev.device_id].x if dev.device_id in self._spatial else (idx / max(1, len(direct_targets)))
                    col = compute_effect_color(effect_id, primary, secondary, t_sec, speed, sx)
                    ctrl.apply_color(col, brightness)
                    frame_colors[dev.device_id] = col
                if on_frame:
                    on_frame(frame_colors)
                self._stop_evt.wait(0.05)  # 20 FPS max — safe for USB HID / OpenRGB

        self._effect_thread = threading.Thread(target=_loop, daemon=True, name="NexusEffectLoop")
        self._effect_thread.start()
        return results

    def stop_effect(self) -> None:
        self._stop_evt.set()
        if self._effect_thread and self._effect_thread.is_alive():
            self._effect_thread.join(timeout=0.5)
        self._effect_thread = None

    def turn_off_all(self) -> List[ApplyResult]:
        self.stop_effect()
        results: List[ApplyResult] = []
        for dev in self._dm.all_devices:
            if dev.device_id in self._excluded_ids:
                continue
            ctrl = self._dm.controllers.get(dev.device_id)
            if ctrl is None:
                res = ApplyResult(ApplyStatus.UNSUPPORTED, "Sem backend ativo.", dev.device_id)
            else:
                res = ctrl.turn_off_lighting()
            results.append(res)
            self._last_results[dev.device_id] = res
        return results
