# NEXUS RGB — Hardware & Compatibility Matrix (Current PC)

Generated from read-only local hardware & service audit (`research/pc_inventory.txt`, `tools/hid_enum.py`).

| Component | Detected Hardware | Connection / ID | RGB Confirmed | Software Control Confirmed | Target Backend | Status & Notes |
|---|---|---|---|---|---|---|
| **Mouse** | **ELG KAUS Wireless (MGKS)** (`MAPLE AGIT MOUSE`) | USB `248A:8208` / 2.4GHz `248A:8373` (`MI_02&COL02`, `0xFF91:0x0000`) | Yes (physical RGB mouse) | **Partial** (`0C 21 0B 00 00 <mode>` in `MouseHub.exe`) | `native_hid` (`devices/elg_kaus`) | **Custom static RGB (`#00FF66`) NOT serialized by `MouseHub.exe`**; only 1-byte mode index observed. Requires authorized physical test to verify if mode `1` (`Estático Monocromático` in DB) or unexposed bytes work. |
| **Motherboard & ARGB Headers** | **ASUSTeK TUF GAMING A520M-PLUS II** | USB `0B05:19AF` (`MI_02`) — ASUS Aura LED Controller | Yes (ASUS Aura USB Gen2) | Yes (supported by OpenRGB & SignalRGB) | `openrgb` (or `native_hid` Aura `0xEC` protocol) | Fans/strips/watercooler connected to 12V RGB / 5V ARGB headers are exposed as zones of `0B05:19AF`. **Contention:** `SignalRgb.Service` is currently running. |
| **GPU** | **NVIDIA GeForce RTX 3050** (Gigabyte `SUBSYS_41341458`) | PCI `10DE:2584` (`1458:4134`) | Unknown (requires physical check) | Potentially via OpenRGB (Gigabyte RGB Fusion 2.0 I2C) | `openrgb` | Do **not** scan raw SMBus/I2C directly; delegate to OpenRGB SDK if user enables OpenRGB. |
| **RAM** | **Kingston `KF3200C16D4/8GX`** (2x 8GB DDR4) | SMBus / SPD | Unlikely (part number is non-RGB FURY Beast; `FuryContorller_Service` is Stopped) | No | `openrgb` (if RGB) | Requires manual confirmation; `KF3200C16D4/8GX` is typically non-RGB. |
| **Keyboard** | **USB Gaming Keyboard** (OEM Semico) | USB `1A2C:96F5` (`MI_01&COL03`, `COL07`) | Unknown (requires physical check) | No (proprietary/undocumented HID) | `native_hid` (future) | Detected; no lighting protocol confirmed yet. |
| **Gamepad** | **Xbox 360 Controller** | USB `045E:028E` | No (ring LED only) | No | N/A | Excluded from RGB sync. |

## Active Software & Services Detected
- **`SignalRgb.Service` (Running):** Competes for exclusive/shared HID access to `0B05:19AF` and peripherals. NEXUS RGB will warn when active rather than terminating it automatically.
- **`logi_lamparray_service` (Running):** Logitech LampArray background service.
- **`FuryContorller_Service` (Stopped):** Kingston FURY CTRL service.
- **Windows Dynamic Lighting:** Present (`HKCU\Software\Microsoft\Lighting`, `AmbientLightingEnabled = 0`).
- **OpenRGB:** Not currently installed (`OpenRGB.exe` not found in standard paths).
