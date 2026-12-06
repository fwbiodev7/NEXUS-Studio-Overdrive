"""Expanded Effect Library (Classic, Natural, Tech, Cinematic, and DARKLIGHT Collection)."""
import colorsys
import math
from dataclasses import dataclass, field
from typing import Dict, List
from core.capability_manager.models import RgbColor


@dataclass(frozen=True)
class EffectDefinition:
    effect_id: str
    name: str
    category: str  # Clássicos, Naturais, Tecnológicos, Cinematográficos, Coleção DARKLIGHT
    palette: List[str]
    default_speed: int
    description: str
    low_flash: bool = True


EFFECT_LIBRARY: List[EffectDefinition] = [
    # Clássicos
    EffectDefinition("static", "Estático", "Clássicos", ["#00FF66"], 0, "Cor sólida uniforme sem animação."),
    EffectDefinition("breathing", "Respiração", "Clássicos", ["#00FF66", "#001A0D"], 40, "Transição suave entre a cor principal e escuro."),
    EffectDefinition("pulse", "Pulsação", "Clássicos", ["#00FF66", "#7CFFB2"], 55, "Pulsação rítmica entre duas tonalidades."),
    EffectDefinition("rainbow", "Arco-íris", "Clássicos", ["#FF0040", "#FFAE00", "#00FF66", "#00CFFF", "#B026FF"], 45, "Espectro contínuo distribuído pelo setup."),
    EffectDefinition("color_cycle", "Ciclo de Cores", "Clássicos", ["#00FF66", "#00CFFF", "#B026FF", "#FF1744"], 35, "Alternância gradual sincronizada entre cores."),
    EffectDefinition("wave", "Onda", "Clássicos", ["#00FF66", "#002B18"], 60, "Onda direcional atravessando os componentes."),
    EffectDefinition("chase", "Corrida", "Clássicos", ["#00FF66", "#080B0A"], 70, "Pulso luminoso percorrendo a ordem espacial."),
    EffectDefinition("gradient", "Gradiente", "Clássicos", ["#00FF66", "#00CFFF"], 20, "Degradê espacial estático ou deslizante."),
    EffectDefinition("spiral", "Espiral", "Clássicos", ["#00FF66", "#7CFFB2", "#00A86B"], 55, "Rotação angular contínua pelo layout 2D."),
    EffectDefinition("alternating", "Alternância", "Clássicos", ["#00FF66", "#7CFFB2"], 50, "Alterna pares e ímpares entre duas cores."),
    EffectDefinition("stars", "Estrelas", "Clássicos", ["#D9FFE8", "#040A07"], 50, "Cintilações sutis sobre base escura."),
    EffectDefinition("comet", "Cometa", "Clássicos", ["#7CFFB2", "#002B18"], 65, "Feixe intenso com cauda suave."),
    EffectDefinition("cascade", "Cascata", "Clássicos", ["#00FF66", "#00A86B", "#002B18"], 55, "Queda vertical contínua pelo setup."),
    EffectDefinition("dissolve", "Dissolução", "Clássicos", ["#00FF66", "#080B0A"], 45, "Aparição e desvanecimento orgânico."),

    # Naturais
    EffectDefinition("aurora_boreal", "Aurora Boreal", "Naturais", ["#00FF66", "#00CFFF", "#7B2CBF"], 30, "Ondas lentas de verde, azul e violeta."),
    EffectDefinition("ocean_depths", "Ocean Depths", "Naturais", ["#002B5B", "#00B4D8", "#CAF0F8"], 35, "Transições profundas entre azul, ciano e branco."),
    EffectDefinition("wildfire", "Wildfire", "Naturais", ["#D00000", "#FF6D00", "#FFBA08"], 65, "Variações orgânicas de fogo."),
    EffectDefinition("thunderstorm", "Thunderstorm", "Naturais", ["#0B1D51", "#1B3B6F", "#E0FBFC"], 50, "Base azul noturna com descargas suaves opcionais.", low_flash=True),
    EffectDefinition("nebula", "Nebula", "Naturais", ["#3C096C", "#4361EE", "#F72585"], 35, "Nebulosa suave em roxo, azul e magenta."),
    EffectDefinition("forest", "Forest", "Naturais", ["#004B23", "#008000", "#70E000"], 30, "Verdes naturais com respiração tranquila."),
    EffectDefinition("solar_eclipse", "Solar Eclipse", "Naturais", ["#090909", "#FFB703", "#FFF3B0"], 25, "Transição entre preto, dourado e branco quente."),
    EffectDefinition("cosmic_dust", "Cosmic Dust", "Naturais", ["#0B090A", "#7CFFB2", "#9D4EDD"], 40, "Poeira estelar sutil sobre fundo escuro."),

    # Tecnológicos
    EffectDefinition("cyber_grid", "Cyber Grid", "Tecnológicos", ["#00F5D4", "#00BBF9", "#9B5DE5"], 55, "Ondas geométricas sincronizadas."),
    EffectDefinition("neon_circuit", "Neon Circuit", "Tecnológicos", ["#00FF66", "#00CFFF", "#101512"], 65, "Pulsos digitais percorrendo o circuito."),
    EffectDefinition("digital_rain", "Digital Rain", "Tecnológicos", ["#00FF41", "#008F11", "#001A00"], 70, "Cascatas verdes estilo terminal."),
    EffectDefinition("data_stream", "Data Stream", "Tecnológicos", ["#35E884", "#0A2E1A"], 60, "Fluxo contínuo de pacotes luminosos."),
    EffectDefinition("reactor", "Reactor", "Tecnológicos", ["#00FF66", "#D9FFE8", "#002B18"], 50, "Pulsação energética concentrada."),
    EffectDefinition("quantum", "Quantum", "Tecnológicos", ["#00F0FF", "#7B2CBF"], 45, "Transições procedurais entre ciano e violeta."),
    EffectDefinition("glitch", "Glitch", "Tecnológicos", ["#00FF66", "#FF0055", "#00CFFF"], 55, "Variações digitais controladas sem flashes agressivos."),

    # Cinematográficos
    EffectDefinition("crimson_cathedral", "Crimson Cathedral", "Cinematográficos", ["#660708", "#B80024", "#D4AF37"], 25, "Vermelho escuro com acento dourado discreto."),
    EffectDefinition("midnight", "Midnight", "Cinematográficos", ["#03045E", "#023E8A", "#90E0EF"], 25, "Azul profundo com destaques sutis."),
    EffectDefinition("monochrome", "Monochrome", "Cinematográficos", ["#FFFFFF", "#6C757D", "#121212"], 30, "Escala minimalista entre branco, cinza e preto."),
    EffectDefinition("blood_moon", "Blood Moon", "Cinematográficos", ["#2B0007", "#B80024", "#FF1744"], 25, "Carmesim intenso com pulsação lenta."),
    EffectDefinition("frozen_kingdom", "Frozen Kingdom", "Cinematográficos", ["#7CE8FF", "#CAF0F8", "#FFFFFF"], 30, "Azul gelo e branco suave."),
    EffectDefinition("void", "Void", "Cinematográficos", ["#10002B", "#3C096C", "#7B2CBF"], 35, "Roxo sombrio com dissoluções lentas."),

    # Coleção Exclusiva DARKLIGHT
    EffectDefinition("dl_deus_das_historias", "Deus das Histórias", "Coleção DARKLIGHT",
                     ["#002B18", "#00A86B", "#00FF66", "#7CFFB2", "#D9FFE8"], 35,
                     "Ondas esmeralda orgânicas com filamentos branco-esverdeados e pulsação mágica."),
    EffectDefinition("dl_ultimate_loki", "Ultimate Loki", "Coleção DARKLIGHT",
                     ["#002B18", "#00FF66", "#D9FFE8", "#D4AF37"], 45,
                     "Acúmulo progressivo de energia esmeralda com expansão e brilho dourado discreto."),
    EffectDefinition("dl_ruptura_arcana", "Ruptura Arcana", "Coleção DARKLIGHT",
                     ["#39FF14", "#002B18", "#FFFFFF"], 65,
                     "Pulsação energética intensa e ondas rápidas em verde neon e branco."),
    EffectDefinition("dl_gothic_eclipse", "Gothic Eclipse", "Coleção DARKLIGHT",
                     ["#090909", "#43000D", "#B80024", "#FF1744"], 25,
                     "Atmosfera gótica com sombras predominantes e pulsação carmesim lenta."),
    EffectDefinition("dl_serafim_carmesim", "Serafim Carmesim", "Coleção DARKLIGHT",
                     ["#B80024", "#FF1744", "#FFF3E0", "#D4AF37"], 40,
                     "Expansão simétrica em vermelho intenso, branco quente e dourado."),
    EffectDefinition("dl_arconte", "Arconte", "Coleção DARKLIGHT",
                     ["#00FF66", "#3C096C", "#D9FFE8"], 40,
                     "Alternância espectral entre verde esmeralda, roxo profundo e branco esverdeado."),
]


def _lerp(c1: RgbColor, c2: RgbColor, t: float) -> RgbColor:
    t = max(0.0, min(1.0, t))
    return RgbColor(int(c1.r + (c2.r - c1.r) * t), int(c1.g + (c2.g - c1.g) * t), int(c1.b + (c2.b - c1.b) * t))


def sample_palette(palette: List[RgbColor], t: float) -> RgbColor:
    if not palette:
        return RgbColor(0, 255, 102)
    if len(palette) == 1:
        return palette[0]
    t = t % 1.0
    pos = t * (len(palette) - 1)
    idx = int(pos)
    frac = pos - idx
    return _lerp(palette[idx], palette[min(idx + 1, len(palette) - 1)], frac)


def evaluate_effect(
    effect_id: str,
    palette: List[RgbColor],
    t_sec: float,
    speed: int = 50,
    x: float = 0.5,
    y: float = 0.5,
    direction_deg: float = 0.0,
) -> RgbColor:
    """Evaluate any effect from EFFECT_LIBRARY at (x, y, t_sec)."""
    c0 = palette[0] if palette else RgbColor(0, 255, 102)
    c1 = palette[1] if len(palette) > 1 else RgbColor(0, 0, 0)
    spd = 0.18 + (max(1, min(100, speed)) / 100.0) * 2.4
    phase = t_sec * spd
    rad = math.radians(direction_deg)
    proj = x * math.cos(rad) + y * math.sin(rad)

    if effect_id == "static":
        return c0
    if effect_id in ("rainbow",):
        h = (phase * 0.16 + proj * 0.45) % 1.0
        r, g, b = colorsys.hsv_to_rgb(h, 1.0, 1.0)
        return RgbColor(int(r * 255), int(g * 255), int(b * 255))
    if effect_id in ("breathing", "dl_gothic_eclipse", "blood_moon", "forest"):
        k = (math.sin(phase * 1.8) + 1.0) * 0.5
        return sample_palette(palette, k)
    if effect_id in ("pulse", "reactor", "dl_serafim_carmesim", "dl_ultimate_loki"):
        k = (math.sin(phase * 2.4 - math.hypot(x - 0.5, y - 0.5) * 3.0) + 1.0) * 0.5
        return sample_palette(palette, k)
    if effect_id in ("wave", "aurora_boreal", "ocean_depths", "dl_deus_das_historias", "dl_ruptura_arcana", "cyber_grid", "data_stream"):
        k = (math.sin(phase * 2.6 - proj * 4.5) + 1.0) * 0.5
        return sample_palette(palette, k)
    if effect_id in ("cascade", "digital_rain"):
        k = (phase * 0.7 - y) % 1.0
        return sample_palette(palette, k)
    if effect_id == "spiral":
        ang = (math.atan2(y - 0.5, x - 0.5) / (2 * math.pi) + 0.5 + phase * 0.3) % 1.0
        return sample_palette(palette, ang)
    if effect_id in ("stars", "cosmic_dust", "thunderstorm"):
        spark = abs(math.sin(phase * 3.5 + x * 11.3 + y * 7.9)) ** 6
        return _lerp(c0, palette[-1], spark * 0.85)
    if effect_id in ("alternating", "dl_arconte"):
        idx = int(phase * 1.5 + (0 if x < 0.5 else 1)) % len(palette)
        return palette[idx]
    if effect_id in ("wildfire", "flame"):
        f = 0.5 + 0.5 * math.sin(phase * 6.0 + x * 4.0) * math.cos(phase * 3.1 + y * 3.0)
        return sample_palette(palette, f)
    if effect_id == "glitch":
        step = int(phase * 4.0)
        idx = (step * 7 + int(x * 3)) % len(palette)
        return palette[idx]
    # Smooth cycle / gradient / transition / dissolve fallback
    k = (phase * 0.35 + proj * 0.5) % 1.0
    return sample_palette(palette, k)
