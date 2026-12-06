"""Controlled physical test for ELG KAUS modes 1 and 6 (with query & restore to 0)."""
import ctypes
from ctypes import wintypes
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backends.native_hid.win_hid import _get_api, enumerate_hid_interfaces
from devices.elg_kaus.device import is_valid_kaus_config_interface
from devices.elg_kaus.protocol import (
    KAUS_PIDS,
    KAUS_REPORT_LEN,
    KAUS_VID,
    build_lighting_mode_packet,
    build_query_packet,
)


def send_and_recv(handle, api, pkt: bytes) -> bytes:
    padded = pkt[:KAUS_REPORT_LEN].ljust(KAUS_REPORT_LEN, b"\x00")
    out_buf = ctypes.create_string_buffer(padded, KAUS_REPORT_LEN)
    written = wintypes.DWORD(0)
    ok = api.kernel32.WriteFile(handle, out_buf, KAUS_REPORT_LEN, ctypes.byref(written), None)
    if not ok:
        raise OSError(f"WriteFile failed: {ctypes.GetLastError()}")
    in_buf = ctypes.create_string_buffer(KAUS_REPORT_LEN)
    read_bytes = wintypes.DWORD(0)
    ok_r = api.kernel32.ReadFile(handle, in_buf, KAUS_REPORT_LEN, ctypes.byref(read_bytes), None)
    if not ok_r:
        return b""
    return in_buf.raw[:read_bytes.value]


def main():
    ifaces = [i for i in enumerate_hid_interfaces(KAUS_VID, KAUS_PIDS) if is_valid_kaus_config_interface(i)]
    if not ifaces:
        print("ERROR: ELG KAUS MI_02&COL02 interface not found.")
        return 1
    iface = ifaces[0]
    print(f"Target: VID=0x{iface.vid:04X} PID=0x{iface.pid:04X} {iface.mi}&{iface.col} UsagePage=0x{iface.usage_page:04X}")

    api = _get_api()
    handle = api.kernel32.CreateFileW(iface.path, 0xC0000000, 3, None, 3, 0, None)
    if handle == wintypes.HANDLE(-1).value:
        print(f"ERROR: CreateFileW failed: {ctypes.GetLastError()}")
        return 1

    try:
        for label, pkt in [
            ("Query (0C 1F FF)", build_query_packet()),
            ("Mode 1 (Static/DB1)", build_lighting_mode_packet(1)),
            ("Mode 6 (Neon/DB6)", build_lighting_mode_packet(6)),
            ("Restore Mode 0 (Off)", build_lighting_mode_packet(0)),
        ]:
            resp = send_and_recv(handle, api, pkt)
            print(f"{label}:")
            print(f"  TX: {pkt[:16].hex(' ').upper()}")
            print(f"  RX: {resp[:16].hex(' ').upper()} (len={len(resp)})")
            if "Mode 1" in label or "Mode 6" in label:
                time.sleep(1.5)
    finally:
        api.kernel32.CloseHandle(handle)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
