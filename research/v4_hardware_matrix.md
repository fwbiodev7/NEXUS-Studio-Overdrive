# Matriz de Compatibilidade V4 — Project Overdrive

| Dispositivo | Classificação Real | Backend | Capacidade Software Oficial | Capacidade NEXUS 4.0 |
|---|---|---|---|---|
| **ASUS TUF GAMING A520M-PLUS II** (`0B05:19AF`) | Totalmente compatível | OpenRGB SDK (`127.0.0.1:6742`) | Armoury Crate / Aura | Cor estática, Direct Mode, zonas (`Aura Mainboard`, `ARGB 1`, `ARGB 2`), 62 efeitos + Studio |
| **Kingston Fury DDR4 DRAM** | Totalmente compatível (requer confirmação visual física dos LEDs) | OpenRGB SDK (`127.0.0.1:6742`) | Kingston FURY CTRL | Cor estática, Direct Mode, `Fury Slot 1` & `Slot 2`, 62 efeitos + Studio |
| **ELG KAUS Wireless (MGKS)** (`248A:8373` / `8208`) | Parcialmente compatível | `native_hid` (`MI_02&COL02`, `0xFF91`) | `MouseHub.exe`: modos `0..6`, DPI (7 estágios), polling, LOD, debounce, botões, macros | Modos `0..6`, DPI 7 estágios, polling `125..1000 Hz`, LOD `1..3mm`, botões, macros locais. **RGB personalizado não confirmado** |
| **Gigabyte RTX 3050 Gaming OC 8G** (`10DE:2584` / `1458:4134`) | Somente leitura (Monitoramento ativo) | NVML (`NEXUS Performance`) | RGB Fusion 2.0 / GCC | Monitoramento real (uso %, °C, VRAM, Watts); RGB requer OpenRGB elevado com PawnIO I2C ou GCC |
| **Teclado Semico USB** (`1A2C:96F5`) | Somente leitura / Em investigação | `inventory_only` | OEM sem protocolo público | Enumerado em modo somente leitura; nenhuma escrita HID experimental |
| **NEXUS Bridge (ESP32 Sim)** | Simulador Virtual | `core/bridge/esp32_sim.py` | N/A | Simulação 5V ARGB, cálculo de mA e framing `BRG3` |
