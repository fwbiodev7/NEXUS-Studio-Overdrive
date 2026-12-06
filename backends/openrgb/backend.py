"""OpenRGB SDK TCP client backend (protocol magic 'ORGB', default 127.0.0.1:6742)."""
import socket
import struct
from typing import List, Optional
from backends.base import BackendInterface, DeviceController
from core.capability_manager.models import (
    ApplyResult,
    ApplyStatus,
    CapabilityState,
    DeviceCapabilities,
    DeviceInfo,
    LightingModeInfo,
    RgbColor,
    ZoneInfo,
)

ORGB_MAGIC = b"ORGB"
NET_PACKET_ID_REQUEST_CONTROLLER_COUNT = 0
NET_PACKET_ID_REQUEST_CONTROLLER_DATA = 1
NET_PACKET_ID_REQUEST_PROTOCOL_VERSION = 40
NET_PACKET_ID_SET_CLIENT_NAME = 50
NET_PACKET_ID_RGBCONTROLLER_UPDATELEDS = 1050
NET_PACKET_ID_RGBCONTROLLER_UPDATEZONELEDS = 1051
NET_PACKET_ID_RGBCONTROLLER_SETCUSTOMMODE = 1100
NET_PACKET_ID_RGBCONTROLLER_UPDATEMODE = 1101

OPENRGB_TYPE_MAP = {
    0: "motherboard",
    1: "ram",
    2: "gpu",
    3: "cooler",
    4: "led_strip",
    5: "keyboard",
    6: "mouse",
    7: "mousemat",
    8: "headset",
    9: "headset_stand",
    10: "gamepad",
    11: "light",
    12: "speaker",
    13: "virtual",
    14: "storage",
    15: "case",
    16: "microphone",
    17: "accessory",
}


def _pack_pkt(dev_idx: int, pkt_id: int, data: bytes = b"") -> bytes:
    return ORGB_MAGIC + struct.pack("<III", dev_idx, pkt_id, len(data)) + data


def _recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("OpenRGB socket closed")
        buf.extend(chunk)
    return bytes(buf)


def _recv_pkt(sock: socket.socket):
    hdr = _recv_exact(sock, 16)
    if hdr[:4] != ORGB_MAGIC:
        raise ValueError("Invalid OpenRGB magic")
    dev_idx, pkt_id, length = struct.unpack("<III", hdr[4:])
    payload = _recv_exact(sock, length) if length else b""
    return dev_idx, pkt_id, payload


def _read_str(buf: bytes, off: int):
    slen = struct.unpack_from("<H", buf, off)[0]
    off += 2
    s = buf[off:off + max(0, slen - 1)].decode("utf-8", errors="replace")
    return s, off + slen


class OpenRgbDeviceController(DeviceController):
    def __init__(self, idx: int, info: DeviceInfo, num_leds: int, sock_factory):
        self._idx = idx
        self._info = info
        self._num_leds = num_leds
        self._sock_factory = sock_factory

    @property
    def info(self) -> DeviceInfo:
        return self._info

    def connect(self) -> bool:
        return True

    def disconnect(self) -> None:
        pass

    def apply_color(self, color: RgbColor, brightness: int = 100) -> ApplyResult:
        sock = self._sock_factory()
        if sock is None:
            return ApplyResult(ApplyStatus.FAILED, "Servidor OpenRGB desconectado.", self._info.device_id)
        c = color.scaled(brightness)
        led_data = struct.pack("<BBBx", c.r, c.g, c.b) * max(1, self._num_leds)
        payload = struct.pack("<IH", 4 + 2 + len(led_data), max(1, self._num_leds)) + led_data
        try:
            sock.sendall(_pack_pkt(self._idx, NET_PACKET_ID_RGBCONTROLLER_SETCUSTOMMODE))
            sock.sendall(_pack_pkt(self._idx, NET_PACKET_ID_RGBCONTROLLER_UPDATELEDS, payload))
            return ApplyResult(
                ApplyStatus.SENT,
                f"Cor {color.to_hex()} ({brightness}%) enviada via OpenRGB SDK.",
                self._info.device_id,
            )
        except Exception as exc:
            return ApplyResult(ApplyStatus.FAILED, f"Falha ao enviar para OpenRGB: {exc}", self._info.device_id)

    def apply_zone_color(self, zone_id: int, color: RgbColor, brightness: int = 100) -> ApplyResult:
        sock = self._sock_factory()
        if sock is None:
            return ApplyResult(ApplyStatus.FAILED, "Servidor OpenRGB desconectado.", self._info.device_id)
        zones = self._info.zone_details
        if not (0 <= zone_id < len(zones)):
            return ApplyResult(ApplyStatus.UNSUPPORTED, f"Zona {zone_id} inválida.", self._info.device_id)
        z = zones[zone_id]
        c = color.scaled(brightness)
        led_data = struct.pack("<BBBx", c.r, c.g, c.b) * max(1, z.leds_count)
        payload = struct.pack("<IIH", 4 + 4 + 2 + len(led_data), zone_id, max(1, z.leds_count)) + led_data
        try:
            sock.sendall(_pack_pkt(self._idx, NET_PACKET_ID_RGBCONTROLLER_SETCUSTOMMODE))
            sock.sendall(_pack_pkt(self._idx, NET_PACKET_ID_RGBCONTROLLER_UPDATEZONELEDS, payload))
            return ApplyResult(
                ApplyStatus.SENT,
                f"Zona '{z.name}' -> {color.to_hex()} ({brightness}%) enviada.",
                self._info.device_id,
            )
        except Exception as exc:
            return ApplyResult(ApplyStatus.FAILED, f"Falha na zona '{z.name}': {exc}", self._info.device_id)

    def apply_mode(
        self, mode_id: int, brightness: int = 100, speed: int = 50, color: Optional[RgbColor] = None
    ) -> ApplyResult:
        return ApplyResult(ApplyStatus.UNSUPPORTED, "Mode switching via OpenRGB SDK not yet bound.", self._info.device_id)

    def turn_off_lighting(self) -> ApplyResult:
        return self.apply_color(RgbColor(0, 0, 0), brightness=0)


class OpenRgbBackend(BackendInterface):
    def __init__(self, host: str = "127.0.0.1", port: int = 6742):
        self._host = host
        self._port = port
        self._sock: Optional[socket.socket] = None
        self._status = "unavailable (not connected)"
        self._controllers: List[DeviceController] = []

    @property
    def name(self) -> str:
        return "openrgb"

    @property
    def status(self) -> str:
        return self._status

    def discover(self) -> List[DeviceController]:
        self.shutdown()
        try:
            s = socket.create_connection((self._host, self._port), timeout=0.6)
            s.settimeout(1.5)
            s.sendall(_pack_pkt(0, NET_PACKET_ID_SET_CLIENT_NAME, b"NEXUS RGB\x00"))
            s.sendall(_pack_pkt(0, NET_PACKET_ID_REQUEST_PROTOCOL_VERSION, struct.pack("<I", 3)))
            _, _, ver_payload = _recv_pkt(s)
            server_ver = struct.unpack("<I", ver_payload[:4])[0] if len(ver_payload) >= 4 else 0
            proto_ver = min(server_ver, 3)

            s.sendall(_pack_pkt(0, NET_PACKET_ID_REQUEST_CONTROLLER_COUNT))
            _, _, cnt_payload = _recv_pkt(s)
            count = struct.unpack("<I", cnt_payload[:4])[0]
            self._sock = s
            found: List[DeviceController] = []
            for idx in range(count):
                s.sendall(_pack_pkt(idx, NET_PACKET_ID_REQUEST_CONTROLLER_DATA, struct.pack("<I", proto_ver)))
                _, _, data = _recv_pkt(s)
                ctrl = self._parse_controller(idx, data, proto_ver)
                if ctrl:
                    found.append(ctrl)
            self._controllers = found
            self._status = f"active (OpenRGB SDK v{proto_ver}, {len(found)} device(s))"
            return found
        except Exception:
            self._status = f"unavailable (no OpenRGB SDK server on {self._host}:{self._port})"
            return []

    def _parse_controller(self, idx: int, data: bytes, proto_ver: int = 3) -> Optional[DeviceController]:
        try:
            off = 4  # data_size
            dev_type = struct.unpack_from("<i", data, off)[0]
            off += 4
            name, off = _read_str(data, off)
            vendor, off = _read_str(data, off)
            _, off = _read_str(data, off)  # description
            _, off = _read_str(data, off)  # version
            _, off = _read_str(data, off)  # serial
            location, off = _read_str(data, off)
            num_modes = struct.unpack_from("<H", data, off)[0]
            off += 2 + 4  # num_modes + active_mode
            modes: List[LightingModeInfo] = []
            for m_idx in range(num_modes):
                m_name, off = _read_str(data, off)
                # value(4), flags(4), speed_min(4), speed_max(4)
                off += 16
                if proto_ver >= 3:
                    off += 8  # brightness_min(4), brightness_max(4)
                # colors_min(4), colors_max(4), speed(4)
                off += 12
                if proto_ver >= 3:
                    off += 4  # brightness(4)
                # direction(4), color_mode(4)
                off += 8
                num_mode_colors = struct.unpack_from("<H", data, off)[0]
                off += 2 + num_mode_colors * 4
                modes.append(LightingModeInfo(mode_id=m_idx, name=m_name, supports_color=True))
            num_zones = struct.unpack_from("<H", data, off)[0]
            off += 2
            zones: List[str] = []
            zone_details: List[ZoneInfo] = []
            for z_idx in range(num_zones):
                z_name, off = _read_str(data, off)
                # zone_type(4), leds_min(4), leds_max(4), leds_count(4)
                _, _, _, leds_count = struct.unpack_from("<IIII", data, off)
                off += 16
                matrix_len = struct.unpack_from("<H", data, off)[0]
                off += 2 + matrix_len
                zones.append(z_name)
                zone_details.append(ZoneInfo(zone_id=z_idx, name=z_name, leds_count=leds_count))
            num_leds = struct.unpack_from("<H", data, off)[0]

            has_direct = any(m.name.lower() == "direct" for m in modes)
            cat = OPENRGB_TYPE_MAP.get(dev_type, "accessory")
            display_name = (
                name if (not vendor or name.lower().startswith(vendor.lower())) else f"{vendor} {name}".strip()
            )
            info = DeviceInfo(
                device_id=f"openrgb_{idx}",
                name=display_name or f"OpenRGB Device #{idx}",
                category=cat,
                backend="openrgb",
                connection=location or "OpenRGB SDK",
                connected=True,
                controllable=True,
                capabilities=DeviceCapabilities(
                    static_color=CapabilityState.SUPPORTED,
                    custom_rgb=CapabilityState.SUPPORTED,
                    preset_effects=CapabilityState.SUPPORTED if modes else CapabilityState.UNSUPPORTED,
                    realtime_direct=CapabilityState.SUPPORTED if has_direct else CapabilityState.UNSUPPORTED,
                    brightness=CapabilityState.SUPPORTED,
                    individual_zones=CapabilityState.SUPPORTED if len(zones) > 1 else CapabilityState.UNSUPPORTED,
                ),
                modes=modes,
                zones=zones,
                zone_details=zone_details,
            )
            return OpenRgbDeviceController(idx, info, num_leds, lambda: self._sock)
        except Exception:
            return None

    def shutdown(self) -> None:
        if self._sock is not None:
            try:
                self._sock.close()
            except Exception:
                pass
            self._sock = None
        self._controllers = []
