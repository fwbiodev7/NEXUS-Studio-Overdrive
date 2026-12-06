"""ELG KAUS Wireless (MGKS) HID protocol codec (VID 0x248A, PIDs 0x8208 / 0x8373)."""
from typing import Dict, List

KAUS_VID = 0x248A
KAUS_PID_USB = 0x8208
KAUS_PID_24G = 0x8373
KAUS_PIDS = {KAUS_PID_USB, KAUS_PID_24G}

KAUS_USAGE_PAGE = 0xFF91
KAUS_USAGE = 0x0000
KAUS_REPORT_LEN = 33
REPORT_ID = 0x0C

# Modes observed in MouseHub.exe (t_light_data & 1033.lan)
# Note: MouseHub.exe (0x40F9F0) only serializes mode_id into byte 5.
KAUS_LIGHTING_MODES: Dict[int, str] = {
    0: "Desligado",
    1: "Estático Monocromático (Modo 1)",
    2: "Respiração",
    3: "Espectro",
    4: "Fluxo",
    5: "Corrida",
    6: "Neon",
}

KAUS_BUTTON_NAMES: Dict[int, str] = {
    0: "Botão Esquerdo",
    1: "Botão Direito",
    2: "Scroll (Meio)",
    3: "Voltar (Lateral)",
    4: "Avançar (Lateral)",
}

KAUS_POLLING_RATES: Dict[int, str] = {
    1: "125 Hz (Economia de bateria)",
    2: "250 Hz (Uso geral)",
    3: "500 Hz (Equilibrado)",
    4: "1000 Hz (Máxima responsividade)",
}


def build_button_map_packet(slots: List[int]) -> bytes:
    """Build 0C 08 14 00 <4B * 5 slots> button mapping packet (observed at 0x40F220).
    Default slots: [0x00011000, 0x00021000, 0x00041000, 0x00101000, 0x00081000]
    """
    if len(slots) != 5:
        raise ValueError("slots must have 5 entries")
    pkt = bytearray(KAUS_REPORT_LEN)
    pkt[0] = REPORT_ID
    pkt[1] = 0x08
    pkt[2] = 0x14
    pkt[3] = 0x00
    for i, val in enumerate(slots):
        off = 4 + i * 4
        pkt[off:off + 4] = int(val).to_bytes(4, "little")
    return bytes(pkt)


def build_query_packet() -> bytes:
    """Build 0C 1F FF startup query packet (observed at 0x40FA7C)."""
    pkt = bytearray(KAUS_REPORT_LEN)
    pkt[0] = REPORT_ID
    pkt[1] = 0x1F
    pkt[2] = 0xFF
    return bytes(pkt)


def build_lighting_mode_packet(mode_id: int) -> bytes:
    """Build 0C 21 0B 00 00 <mode_id> lighting packet (observed at 0x40F9F0)."""
    if not (0 <= mode_id <= 255):
        raise ValueError(f"mode_id out of range: {mode_id}")
    pkt = bytearray(KAUS_REPORT_LEN)
    pkt[0] = REPORT_ID
    pkt[1] = 0x21
    pkt[2] = 0x0B
    pkt[3] = 0x00
    pkt[4] = 0x00
    pkt[5] = mode_id
    return bytes(pkt)


def build_dpi_packet(stages: List[int], active_index: int) -> bytes:
    """Build 0C 63 10 00 <count> <idx> <dpi0_le16>... packet (observed at 0x40F380)."""
    if not (1 <= len(stages) <= 7):
        raise ValueError("stages must contain 1..7 entries")
    if not (0 <= active_index < len(stages)):
        raise ValueError("active_index out of range")
    pkt = bytearray(KAUS_REPORT_LEN)
    pkt[0] = REPORT_ID
    pkt[1] = 0x63
    pkt[2] = 0x10
    pkt[3] = 0x00
    pkt[4] = 6  # MouseHub.exe hardcodes count=6 at 0x40F425
    pkt[5] = active_index
    for i, dpi in enumerate(stages[:7]):
        if not (50 <= dpi <= 26000):
            raise ValueError(f"DPI value out of safe range (50..26000): {dpi}")
        off = 6 + i * 2
        pkt[off] = dpi & 0xFF
        pkt[off + 1] = (dpi >> 8) & 0xFF
    return bytes(pkt)


def build_system_packet(
    report_rate: int = 4,
    debounce: int = 8,
    sleep_light: int = 4,
    esports: int = 1,
    lod: int = 1,
    scroll: int = 1,
) -> bytes:
    """Build 0C 61 0B 00 ... system/sensor packet (observed at 0x40F710)."""
    pkt = bytearray(KAUS_REPORT_LEN)
    pkt[0] = REPORT_ID
    pkt[1] = 0x61
    pkt[2] = 0x0B
    pkt[3] = 0x00
    pkt[4] = 0x00
    pkt[5] = report_rate & 0xFF
    pkt[6] = report_rate & 0xFF
    pkt[7] = report_rate & 0xFF
    pkt[8] = 0x0F
    pkt[9] = debounce & 0xFF
    pkt[10] = sleep_light & 0xFF
    pkt[11] = esports & 0xFF
    pkt[12] = 0x00
    pkt[13] = lod & 0xFF
    pkt[14] = scroll & 0xFF
    return bytes(pkt)
