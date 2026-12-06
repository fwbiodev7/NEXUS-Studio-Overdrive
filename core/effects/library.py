"""NEXUS Studio 3.0 — Procedural Effect Library (62 distinct effects across 7 collections)."""
import colorsys
import math
from dataclasses import dataclass
from typing import List
from core.capability_manager.models import RgbColor


@dataclass(frozen=True)
class EffectDefinition:
    effect_id: str
    name: str
    category: str
    palette: List[str]
    default_speed: int
    description: str
    seed: int = 1
    low_flash: bool = True


EFFECT_LIBRARY: List[EffectDefinition] = [
    # Clássicos (14)
    EffectDefinition("static", "Estático", "Clássicos", ["#00FF66"], 0, "Cor sólida uniforme sem animação."),
    EffectDefinition("breathing", "Respiração", "Clássicos", ["#00FF66", "#001A0D"], 40, "Transição suave entre a cor principal e escuro."),
    EffectDefinition("pulse", "Pulsação", "Clássicos", ["#00FF66", "#7CFFB2"], 55, "Pulsação rítmica entre duas tonalidades."),
    EffectDefinition("rainbow", "Arco-íris", "Clássicos", ["#FF0040", "#FFAE00", "#00FF66", "#00CFFF", "#B026FF"], 45, "Espectro contínuo distribuído pelo setup."),
    EffectDefinition("color_cycle", "Ciclo de Cores", "Clássicos", ["#00FF66", "#00CFFF", "#B026FF", "#FF1744"], 35, "Alternância gradual sincronizada entre cores."),
    EffectDefinition("wave", "Onda", "Clássicos", ["#00FF66", "#002B18"], 60, "Onda direcional atravessando os componentes."),
    EffectDefinition("chase", "Corrida", "Clássicos", ["#00FF66", "#080B0A"], 70, "Pulso luminoso percorrendo a ordem espacial."),
    EffectDefinition("gradient", "Gradiente", "Clássicos", ["#00FF66", "#00CFFF"], 20, "Degradê espacial contínuo."),
    EffectDefinition("spiral", "Espiral", "Clássicos", ["#00FF66", "#7CFFB2", "#00A86B"], 55, "Rotação angular contínua pelo layout 2D."),
    EffectDefinition("alternating", "Alternância", "Clássicos", ["#00FF66", "#7CFFB2"], 50, "Alterna pares e ímpares entre duas cores."),
    EffectDefinition("stars", "Estrelas", "Clássicos", ["#D9FFE8", "#040A07"], 50, "Cintilações sutis sobre base escura."),
    EffectDefinition("comet", "Cometa", "Clássicos", ["#7CFFB2", "#002B18"], 65, "Feixe intenso com cauda suave."),
    EffectDefinition("cascade", "Cascata", "Clássicos", ["#00FF66", "#00A86B", "#002B18"], 55, "Queda vertical contínua pelo setup."),
    EffectDefinition("dissolve", "Dissolução", "Clássicos", ["#00FF66", "#080B0A"], 45, "Aparição e desvanecimento orgânico."),

    # Natureza (8)
    EffectDefinition("aurora_boreal", "Aurora Boreal", "Natureza", ["#00FF66", "#00CFFF", "#7B2CBF"], 30, "Ondas lentas de verde, azul e violeta."),
    EffectDefinition("ocean_depths", "Ocean Depths", "Natureza", ["#002B5B", "#00B4D8", "#CAF0F8"], 35, "Transições profundas entre azul, ciano e branco."),
    EffectDefinition("wildfire", "Wildfire", "Natureza", ["#D00000", "#FF6D00", "#FFBA08"], 65, "Variações orgânicas de fogo."),
    EffectDefinition("thunderstorm", "Thunderstorm", "Natureza", ["#0B1D51", "#1B3B6F", "#E0FBFC"], 50, "Base azul noturna com descargas suaves opcionais."),
    EffectDefinition("forest", "Forest", "Natureza", ["#004B23", "#008000", "#70E000"], 30, "Verdes naturais com respiração tranquila."),
    EffectDefinition("bioluminescence", "Bioluminescence", "Natureza", ["#001F2B", "#00F5D4", "#85FFB6"], 35, "Brilho orgânico abissal em ciano e esmeralda."),
    EffectDefinition("emerald_mist", "Emerald Mist", "Natureza", ["#001B10", "#00A86B", "#85FFB6"], 25, "Névoa esmeralda lenta de baixa saturação."),
    EffectDefinition("emerald_veil", "Emerald Veil", "Natureza", ["#080A09", "#00E878", "#85FFB6"], 30, "Ondas esmeralda suaves com transições atmosféricas."),

    # Cosmos (10)
    EffectDefinition("nebula", "Nebula", "Cosmos", ["#3C096C", "#4361EE", "#F72585"], 35, "Nebulosa suave em roxo, azul e magenta."),
    EffectDefinition("solar_eclipse", "Solar Eclipse", "Cosmos", ["#090909", "#FFB703", "#FFF3B0"], 25, "Transição entre preto, dourado e branco quente."),
    EffectDefinition("cosmic_dust", "Cosmic Dust", "Cosmos", ["#0B090A", "#7CFFB2", "#9D4EDD"], 40, "Poeira estelar sutil sobre fundo escuro."),
    EffectDefinition("event_horizon", "Event Horizon", "Cosmos", ["#10002B", "#5A189A", "#E0AAFF"], 40, "Distorção espacial em roxo profundo com anéis luminosos."),
    EffectDefinition("solar_collapse", "Solar Collapse", "Cosmos", ["#FF5400", "#FFBD00", "#FFF3B0"], 55, "Energia dourada e laranja acumulando-se e expandindo."),
    EffectDefinition("black_hole", "Black Hole", "Cosmos", ["#050507", "#3C096C", "#9D4EDD"], 35, "Movimento circular com redução gradual de brilho ao centro."),
    EffectDefinition("stellar_forge", "Stellar Forge", "Cosmos", ["#370617", "#E85D04", "#FFD166"], 50, "Partículas douradas e vermelhas simulando energia estelar."),
    EffectDefinition("eternal_night", "Eternal Night", "Cosmos", ["#03045E", "#240046", "#90E0EF"], 25, "Azul profundo, violeta e pequenos pontos luminosos."),
    EffectDefinition("solar_flare", "Solar Flare", "Cosmos", ["#9D0208", "#F48C06", "#FFEA00"], 60, "Erupções solares assimétricas pelo setup."),
    EffectDefinition("stardust", "Stardust", "Cosmos", ["#0A0E17", "#A8DADC", "#F1FAEE"], 35, "Brilhos estelares determinísticos em baixa densidade."),

    # Tecnologia (13)
    EffectDefinition("cyber_grid", "Cyber Grid", "Tecnologia", ["#00F5D4", "#00BBF9", "#9B5DE5"], 55, "Ondas geométricas sincronizadas."),
    EffectDefinition("neon_circuit", "Neon Circuit", "Tecnologia", ["#00FF66", "#00CFFF", "#101512"], 65, "Pulsos digitais percorrendo o circuito."),
    EffectDefinition("digital_rain", "Digital Rain", "Tecnologia", ["#00FF41", "#008F11", "#001A00"], 70, "Cascatas verdes estilo terminal."),
    EffectDefinition("data_stream", "Data Stream", "Tecnologia", ["#35E884", "#0A2E1A"], 60, "Fluxo contínuo de pacotes luminosos."),
    EffectDefinition("reactor", "Reactor", "Tecnologia", ["#00FF66", "#D9FFE8", "#002B18"], 50, "Pulsação energética concentrada."),
    EffectDefinition("quantum", "Quantum", "Tecnologia", ["#00F0FF", "#7B2CBF"], 45, "Transições procedurais entre ciano e violeta."),
    EffectDefinition("glitch", "Glitch", "Tecnologia", ["#00FF66", "#FF0055", "#00CFFF"], 55, "Variações digitais controladas sem flashes agressivos."),
    EffectDefinition("arc_reactor", "Arc Reactor", "Tecnologia", ["#00B4D8", "#90E0EF", "#FFFFFF"], 50, "Energia ciano e branca concentrada com pulsos radiais."),
    EffectDefinition("doom_protocol", "Doom Protocol", "Tecnologia", ["#080A09", "#008F4C", "#00E878"], 45, "Verde metálico, sombras escuras e pulsos controlados."),
    EffectDefinition("cyber_matrix", "Cyber Matrix", "Tecnologia", ["#001B10", "#00FF66", "#85FFB6"], 65, "Cascatas digitais verdes com variação procedural."),
    EffectDefinition("chronos", "Chronos", "Tecnologia", ["#00F5D4", "#00A86B", "#FFE066"], 45, "Ondas temporais com alternância de direção e velocidade."),
    EffectDefinition("tesseract", "Tesseract", "Tecnologia", ["#03045E", "#00B4D8", "#CAF0F8"], 40, "Planos geométricos em azul cibernético."),
    EffectDefinition("plasma_core", "Plasma Core", "Tecnologia", ["#3C096C", "#00E878", "#85FFB6"], 55, "Núcleo de plasma oscilando entre violeta e esmeralda."),

    # Cinematográficos (8)
    EffectDefinition("crimson_cathedral", "Crimson Cathedral", "Cinematográficos", ["#660708", "#B80024", "#D4AF37"], 25, "Vermelho escuro com acento dourado discreto."),
    EffectDefinition("midnight", "Midnight", "Cinematográficos", ["#03045E", "#023E8A", "#90E0EF"], 25, "Azul profundo com destaques sutis."),
    EffectDefinition("monochrome", "Monochrome", "Cinematográficos", ["#FFFFFF", "#6C757D", "#121212"], 30, "Escala minimalista entre branco, cinza e preto."),
    EffectDefinition("blood_moon", "Blood Moon", "Cinematográficos", ["#2B0007", "#B80024", "#FF1744"], 25, "Carmesim intenso com pulsação lenta."),
    EffectDefinition("frozen_kingdom", "Frozen Kingdom", "Cinematográficos", ["#7CE8FF", "#CAF0F8", "#FFFFFF"], 30, "Azul gelo e branco suave."),
    EffectDefinition("void", "Void", "Cinematográficos", ["#10002B", "#3C096C", "#7B2CBF"], 35, "Roxo sombrio com dissoluções lentas."),
    EffectDefinition("absolute_zero", "Absolute Zero", "Cinematográficos", ["#023E8A", "#90E0EF", "#FFFFFF"], 35, "Cristalização glacial em azul claro, branco e ciano."),
    EffectDefinition("horizon", "Horizon", "Cinematográficos", ["#1B263B", "#415A77", "#E0E1DD"], 25, "Transição atmosférica inspirada em crepúsculo."),

    # Minimalistas (3)
    EffectDefinition("phantom_pulse", "Phantom Pulse", "Minimalistas", ["#080A09", "#171E19", "#00E878"], 30, "Pulsos discretos sobre base escura grafite."),
    EffectDefinition("obsidian_pulse", "Obsidian Pulse", "Minimalistas", ["#090909", "#27352C", "#85FFB6"], 25, "Brilho minimalista de baixíssimo contraste."),
    EffectDefinition("vortex", "Vortex", "Minimalistas", ["#101512", "#00A86B", "#F2F7F4"], 40, "Rotação suave e limpa ao redor do centro."),

    # Coleção Exclusiva DARKLIGHT (6)
    EffectDefinition("dl_deus_das_historias", "Deus das Histórias", "DARKLIGHT",
                     ["#001B10", "#002B18", "#00A86B", "#00FF66", "#7CFFB2", "#D9FFE8"], 35,
                     "Filamentos orgânicos esmeralda, ondas temporais e núcleos branco-esverdeados."),
    EffectDefinition("dl_ultimate_loki", "Ultimate Loki", "DARKLIGHT",
                     ["#002B18", "#00FF66", "#D9FFE8", "#D4AF37"], 45,
                     "Acúmulo gradual de energia, expansão radial e destaques dourados discretos."),
    EffectDefinition("dl_ruptura_arcana", "Ruptura Arcana", "DARKLIGHT",
                     ["#002B18", "#39FF14", "#D9FFE8"], 65,
                     "Ondas energéticas rápidas com pulsação intensa e variações orgânicas."),
    EffectDefinition("dl_gothic_eclipse", "Gothic Eclipse", "DARKLIGHT",
                     ["#090909", "#43000D", "#B80024", "#FF1744"], 25,
                     "Atmosfera gótica com sombras predominantes e pulsação carmesim lenta."),
    EffectDefinition("dl_serafim_carmesim", "Serafim Carmesim", "DARKLIGHT",
                     ["#B80024", "#FF1744", "#FFF3E0", "#D4AF37"], 40,
                     "Expansão simétrica ascendente em vermelho intenso, branco quente e dourado."),
    EffectDefinition("dl_arconte", "Arconte", "DARKLIGHT",
                     ["#00FF66", "#3C096C", "#D9FFE8"], 40,
                     "Alternância espectral suave entre verde esmeralda, roxo profundo e dissolução."),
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
    seed: int = 1,
) -> RgbColor:
    """Deterministic procedural evaluator for all 62 effects."""
    c0 = palette[0] if palette else RgbColor(0, 255, 102)
    spd = 0.18 + (max(1, min(100, speed)) / 100.0) * 2.4
    phase = t_sec * spd + (seed * 0.13)
    rad = math.radians(direction_deg)
    proj = x * math.cos(rad) + y * math.sin(rad)
    dist = math.hypot(x - 0.5, y - 0.5)

    if effect_id == "static":
        return c0
    if effect_id == "rainbow":
        h = (phase * 0.16 + proj * 0.45) % 1.0
        r, g, b = colorsys.hsv_to_rgb(h, 1.0, 1.0)
        return RgbColor(int(r * 255), int(g * 255), int(b * 255))
    if effect_id in ("breathing", "dl_gothic_eclipse", "blood_moon", "forest", "emerald_mist", "obsidian_pulse"):
        k = (math.sin(phase * 1.8) + 1.0) * 0.5
        return sample_palette(palette, k)
    if effect_id in ("pulse", "reactor", "arc_reactor", "solar_collapse", "dl_serafim_carmesim", "dl_ultimate_loki", "phantom_pulse"):
        k = (math.sin(phase * 2.4 - dist * 3.5) + 1.0) * 0.5
        return sample_palette(palette, k)
    if effect_id in ("black_hole", "event_horizon"):
        ang = (math.atan2(y - 0.5, x - 0.5) / (2 * math.pi) + 0.5 + phase * 0.25) % 1.0
        col = sample_palette(palette, ang)
        atten = min(1.0, dist * 1.8 + 0.15) if effect_id == "black_hole" else 1.0
        return RgbColor(int(col.r * atten), int(col.g * atten), int(col.b * atten))
    if effect_id in ("dl_deus_das_historias",):
        # Multi-frequency organic temporal filaments + highlights
        w1 = math.sin(phase * 2.1 - proj * 4.2)
        w2 = math.cos(phase * 1.3 + y * 5.0 - x * 2.1)
        spark = max(0.0, math.sin(phase * 3.7 + x * 9.0 + y * 7.0)) ** 8
        k = max(0.0, min(1.0, 0.45 + 0.35 * (w1 * 0.6 + w2 * 0.4) + 0.35 * spark))
        return sample_palette(palette, k)
    if effect_id in ("wave", "aurora_boreal", "ocean_depths", "dl_ruptura_arcana", "cyber_grid", "data_stream", "emerald_veil", "chronos"):
        dir_flip = -1.0 if (effect_id == "chronos" and int(phase * 0.5) % 2 == 1) else 1.0
        k = (math.sin(phase * 2.6 * dir_flip - proj * 4.5) + 1.0) * 0.5
        return sample_palette(palette, k)
    if effect_id in ("cascade", "digital_rain", "cyber_matrix"):
        k = (phase * 0.7 - y + math.sin(x * 12.0) * 0.15) % 1.0
        return sample_palette(palette, k)
    if effect_id in ("spiral", "vortex"):
        ang = (math.atan2(y - 0.5, x - 0.5) / (2 * math.pi) + 0.5 + phase * 0.3) % 1.0
        return sample_palette(palette, ang)
    if effect_id in ("stars", "cosmic_dust", "thunderstorm", "stardust", "stellar_forge", "eternal_night"):
        spark = abs(math.sin(phase * 3.5 + x * 11.3 + y * 7.9)) ** 6
        return _lerp(c0, palette[-1], spark * 0.85)
    if effect_id in ("alternating", "dl_arconte"):
        idx = int(phase * 1.5 + (0 if x < 0.5 else 1)) % len(palette)
        return palette[idx]
    if effect_id in ("wildfire", "flame", "solar_flare", "plasma_core"):
        f = 0.5 + 0.5 * math.sin(phase * 6.0 + x * 4.0) * math.cos(phase * 3.1 + y * 3.0)
        return sample_palette(palette, f)
    if effect_id == "glitch":
        step = int(phase * 4.0)
        idx = (step * 7 + int(x * 3)) % len(palette)
        return palette[idx]
    k = (phase * 0.35 + proj * 0.5) % 1.0
    return sample_palette(palette, k)
