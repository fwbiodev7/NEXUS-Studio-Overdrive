"""NEXUS Sync — Optional Thermal Sync, Gaming Sync (process-name), and Night Mode."""
from typing import Dict, Optional
import psutil
from core.capability_manager.models import RgbColor


def thermal_color(temp_c: float, low_c: float = 45.0, high_c: float = 80.0) -> RgbColor:
    """Map temperature to Emerald Green -> Amber -> Crimson Red."""
    if temp_c <= low_c:
        return RgbColor(0, 232, 120)
    if temp_c >= high_c:
        return RgbColor(239, 98, 107)
    t = (temp_c - low_c) / max(1.0, high_c - low_c)
    if t < 0.5:
        u = t * 2.0
        return RgbColor(int(230 * u), int(232 - 52 * u), int(120 - 40 * u))
    u = (t - 0.5) * 2.0
    return RgbColor(int(230 + 9 * u), int(180 - 82 * u), int(80 + 27 * u))


class GamingSyncWatcher:
    """Read-only process-name watcher (zero injection, zero anticheat interference)."""

    def __init__(self, rules: Optional[Dict[str, str]] = None):
        self.rules: Dict[str, str] = {k.lower(): v for k, v in (rules or {}).items()}
        self._active_rule: Optional[str] = None

    def check_running(self) -> Optional[str]:
        if not self.rules:
            return None
        try:
            running = {p.info["name"].lower() for p in psutil.process_iter(["name"]) if p.info.get("name")}
            for exe_name, preset_id in self.rules.items():
                if exe_name in running:
                    self._active_rule = preset_id
                    return preset_id
        except Exception:
            pass
        self._active_rule = None
        return None
