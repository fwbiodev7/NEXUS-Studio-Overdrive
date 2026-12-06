"""Cinematic presets, profile CRUD, and spatial layout persistence for NEXUS RGB 2.0."""
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List
from core.capability_manager.models import RgbColor, SpatialNode


@dataclass
class LightingPreset:
    preset_id: str
    name: str
    primary_hex: str
    secondary_hex: str
    mode: str  # static, breathing, pulse, rainbow, wave, gradient, transition, alternating, flame, stars, dissolve, off
    brightness: int
    speed: int
    description: str

    @property
    def primary_color(self) -> RgbColor:
        return RgbColor.from_hex(self.primary_hex)

    @property
    def secondary_color(self) -> RgbColor:
        return RgbColor.from_hex(self.secondary_hex)


BUILTIN_PRESETS: List[LightingPreset] = [
    LightingPreset("deus_das_historias", "Deus das Histórias", "#00FF66", "#7CFFB2", "pulse", 100, 35,
                   "Inspirado na magia verde de Loki: esmeralda vibrante, pulsação orgânica e transições suaves."),
    LightingPreset("gothic_eclipse", "Gothic Eclipse", "#B80024", "#1A0006", "breathing", 85, 25,
                   "Vermelho carmesim e preto profundo em respiração lenta e sombria."),
    LightingPreset("cyberpunk", "Cyberpunk", "#00CFFF", "#B026FF", "transition", 100, 65,
                   "Azul elétrico, roxo e magenta com transições neon sincronizadas."),
    LightingPreset("arcane", "Arcane", "#39FF14", "#D9FFE6", "wave", 95, 50,
                   "Verde intenso e branco esverdeado em ondas energéticas pelo setup."),
    LightingPreset("stealth", "Stealth", "#000000", "#0A120E", "off", 0, 0,
                   "Iluminação desligada ou reduzida ao mínimo para estética discreta."),
    LightingPreset("pure_white", "Pure White", "#FFFFFF", "#DCE6E0", "static", 90, 0,
                   "Branco uniforme minimalista de alta precisão."),
    LightingPreset("frost", "Frost", "#7CE8FF", "#FFFFFF", "transition", 90, 30,
                   "Azul gelo e branco puro com transições cristalinas suaves."),
    LightingPreset("inferno", "Inferno", "#FF2A00", "#FFAE00", "flame", 100, 60,
                   "Vermelho, laranja e amarelo simulando chama orgânica."),
]


class ProfileManager:
    def __init__(self, profiles_dir: Path):
        self._dir = profiles_dir
        self._dir.mkdir(parents=True, exist_ok=True)
        self._layout_file = self._dir / "_spatial_layout.json"
        self._ensure_builtins()

    def _ensure_builtins(self) -> None:
        for p in BUILTIN_PRESETS:
            path = self._dir / f"{p.preset_id}.json"
            if not path.exists():
                path.write_text(json.dumps(asdict(p), indent=2, ensure_ascii=False), encoding="utf-8")

    def list_presets(self) -> List[LightingPreset]:
        presets: List[LightingPreset] = []
        for path in sorted(self._dir.glob("*.json")):
            if path.name.startswith("_"):
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                presets.append(LightingPreset(**data))
            except Exception:
                continue
        return presets

    def save_custom(
        self, name: str, primary_hex: str, secondary_hex: str = "#7CFFB2",
        brightness: int = 100, speed: int = 50, mode: str = "static", description: str = "Perfil personalizado."
    ) -> LightingPreset:
        slug = "".join(c.lower() if c.isalnum() else "_" for c in name).strip("_") or "custom"
        preset = LightingPreset(
            preset_id=slug,
            name=name,
            primary_hex=RgbColor.from_hex(primary_hex).to_hex(),
            secondary_hex=RgbColor.from_hex(secondary_hex).to_hex(),
            mode=mode,
            brightness=max(0, min(100, brightness)),
            speed=max(0, min(100, speed)),
            description=description,
        )
        (self._dir / f"{slug}.json").write_text(json.dumps(asdict(preset), indent=2, ensure_ascii=False), encoding="utf-8")
        return preset

    def duplicate_preset(self, preset_id: str, new_name: str) -> LightingPreset:
        src = json.loads((self._dir / f"{preset_id}.json").read_text(encoding="utf-8"))
        return self.save_custom(
            new_name, src["primary_hex"], src.get("secondary_hex", src["primary_hex"]),
            src.get("brightness", 100), src.get("speed", 50), src.get("mode", "static"),
            src.get("description", "Duplicado."),
        )

    def delete_preset(self, preset_id: str) -> bool:
        if any(p.preset_id == preset_id for p in BUILTIN_PRESETS):
            return False
        p = self._dir / f"{preset_id}.json"
        if p.exists():
            p.unlink()
            return True
        return False

    def load_spatial_layout(self) -> Dict[str, SpatialNode]:
        if not self._layout_file.exists():
            return {}
        try:
            raw = json.loads(self._layout_file.read_text(encoding="utf-8"))
            return {k: SpatialNode(**v) for k, v in raw.items()}
        except Exception:
            return {}

    def save_spatial_layout(self, nodes: Dict[str, SpatialNode]) -> None:
        self._layout_file.write_text(
            json.dumps({k: asdict(v) for k, v in nodes.items()}, indent=2),
            encoding="utf-8",
        )
