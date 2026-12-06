"""NEXUS Worlds — 6 Distinct Artistic Theme Collections (37 Worlds)."""
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class NexusWorld:
    world_id: str
    name: str
    collection: str
    palette: List[str]
    effect_id: str
    accent_hex: str
    mood: str


NEXUS_WORLDS: List[NexusWorld] = [
    # DARKLIGHT (7)
    NexusWorld("dl_deus_das_historias", "Deus das Histórias", "DARKLIGHT", ["#001B10", "#002B18", "#00A86B", "#00FF66", "#7CFFB2", "#D9FFE8"], "dl_deus_das_historias", "#00FF66", "Energia arcana e linhas temporais esmeralda"),
    NexusWorld("dl_ultimate_loki", "Ultimate Loki", "DARKLIGHT", ["#002B18", "#00FF66", "#D9FFE8", "#D4AF37"], "dl_ultimate_loki", "#00FF66", "Acúmulo radial verde e dourado"),
    NexusWorld("dl_ruptura_arcana", "Ruptura Arcana", "DARKLIGHT", ["#002B18", "#39FF14", "#D9FFE8"], "dl_ruptura_arcana", "#39FF14", "Ondas mágicas rápidas e intensas"),
    NexusWorld("dl_gothic_eclipse", "Gothic Eclipse", "DARKLIGHT", ["#090909", "#2B3A4A", "#43000D", "#B80024", "#FF1744"], "dl_gothic_eclipse", "#FF1744", "Noite gótica chuvosa e eclipse carmesim"),
    NexusWorld("dl_serafim_carmesim", "Serafim Carmesim", "DARKLIGHT", ["#B80024", "#FF1744", "#FFF3E0", "#D4AF37"], "dl_serafim_carmesim", "#FF1744", "Expansão simétrica carmesim e dourada"),
    NexusWorld("dl_arconte", "Arconte", "DARKLIGHT", ["#00FF66", "#3C096C", "#D9FFE8"], "dl_arconte", "#7CFFB2", "Alternância espectral verde e violeta"),
    NexusWorld("dl_coracao_eclipse", "Coração do Eclipse", "DARKLIGHT", ["#050507", "#7A0018", "#FF1744"], "pulse", "#FF1744", "Escuridão profunda com pulsação central"),

    # Cyberpunk (6)
    NexusWorld("cp_neon_district", "Neon District", "Cyberpunk", ["#00F5D4", "#00BBF9", "#F72585"], "cyber_grid", "#00F5D4", "Distrito neon de alta densidade"),
    NexusWorld("cp_digital_rain", "Digital Rain", "Cyberpunk", ["#00FF41", "#008F11", "#001A00"], "digital_rain", "#00FF41", "Cascatas verdes estilo terminal"),
    NexusWorld("cp_night_city", "Night City", "Cyberpunk", ["#0B132B", "#FF007F", "#00E5FF"], "neon_circuit", "#00E5FF", "Horizonte noturno magenta e ciano"),
    NexusWorld("cp_chrome", "Chrome", "Cyberpunk", ["#2B2D42", "#8D99AE", "#EDF2F4"], "gradient", "#8D99AE", "Metálico frio de alto contraste"),
    NexusWorld("cp_quantum_reactor", "Quantum Reactor", "Cyberpunk", ["#00F0FF", "#7B2CBF", "#FFFFFF"], "quantum", "#00F0FF", "Reator quântico procedural"),
    NexusWorld("cp_cyber_grid", "Cyber Grid", "Cyberpunk", ["#00F5D4", "#00BBF9", "#9B5DE5"], "cyber_grid", "#00BBF9", "Malha geométrica sincronizada"),

    # Cósmica (6)
    NexusWorld("cos_nebula", "Nebula", "Cósmica", ["#3C096C", "#4361EE", "#F72585"], "nebula", "#F72585", "Nebulosa interestelar violeta"),
    NexusWorld("cos_aurora", "Aurora Boreal", "Cósmica", ["#00FF66", "#00CFFF", "#7B2CBF"], "aurora_boreal", "#00FF66", "Véu polar esmeralda e ciano"),
    NexusWorld("cos_black_hole", "Black Hole", "Cósmica", ["#050507", "#3C096C", "#9D4EDD"], "black_hole", "#9D4EDD", "Singularidade gravitacional"),
    NexusWorld("cos_supernova", "Supernova", "Cósmica", ["#FF5400", "#FFBD00", "#FFFFFF"], "solar_collapse", "#FFBD00", "Explosão estelar dourada"),
    NexusWorld("cos_solar_eclipse", "Solar Eclipse", "Cósmica", ["#090909", "#FFB703", "#FFF3B0"], "solar_eclipse", "#FFB703", "Coroa solar dourada"),
    NexusWorld("cos_cosmic_dust", "Cosmic Dust", "Cósmica", ["#0B090A", "#7CFFB2", "#9D4EDD"], "cosmic_dust", "#7CFFB2", "Poeira cósmica cintilante"),

    # Natural (6)
    NexusWorld("nat_enchanted_forest", "Enchanted Forest", "Natural", ["#004B23", "#008000", "#70E000"], "forest", "#70E000", "Floresta esmeralda viva"),
    NexusWorld("nat_ocean_depths", "Ocean Depths", "Natural", ["#002B5B", "#00B4D8", "#CAF0F8"], "ocean_depths", "#00B4D8", "Correntes abissais azuis"),
    NexusWorld("nat_thunderstorm", "Thunderstorm", "Natural", ["#0B1D51", "#1B3B6F", "#E0FBFC"], "thunderstorm", "#90E0EF", "Tempestade noturna controlada"),
    NexusWorld("nat_wildfire", "Wildfire", "Natural", ["#D00000", "#FF6D00", "#FFBA08"], "wildfire", "#FF6D00", "Chamas orgânicas dinâmicas"),
    NexusWorld("nat_frozen_lake", "Frozen Lake", "Natural", ["#023E8A", "#90E0EF", "#FFFFFF"], "absolute_zero", "#90E0EF", "Superfície glacial cristalina"),
    NexusWorld("nat_midnight_rain", "Midnight Rain", "Natural", ["#03045E", "#023E8A", "#90E0EF"], "cascade", "#48CAE4", "Chuva noturna serena"),

    # Minimalista (6)
    NexusWorld("min_pure_white", "Pure White", "Minimalista", ["#FFFFFF"], "static", "#FFFFFF", "Branco uniforme minimalista"),
    NexusWorld("min_stealth", "Stealth", "Minimalista", ["#000000"], "static", "#42594C", "Iluminação desligada"),
    NexusWorld("min_monochrome", "Monochrome", "Minimalista", ["#FFFFFF", "#6C757D", "#121212"], "monochrome", "#ADB5BD", "Escala de cinza refinada"),
    NexusWorld("min_obsidian", "Obsidian", "Minimalista", ["#090909", "#27352C", "#85FFB6"], "obsidian_pulse", "#85FFB6", "Grafite fosco com brilho mínimo"),
    NexusWorld("min_emerald_clean", "Emerald Clean", "Minimalista", ["#00FF66"], "static", "#00FF66", "Verde esmeralda sólido"),
    NexusWorld("min_crimson_clean", "Crimson Clean", "Minimalista", ["#B80024"], "static", "#B80024", "Carmesim sólido"),

    # Retro Pixel (6)
    NexusWorld("ret_arcade_night", "Arcade Night", "Retro Pixel", ["#FF006E", "#8338EC", "#3A86FF"], "rainbow", "#FF006E", "Fliperama 16-bit noturno"),
    NexusWorld("ret_crt_terminal", "CRT Terminal", "Retro Pixel", ["#00FF41", "#003B00"], "cyber_matrix", "#00FF41", "Fósforo verde clássico"),
    NexusWorld("ret_retro_console", "Retro Console", "Retro Pixel", ["#E63946", "#F1FAEE", "#457B9D"], "alternating", "#E63946", "Paleta clássica de console"),
    NexusWorld("ret_pixel_dungeon", "Pixel Dungeon", "Retro Pixel", ["#1B1B2F", "#E43F5A", "#162447"], "stars", "#E43F5A", "Masmorra sombria em pixel art"),
    NexusWorld("ret_synthwave", "Synthwave", "Retro Pixel", ["#FF007F", "#7928CA", "#00DFD8"], "wave", "#FF007F", "Horizonte retrowave anos 80"),
    NexusWorld("ret_midnight_arcade", "Midnight Arcade", "Retro Pixel", ["#0D0221", "#0F084B", "#26408B"], "pulse", "#55FFA3", "Neon discreto da madrugada"),
]
