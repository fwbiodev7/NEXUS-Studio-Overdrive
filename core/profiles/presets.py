"""Preset and profile management for NEXUS RGB."""
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List
from core.capability_manager.models import RgbColor


@dataclass
class LightingPreset:
    preset_id: str
    name: str
    primary_hex: str
    secondary_hex: str
    mode: str  # static, breathing, pulse, transition, off
    brightness: int
    speed: int
    description: str

    @property
    def primary_color(self) -> RgbColor:
        return RgbColor.from_hex(self.primary_hex)


BUILTIN_PRESETS: List[LightingPreset] = [
    LightingPreset(
        preset_id="deus_das_historias",
        name="Deus das Histórias",
        primary_hex="#00FF66",
        secondary_hex="#7CFFB2",
        mode="static",
        brightness=100,
        speed=35,
        description="Verde esmeralda uniforme com brilho máximo e acento místico.",
    ),
    LightingPreset(
        preset_id="gothic_eclipse",
        name="Gothic Eclipse",
        primary_hex="#B80024",
        secondary_hex="#FF1744",
        mode="breathing",
        brightness=85,
        speed=25,
        description="Vermelho carmesim profundo com pulsação lenta e sombria.",
    ),
    LightingPreset(
        preset_id="cyberpunk",
        name="Cyberpunk",
        primary_hex="#00CFFF",
        secondary_hex="#A020F0",
        mode="transition",
        brightness=100,
        speed=65,
        description="Azul elétrico e roxo neon com transições sincronizadas.",
    ),
    LightingPreset(
        preset_id="arcane",
        name="Arcane",
        primary_hex="#39FF14",
        secondary_hex="#D9FFE6",
        mode="pulse",
        brightness=95,
        speed=45,
        description="Verde intenso e branco esverdeado com pulsação orgânica.",
    ),
    LightingPreset(
        preset_id="stealth",
        name="Stealth",
        primary_hex="#000000",
        secondary_hex="#0A120E",
        mode="off",
        brightness=0,
        speed=0,
        description="Iluminação desligada ou brilho mínimo para estética discreta.",
    ),
    LightingPreset(
        preset_id="pure_white",
        name="Pure White",
        primary_hex="#FFFFFF",
        secondary_hex="#DCE6E0",
        mode="static",
        brightness=90,
        speed=0,
        description="Branco uniforme minimalista.",
    ),
]


class ProfileManager:
    def __init__(self, profiles_dir: Path):
        self._dir = profiles_dir
        self._dir.mkdir(parents=True, exist_ok=True)
        self._ensure_builtins()

    def _ensure_builtins(self) -> None:
        for p in BUILTIN_PRESETS:
            path = self._dir / f"{p.preset_id}.json"
            if not path.exists():
                path.write_text(json.dumps(asdict(p), indent=2, ensure_ascii=False), encoding="utf-8")

    def list_presets(self) -> List[LightingPreset]:
        presets: List[LightingPreset] = []
        for path in sorted(self._dir.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                presets.append(LightingPreset(**data))
            except Exception:
                continue
        return presets

    def save_custom(self, name: str, primary_hex: str, brightness: int = 100, mode: str = "static") -> LightingPreset:
        slug = "".join(c.lower() if c.isalnum() else "_" for c in name).strip("_") or "custom"
        preset = LightingPreset(
            preset_id=slug,
            name=name,
            primary_hex=RgbColor.from_hex(primary_hex).to_hex(),
            secondary_hex=primary_hex,
            mode=mode,
            brightness=max(0, min(100, brightness)),
            speed=50,
            description="Perfil personalizado pelo usuário.",
        )
        (self._dir / f"{slug}.json").write_text(json.dumps(asdict(preset), indent=2, ensure_ascii=False), encoding="utf-8")
        return preset
