# NEXUS RGB — Universal Control Hub

Independent, modular desktop peripheral and RGB lighting hub for Windows, starting with native reverse-engineered support for the **ELG KAUS Wireless (MGKS)** mouse and extensible backends for **OpenRGB SDK** and **Windows Dynamic Lighting**.

> **Disclaimer:** Independent open-architecture project with no official affiliation with ELG, ASUS, Gigabyte, Kingston, or Telink.

## Key Findings (ELG KAUS Wireless — VID `0x248A`)
- **PIDs:** `0x8208` (USB Wired) / `0x8373` (2.4GHz Wireless Dongle, `MAPLE AGIT MOUSE`).
- **Configuration Interface:** `MI_02&COL02` (`UsagePage 0xFF91`, `Usage 0x0000`, 33-byte Output/Input reports via `WriteFile`/`ReadFile`).
- **Lighting Command (`0x40F9F0` in `MouseHub.exe`):** Sends `0C 21 0B 00 00 <mode_id>`. Arbitrary RGB color bytes (`#00FF66`) are **not** serialized by `MouseHub.exe`.

## Running Locally
```powershell
python app\main.py
```

## Running Tests
```powershell
python -m pytest tests\ -v
```
