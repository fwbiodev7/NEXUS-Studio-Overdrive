"""Core capability, color, and device state models for NEXUS RGB."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class CapabilityState(str, Enum):
    SUPPORTED = "supported"
    PARTIAL = "partial"
    UNSUPPORTED = "unsupported"
    UNKNOWN = "unknown"


class ApplyStatus(str, Enum):
    PREVIEW = "preview"
    PENDING = "pending"
    SENT = "sent"
    CONFIRMED = "confirmed"
    UNSUPPORTED = "unsupported"
    ERROR = "error"


@dataclass(frozen=True)
class RgbColor:
    r: int
    g: int
    b: int

    def __post_init__(self):
        for name, val in (("r", self.r), ("g", self.g), ("b", self.b)):
            if not (0 <= val <= 255):
                raise ValueError(f"Channel {name} out of range 0..255: {val}")

    @classmethod
    def from_hex(cls, hex_str: str) -> "RgbColor":
        s = hex_str.strip().lstrip("#")
        if len(s) != 6:
            raise ValueError(f"Invalid hex color: {hex_str!r}")
        return cls(int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))

    def to_hex(self) -> str:
        return f"#{self.r:02X}{self.g:02X}{self.b:02X}"


@dataclass
class DeviceCapabilities:
    static_color: CapabilityState = CapabilityState.UNKNOWN
    custom_rgb: CapabilityState = CapabilityState.UNKNOWN
    preset_effects: CapabilityState = CapabilityState.UNKNOWN
    brightness: CapabilityState = CapabilityState.UNKNOWN
    speed: CapabilityState = CapabilityState.UNKNOWN
    individual_zones: CapabilityState = CapabilityState.UNKNOWN
    dpi: CapabilityState = CapabilityState.UNSUPPORTED
    polling_rate: CapabilityState = CapabilityState.UNSUPPORTED
    sensor_settings: CapabilityState = CapabilityState.UNSUPPORTED
    battery: CapabilityState = CapabilityState.UNKNOWN

    def to_dict(self) -> Dict[str, str]:
        return {k: v.value for k, v in self.__dict__.items()}


@dataclass
class LightingModeInfo:
    mode_id: int
    name: str
    supports_color: bool = False
    supports_brightness: bool = False
    supports_speed: bool = False


@dataclass
class ApplyResult:
    status: ApplyStatus
    message: str
    device_id: str = ""
    raw_hex: str = ""


@dataclass
class DeviceInfo:
    device_id: str
    name: str
    category: str  # mouse, motherboard, gpu, keyboard, ram, controller
    backend: str   # native_hid, openrgb, windows_dynamic_lighting, inventory_only
    connection: str  # USB, 2.4GHz, Bluetooth, PCI, Internal USB, N/A
    vid: Optional[int] = None
    pid: Optional[int] = None
    connected: bool = False
    controllable: bool = False
    capabilities: DeviceCapabilities = field(default_factory=DeviceCapabilities)
    modes: List[LightingModeInfo] = field(default_factory=list)
    zones: List[str] = field(default_factory=list)
    notes: str = ""
    hardware_key: str = ""  # Used for cross-backend deduplication (e.g., "0B05:19AF")
