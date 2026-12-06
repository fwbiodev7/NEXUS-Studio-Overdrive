"""NEXUS Studio 3.0 — Multi-layer Composition, Timeline, Keyframes, and Easing Curves."""
import ctypes
from ctypes import wintypes
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List, Optional
from core.capability_manager.models import RgbColor
from core.effects.library import evaluate_effect


def apply_curve(t: float, curve: str = "linear") -> float:
    t = max(0.0, min(1.0, t))
    if curve == "ease_in":
        return t * t
    if curve == "ease_out":
        return 1.0 - (1.0 - t) ** 2
    if curve == "ease_in_out":
        return 2 * t * t if t < 0.5 else 1.0 - ((-2 * t + 2) ** 2) / 2.0
    if curve == "smoothstep":
        return t * t * (3.0 - 2.0 * t)
    return t


@dataclass
class Keyframe:
    time_sec: float
    opacity: float = 1.0
    speed: int = 50
    curve: str = "smoothstep"


@dataclass
class TimelineClip:
    clip_id: str
    start_sec: float
    duration_sec: float
    effect_id: str
    palette_hex: List[str]
    keyframes: List[Keyframe] = field(default_factory=list)


@dataclass
class StudioLayer:
    layer_id: str
    name: str
    effect_id: str
    palette_hex: List[str]
    blend_mode: str = "normal"  # normal, add, screen, multiply, overlay, max, min
    opacity: float = 1.0
    speed: int = 50
    direction_deg: float = 0.0
    enabled: bool = True
    locked: bool = False
    device_mask: List[str] = field(default_factory=list)  # empty = all devices
    clips: List[TimelineClip] = field(default_factory=list)


@dataclass
class StudioScene:
    scene_id: str
    name: str
    layers: List[StudioLayer] = field(default_factory=list)
    duration_sec: float = 10.0
    loop: bool = True


def blend_colors(base: RgbColor, top: RgbColor, mode: str, opacity: float) -> RgbColor:
    a = max(0.0, min(1.0, opacity))
    tr, tg, tb = int(top.r * a), int(top.g * a), int(top.b * a)
    if mode == "add":
        return RgbColor(min(255, base.r + tr), min(255, base.g + tg), min(255, base.b + tb))
    if mode == "screen":
        return RgbColor(
            255 - ((255 - base.r) * (255 - tr)) // 255,
            255 - ((255 - base.g) * (255 - tg)) // 255,
            255 - ((255 - base.b) * (255 - tb)) // 255,
        )
    if mode == "multiply":
        mr = (base.r * top.r) // 255
        mg = (base.g * top.g) // 255
        mb = (base.b * top.b) // 255
        return RgbColor(int(base.r * (1 - a) + mr * a), int(base.g * (1 - a) + mg * a), int(base.b * (1 - a) + mb * a))
    if mode == "max":
        return RgbColor(max(base.r, tr), max(base.g, tg), max(base.b, tb))
    if mode == "min":
        return RgbColor(min(base.r, top.r), min(base.g, top.g), min(base.b, top.b))
    if mode == "overlay":
        def _ov(b_c: int, t_c: int) -> int:
            return (2 * b_c * t_c) // 255 if b_c < 128 else 255 - (2 * (255 - b_c) * (255 - t_c)) // 255
        or_, og, ob = _ov(base.r, top.r), _ov(base.g, top.g), _ov(base.b, top.b)
        return RgbColor(int(base.r * (1 - a) + or_ * a), int(base.g * (1 - a) + og * a), int(base.b * (1 - a) + ob * a))
    # normal
    return RgbColor(
        int(base.r * (1.0 - a) + top.r * a),
        int(base.g * (1.0 - a) + top.g * a),
        int(base.b * (1.0 - a) + top.b * a),
    )


def _eval_clip_or_layer(layer: StudioLayer, t_sec: float, x: float, y: float) -> Optional[tuple[RgbColor, float]]:
    if layer.clips:
        for clip in layer.clips:
            if clip.start_sec <= t_sec <= clip.start_sec + clip.duration_sec:
                local_t = t_sec - clip.start_sec
                op = layer.opacity
                spd = layer.speed
                if len(clip.keyframes) >= 2:
                    k0, k1 = clip.keyframes[0], clip.keyframes[-1]
                    span = max(0.001, k1.time_sec - k0.time_sec)
                    u = apply_curve((local_t - k0.time_sec) / span, k1.curve)
                    op = k0.opacity + (k1.opacity - k0.opacity) * u
                    spd = int(k0.speed + (k1.speed - k0.speed) * u)
                pal = [RgbColor.from_hex(h) for h in clip.palette_hex]
                return evaluate_effect(clip.effect_id, pal, local_t, spd, x, y, layer.direction_deg), op
        return None
    pal = [RgbColor.from_hex(h) for h in layer.palette_hex] if layer.palette_hex else [RgbColor(0, 255, 102)]
    return evaluate_effect(layer.effect_id, pal, t_sec, layer.speed, x, y, layer.direction_deg), layer.opacity


def evaluate_scene(scene: StudioScene, t_sec: float, x: float = 0.5, y: float = 0.5, device_id: str = "") -> RgbColor:
    if scene.loop and scene.duration_sec > 0:
        t_sec = t_sec % scene.duration_sec
    out = RgbColor(0, 0, 0)
    for layer in scene.layers:
        if not layer.enabled:
            continue
        if layer.device_mask and device_id and device_id not in layer.device_mask:
            continue
        res = _eval_clip_or_layer(layer, t_sec, x, y)
        if res is None:
            continue
        col, op = res
        out = blend_colors(out, col, layer.blend_mode, op)
    return out


class StudioPresetStore:
    def __init__(self, studio_dir: Path):
        self._dir = studio_dir
        self._dir.mkdir(parents=True, exist_ok=True)
        self._ensure_default()

    def _ensure_default(self) -> None:
        default_path = self._dir / "deus_das_historias_studio.json"
        if not default_path.exists():
            scene = StudioScene(
                scene_id="deus_das_historias_studio",
                name="Deus das Histórias — Energia Arcana",
                layers=[
                    StudioLayer("l1", "Base Temporal", "dl_deus_das_historias",
                                ["#001B10", "#002B18", "#00A86B", "#00FF66", "#7CFFB2", "#D9FFE8"],
                                "normal", 1.0, 35, 0.0),
                    StudioLayer("l2", "Onda Esmeralda", "wave", ["#00FF66", "#001B10"], "add", 0.55, 45, 0.0,
                                clips=[TimelineClip("c1", 0.0, 10.0, "wave", ["#00FF66", "#001B10"],
                                                    [Keyframe(0.0, 0.2, 30, "ease_in_out"), Keyframe(5.0, 0.85, 55, "smoothstep")])]),
                    StudioLayer("l3", "Partículas Arcanas", "stars", ["#000000", "#D9FFE8"], "screen", 0.50, 45),
                ],
                duration_sec=10.0,
                loop=True,
            )
            self.save_scene(scene)

    def save_scene(self, scene: StudioScene) -> None:
        (self._dir / f"{scene.scene_id}.json").write_text(
            json.dumps(asdict(scene), indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def list_scenes(self) -> List[StudioScene]:
        out: List[StudioScene] = []
        for p in sorted(self._dir.glob("*.json")):
            try:
                raw = json.loads(p.read_text(encoding="utf-8"))
                layers = []
                for l in raw.get("layers", []):
                    clips = [
                        TimelineClip(
                            c["clip_id"], c["start_sec"], c["duration_sec"], c["effect_id"], c["palette_hex"],
                            [Keyframe(**kf) for kf in c.get("keyframes", [])],
                        )
                        for c in l.get("clips", [])
                    ]
                    l_copy = dict(l)
                    l_copy["clips"] = clips
                    layers.append(StudioLayer(**l_copy))
                out.append(StudioScene(raw["scene_id"], raw["name"], layers, raw.get("duration_sec", 10.0), raw.get("loop", True)))
            except Exception:
                continue
        return out


class _FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]


def sample_cpu_load_percent() -> float:
    try:
        idle, kernel, user = _FILETIME(), _FILETIME(), _FILETIME()
        if ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
            i = (idle.dwHighDateTime << 32) | idle.dwLowDateTime
            k = (kernel.dwHighDateTime << 32) | kernel.dwLowDateTime
            u = (user.dwHighDateTime << 32) | user.dwLowDateTime
            total = k + u
            if total > 0:
                return max(0.0, min(100.0, (1.0 - i / total) * 100.0))
    except Exception:
        pass
    return 0.0
