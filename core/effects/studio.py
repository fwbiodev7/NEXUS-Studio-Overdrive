"""NEXUS Studio — Multi-layer effect composition, timeline keyframes, and local system vitals."""
import ctypes
from ctypes import wintypes
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List
from core.capability_manager.models import RgbColor
from core.effects.library import evaluate_effect


@dataclass
class StudioLayer:
    layer_id: str
    name: str
    effect_id: str
    palette_hex: List[str]
    blend_mode: str = "normal"  # normal, add, screen
    opacity: float = 1.0
    speed: int = 50
    direction_deg: float = 0.0
    enabled: bool = True


@dataclass
class StudioScene:
    scene_id: str
    name: str
    layers: List[StudioLayer] = field(default_factory=list)
    duration_sec: float = 10.0
    loop: bool = True


def blend_colors(base: RgbColor, top: RgbColor, mode: str, opacity: float) -> RgbColor:
    a = max(0.0, min(1.0, opacity))
    if mode == "add":
        r = min(255, int(base.r + top.r * a))
        g = min(255, int(base.g + top.g * a))
        b = min(255, int(base.b + top.b * a))
        return RgbColor(r, g, b)
    if mode == "screen":
        sr = 255 - ((255 - base.r) * (255 - int(top.r * a))) // 255
        sg = 255 - ((255 - base.g) * (255 - int(top.g * a))) // 255
        sb = 255 - ((255 - base.b) * (255 - int(top.b * a))) // 255
        return RgbColor(sr, sg, sb)
    # normal alpha blend
    return RgbColor(
        int(base.r * (1.0 - a) + top.r * a),
        int(base.g * (1.0 - a) + top.g * a),
        int(base.b * (1.0 - a) + top.b * a),
    )


def evaluate_scene(scene: StudioScene, t_sec: float, x: float = 0.5, y: float = 0.5) -> RgbColor:
    if scene.loop and scene.duration_sec > 0:
        t_sec = t_sec % scene.duration_sec
    out = RgbColor(0, 0, 0)
    for layer in scene.layers:
        if not layer.enabled:
            continue
        pal = [RgbColor.from_hex(h) for h in layer.palette_hex] if layer.palette_hex else [RgbColor(0, 255, 102)]
        col = evaluate_effect(layer.effect_id, pal, t_sec, layer.speed, x, y, layer.direction_deg)
        out = blend_colors(out, col, layer.blend_mode, layer.opacity)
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
                name="Deus das Histórias (Camadas)",
                layers=[
                    StudioLayer("l1", "Base Esmeralda", "breathing", ["#002B18", "#00A86B"], "normal", 1.0, 25),
                    StudioLayer("l2", "Onda Mágica", "wave", ["#00FF66", "#002B18"], "add", 0.65, 45, 0.0),
                    StudioLayer("l3", "Partículas Arcanas", "stars", ["#000000", "#D9FFE8"], "screen", 0.55, 50),
                ],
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
                layers = [StudioLayer(**l) for l in raw.get("layers", [])]
                out.append(StudioScene(raw["scene_id"], raw["name"], layers, raw.get("duration_sec", 10.0), raw.get("loop", True)))
            except Exception:
                continue
        return out


class _FILETIME(ctypes.Structure):
    _fields_ = [("dwLowDateTime", wintypes.DWORD), ("dwHighDateTime", wintypes.DWORD)]


def sample_cpu_load_percent() -> float:
    """Lightweight, local read-only CPU load sampler (zero external deps)."""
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
