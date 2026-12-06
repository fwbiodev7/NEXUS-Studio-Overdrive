"""NEXUS Bridge — Virtual ESP32 ARGB 5V Controller Simulator & Protocol Codec."""
from dataclasses import dataclass, field
from typing import Dict, List
from core.capability_manager.models import RgbColor

BRIDGE_MAGIC = b"BRG3"
BRIDGE_PROTOCOL_VERSION = "3.0"


@dataclass
class BridgeChannel:
    channel_id: int
    name: str
    led_count: int = 24
    voltage: str = "5V_ARGB"  # Strictly 5V addressable; 12V RGB rejected on 5V header
    max_ma: int = 2500
    current_hex: str = "#00FF66"
    brightness: int = 100

    def estimated_ma(self) -> int:
        # Worst-case ~60mA per WS2812B LED at full white, scaled by brightness & channel sum
        c = RgbColor.from_hex(self.current_hex).scaled(self.brightness)
        load_factor = (c.r + c.g + c.b) / (255.0 * 3.0)
        return int(self.led_count * 60.0 * load_factor)


def encode_bridge_frame(channel_id: int, color: RgbColor, brightness: int, led_count: int) -> bytes:
    c = color.scaled(brightness)
    hdr = BRIDGE_MAGIC + bytes([channel_id & 0xFF, led_count & 0xFF, c.r, c.g, c.b])
    chk = sum(hdr) & 0xFF
    return hdr + bytes([chk])


class NexusBridgeSimulator:
    """Virtual ESP32 ARGB controller for safe protocol development & UI testing."""

    def __init__(self):
        self.connected = True
        self.port = "SIM-COM3"
        self.firmware_version = BRIDGE_PROTOCOL_VERSION
        self.channels: Dict[int, BridgeChannel] = {
            0: BridgeChannel(0, "Canal 1 — Fita Mesa (5V ARGB)", 30, "5V_ARGB", 2500),
            1: BridgeChannel(1, "Canal 2 — Gabinete / Fans (5V ARGB)", 24, "5V_ARGB", 2500),
        }
        self.last_frame_hex: str = ""

    def set_channel_color(self, channel_id: int, color: RgbColor, brightness: int = 100, voltage: str = "5V_ARGB") -> Dict[str, object]:
        if voltage != "5V_ARGB":
            return {"ok": False, "message": "Bloqueado por segurança elétrica: LEDs 12V RGB são incompatíveis com saída 5V ARGB."}
        ch = self.channels.get(channel_id)
        if not ch:
            return {"ok": False, "message": f"Canal {channel_id} não encontrado."}
        ch.current_hex = color.to_hex()
        ch.brightness = max(0, min(100, brightness))
        est = ch.estimated_ma()
        if est > ch.max_ma:
            return {"ok": False, "message": f"Limite de corrente excedido ({est}mA > {ch.max_ma}mA). Reduza o brilho."}
        frame = encode_bridge_frame(channel_id, color, ch.brightness, ch.led_count)
        self.last_frame_hex = frame.hex(" ").upper()
        return {"ok": True, "message": f"{ch.name} -> {ch.current_hex} ({est}mA)", "frame": self.last_frame_hex}

    def snapshot(self) -> Dict[str, object]:
        return {
            "connected": self.connected,
            "port": self.port,
            "protocol": self.firmware_version,
            "last_frame": self.last_frame_hex,
            "channels": [
                {
                    "channel_id": c.channel_id,
                    "name": c.name,
                    "led_count": c.led_count,
                    "voltage": c.voltage,
                    "max_ma": c.max_ma,
                    "estimated_ma": c.estimated_ma(),
                    "current_hex": c.current_hex,
                    "brightness": c.brightness,
                }
                for c in self.channels.values()
            ],
        }
