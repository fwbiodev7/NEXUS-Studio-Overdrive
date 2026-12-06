# ELG KAUS Wireless (MGKS) — Protocol & Reverse Engineering Findings

## 1. Device Identification (Verified)
- **VID:** `0x248A` (Telink Semiconductor)
- **PID (USB Wired):** `0x8208` (from `config.xml`)
- **PID (2.4GHz Wireless Dongle):** `0x8373` (verified live via `tools/hid_enum.py`)
- **Product String:** `MAPLE AGIT MOUSE` (verified live)
- **Manufacturer String:** `Telink` (verified live)
- **Target Configuration Interface (Verified in `MouseHub.exe` @ `0x4123B9` & `0x4126F4`):**
  - `MI_02&COL02`
  - `UsagePage`: `0xFF91`
  - `Usage`: `0x0000`
  - `InputReportByteLength`: `33` bytes
  - `OutputReportByteLength`: `33` bytes
  - `FeatureReportByteLength`: `0` bytes (uses `WriteFile` / `ReadFile`, NOT `HidD_SetFeature`)

## 2. Protocol Framing (Verified in `MouseHub.exe`)
All HID communication in `MouseHub.exe` passes through a single function `SendAndRecv` (`0x43A8F0`), which:
1. Copies a 65-byte buffer, calls `hid_write` (`0x43BEB0` -> `WriteFile`) with `OutputReportByteLength` (`33` bytes).
2. Calls `hid_read_timeout` (`0x43BF90` -> `ReadFile`) up to 5 times with a 30ms timeout and `InputReportByteLength` (`33` bytes).

### Known Commands (from `0x40EAC0`–`0x40FA9A`)
| Command Bytes (Hex) | Function VA | Purpose |
|---|---|---|
| `0C 1F FF 00 ...` | `0x40FA50` | Startup query / handshake |
| `0C 21 0B 00 00 <mode>` | `0x40F9F0` | **Lighting mode** (`<mode>` = `light_mode` index) |
| `0C 61 0B 00 <rr0> <rr1> <rr2> 0F <debounce> <sleep_light> <esports> 00 <lod> <scroll>` | `0x40F710` | System / sensor / polling rate / sleep settings |
| `0C 63 10 00 <count=6> <idx> <dpi0_lo> <dpi0_hi> ... <dpi6_hi>` | `0x40F380` | DPI stages and active index |
| `0C 08 14 00 ...` | `0x40F220` | Button remapping |
| `0C 51 <len> <off_lo> <off_hi> <data[27]>` | `0x40EAC0` | Macro upload (27-byte chunks) |

## 3. RGB Capability Classification (Gate 1)
- **Hypothesis A (Firmware accepts arbitrary RGB, UI hides it):** **Not supported by `MouseHub.exe` binary.** `MouseHub.exe`'s lighting packet builder (`0x40F9F0`) only writes `0C 21 0B 00 00 <mode>` and zeroes all remaining bytes. Even though `t_light_data` in `mouse-m3_datav1.db` and `1033.lan` contain OEM template fields (`color_value`, `brightness`, `speed`, `281=Static Single Color`), `MouseHub.exe` never serializes `color_value`, `brightness`, or `speed` into any HID report.
- **Hypothesis B (Firmware accepts only predefined effects/modes):** **Strongly supported.** `0x40F9F0` sends only a 1-byte `<mode>` index.
- **Hypothesis C (Additional brightness/speed params):** Not serialized by `MouseHub.exe`.
- **Hypothesis D (Unexposed static mode):** `t_light_data` lists mode `0` (Off), `1` (Static Monochromatic), `2` (Breathing), `3` (Spectrum), `4` (Flowing), `5` (Running), `6` (Neon), while `1033.lan` `311-315` lists Lights Off, Neon, Breathing, Flowing Light, Cloud Flow. Whether the mouse firmware itself implements mode `1` (Static) or responds to RGB bytes in `0C 21 ...` can only be determined safely by:
  1. Observing a read-only `0C 1F FF` query response, and
  2. (With user authorization) testing known official `0C 21 0B 00 00 <mode>` values (`0..6`) or capturing `MouseHub.exe` traffic.
