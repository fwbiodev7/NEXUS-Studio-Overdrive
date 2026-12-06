"""Async LightingEngine v2 with software effects, spatial coordinates, and per-zone support."""
import colorsys
import math
import random
import threading
import time
from typing import Callable, Dict, List, Optional, Set
from core.capability_manager.models import ApplyResult, ApplyStatus, CapabilityState, RgbColor, SpatialNode
from core.device_manager.manager import DeviceManager
from core.effects.library import EFFECT_LIBRARY, evaluate_effect
from core.effects.studio import StudioScene, evaluate_scene
from core.profiles.presets import LightingPreset

EFFECT_NAMES = [(e.effect_id, e.name) for e in EFFECT_LIBRARY]


def compute_effect_color(
    effect_id: str, primary: RgbColor, secondary: RgbColor,
    t_sec: float, speed: int, spatial_x: float = 0.5, spatial_y: float = 0.5,
) -> RgbColor:
    return evaluate_effect(effect_id, [primary, secondary], t_sec, speed, spatial_x, spatial_y)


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

    def start_scene(
        self, scene: StudioScene, brightness: int = 100,
        on_frame: Optional[Callable[[Dict[str, RgbColor]], None]] = None,
    ) -> List[ApplyResult]:
        """Run a multi-layer StudioScene in a single composited pass per frame."""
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
                    "Mantido com efeito nativo (sem suporte a Direct Mode).",
                    dev.device_id,
                )
                results.append(res)
                self._last_results[dev.device_id] = res
            else:
                direct_targets.append((dev, ctrl))
                res = ApplyResult(ApplyStatus.SENT, f"Cena '{scene.name}' ativa.", dev.device_id)
                results.append(res)
                self._last_results[dev.device_id] = res

        if not direct_targets:
            return results

        self._stop_evt.clear()
        start_t = time.monotonic()
        last_sent: Dict[str, RgbColor] = {}

        def _loop():
            while not self._stop_evt.is_set():
                if self._paused:
                    self._stop_evt.wait(0.2)
                    continue
                t_sec = time.monotonic() - start_t
                frame_colors: Dict[str, RgbColor] = {}
                for idx, (dev, ctrl) in enumerate(direct_targets):
                    node = self._spatial.get(dev.device_id)
                    sx = node.x if node else (idx / max(1, len(direct_targets)))
                    sy = node.y if node else 0.5
                    col = evaluate_scene(scene, t_sec, sx, sy, dev.device_id)
                    scaled = col.scaled(brightness)
                    if last_sent.get(dev.device_id) != scaled:
                        ctrl.apply_color(col, brightness)
                        last_sent[dev.device_id] = scaled
                    frame_colors[dev.device_id] = col
                if on_frame:
                    on_frame(frame_colors)
                self._stop_evt.wait(0.05)

        self._effect_thread = threading.Thread(target=_loop, daemon=True, name="NexusStudioLoop")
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
