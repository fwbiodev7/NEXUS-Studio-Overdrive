"""NEXUS Library — .nexusfx format validation/export/import & V2->V3 profile migration."""
import json
from pathlib import Path
from typing import Any, Dict
from core.capability_manager.models import RgbColor
from core.effects.library import EffectDefinition

NEXUSFX_SCHEMA_VERSION = "3.0"


def export_nexusfx(effect: EffectDefinition, out_path: Path) -> Path:
    payload = {
        "schema_version": NEXUSFX_SCHEMA_VERSION,
        "format": "nexusfx",
        "effect": {
            "effect_id": effect.effect_id,
            "name": effect.name,
            "category": effect.category,
            "palette": list(effect.palette),
            "default_speed": effect.default_speed,
            "description": effect.description,
            "seed": effect.seed,
        },
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return out_path


def import_nexusfx(in_path: Path) -> EffectDefinition:
    raw: Dict[str, Any] = json.loads(in_path.read_text(encoding="utf-8"))
    if raw.get("format") != "nexusfx" or "effect" not in raw:
        raise ValueError("Arquivo .nexusfx inválido.")
    eff = raw["effect"]
    palette = eff.get("palette", [])
    if not isinstance(palette, list) or not palette:
        raise ValueError("Paleta inválida no arquivo .nexusfx.")
    validated_pal = [RgbColor.from_hex(str(h)).to_hex() for h in palette[:12]]
    speed = max(0, min(100, int(eff.get("default_speed", 50))))
    return EffectDefinition(
        effect_id=str(eff["effect_id"])[:64],
        name=str(eff["name"])[:80],
        category=str(eff.get("category", "Criações do usuário"))[:40],
        palette=validated_pal,
        default_speed=speed,
        description=str(eff.get("description", ""))[:240],
        seed=int(eff.get("seed", 1)),
    )


def migrate_v2_profiles(profiles_dir: Path) -> int:
    """Add schema_version='3.0' to V2 profile JSONs without overwriting user data."""
    migrated = 0
    if not profiles_dir.exists():
        return 0
    for p in profiles_dir.glob("*.json"):
        if p.name.startswith("_"):
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if "schema_version" not in data:
                data["schema_version"] = NEXUSFX_SCHEMA_VERSION
                p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
                migrated += 1
        except Exception:
            continue
    return migrated
