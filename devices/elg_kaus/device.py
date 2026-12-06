"""ELG KAUS Wireless (MGKS) device controller."""
from typing import Optional
from backends.base import DeviceController
from backends.native_hid.win_hid import HidInterfaceInfo, HidTransport
from core.capability_manager.models import (
    ApplyResult,
    ApplyStatus,
    CapabilityState,
    DeviceCapabilities,
    DeviceInfo,
    LightingModeInfo,
    RgbColor,
)
from devices.elg_kaus.protocol import (
    KAUS_LIGHTING_MODES,
    KAUS_PID_USB,
    KAUS_PIDS,
    KAUS_REPORT_LEN,
    KAUS_USAGE,
    KAUS_USAGE_PAGE,
    KAUS_VID,
    build_button_map_packet,
    build_dpi_packet,
    build_lighting_mode_packet,
    build_system_packet,
)


def is_valid_kaus_config_interface(iface: HidInterfaceInfo) -> bool:
    """Strict safety validator: only allow MI_02&COL02 vendor config interface."""
    return (
        iface.vid == KAUS_VID
        and iface.pid in KAUS_PIDS
        and iface.usage_page == KAUS_USAGE_PAGE
        and iface.usage == KAUS_USAGE
        and iface.output_len == KAUS_REPORT_LEN
    )


class ElgKausController(DeviceController):
    def __init__(self, interface: HidInterfaceInfo, transport: Optional[HidTransport] = None):
        self._iface = interface
        self._transport = transport or HidTransport(interface, validator=is_valid_kaus_config_interface)
        conn = "USB" if interface.pid == KAUS_PID_USB else "2.4GHz"
        modes = [
            LightingModeInfo(mode_id=mid, name=label, supports_color=False, supports_brightness=False, supports_speed=False)
            for mid, label in KAUS_LIGHTING_MODES.items()
        ]
        self._info = DeviceInfo(
            device_id=f"elg_kaus_{interface.pid:04x}",
            name="ELG KAUS Wireless (MGKS)",
            category="mouse",
            backend="native_hid",
            connection=conn,
            vid=interface.vid,
            pid=interface.pid,
            connected=True,
            controllable=True,
            hardware_key=f"{interface.vid:04X}:{interface.pid:04X}",
            capabilities=DeviceCapabilities(
                static_color=CapabilityState.UNKNOWN,
                custom_rgb=CapabilityState.UNSUPPORTED,
                preset_effects=CapabilityState.SUPPORTED,
                brightness=CapabilityState.UNSUPPORTED,
                speed=CapabilityState.UNSUPPORTED,
                individual_zones=CapabilityState.UNSUPPORTED,
                dpi=CapabilityState.SUPPORTED,
                polling_rate=CapabilityState.SUPPORTED,
                sensor_settings=CapabilityState.SUPPORTED,
                battery=CapabilityState.UNKNOWN,
            ),
            modes=modes,
            zones=["Mouse Body / Logo (Single Zone)"],
            notes=(
                "Static analysis of MouseHub.exe (0x40F9F0) shows only 0C 21 0B 00 00 <mode> is sent; "
                "arbitrary RGB bytes are not serialized by the official software."
            ),
        )

    @property
    def info(self) -> DeviceInfo:
        return self._info

    def connect(self) -> bool:
        return self._transport.open()

    def disconnect(self) -> None:
        self._transport.close()

    def apply_color(self, color: RgbColor, brightness: int = 100) -> ApplyResult:
        return ApplyResult(
            status=ApplyStatus.UNSUPPORTED,
            device_id=self._info.device_id,
            message="RGB personalizado não confirmado no hardware; mouse mantém efeito nativo.",
        )

    def apply_buttons(self, slots: list[int]) -> ApplyResult:
        pkt = build_button_map_packet(slots)
        return self._send_packet(pkt, "Mapeamento de botões aplicado no mouse.")

    def apply_mode(
        self, mode_id: int, brightness: int = 100, speed: int = 50, color: Optional[RgbColor] = None
    ) -> ApplyResult:
        if mode_id not in KAUS_LIGHTING_MODES:
            return ApplyResult(
                status=ApplyStatus.UNSUPPORTED,
                device_id=self._info.device_id,
                message=f"Mode {mode_id} is not in the known KAUS mode table.",
            )
        pkt = build_lighting_mode_packet(mode_id)
        if not self._transport.is_open and not self._transport.open():
            return ApplyResult(
                status=ApplyStatus.FAILED,
                device_id=self._info.device_id,
                message="Falha ao abrir interface HID de configuração do ELG KAUS (MI_02&COL02).",
            )
        try:
            self._transport.write_output_report(pkt)
            return ApplyResult(
                status=ApplyStatus.SENT,
                device_id=self._info.device_id,
                message=f"Modo {mode_id} ({KAUS_LIGHTING_MODES[mode_id]}) enviado para MI_02&COL02.",
                raw_hex=pkt[:8].hex(" ").upper(),
            )
        except Exception as exc:
            return ApplyResult(
                status=ApplyStatus.FAILED,
                device_id=self._info.device_id,
                message=f"Erro na escrita HID: {exc}",
            )

    def apply_dpi(self, stages: list[int], active_index: int) -> ApplyResult:
        pkt = build_dpi_packet(stages, active_index)
        return self._send_packet(pkt, f"DPI atualizado (estágio ativo #{active_index + 1}: {stages[active_index]} DPI).")

    def apply_system_settings(
        self, report_rate: int = 4, debounce: int = 8, sleep_light: int = 4, esports: int = 1, lod: int = 1, scroll: int = 1
    ) -> ApplyResult:
        pkt = build_system_packet(report_rate, debounce, sleep_light, esports, lod, scroll)
        return self._send_packet(pkt, "Configurações de desempenho/sensor enviadas (polling/LOD/debounce/sono).")

    def _send_packet(self, pkt: bytes, success_msg: str) -> ApplyResult:
        if not self._transport.is_open and not self._transport.open():
            return ApplyResult(ApplyStatus.FAILED, "Falha ao abrir interface MI_02&COL02.", self._info.device_id)
        try:
            self._transport.write_output_report(pkt)
            return ApplyResult(ApplyStatus.SENT, success_msg, self._info.device_id, pkt[:10].hex(" ").upper())
        except Exception as exc:
            return ApplyResult(ApplyStatus.FAILED, f"Erro HID: {exc}", self._info.device_id)

    def turn_off_lighting(self) -> ApplyResult:
        return self.apply_mode(0)
