# Relatório Forense — RGB Personalizado do ELG KAUS Wireless (MGKS)

## 1. Evidências Binárias em `MouseHub.exe`
1. **Ponto único de envio HID:** Toda escrita HID passa por `SendAndRecv` (`0x43A8F0`) -> `hid_write` (`0x43BEB0`) -> `WriteFile` na interface `MI_02&COL02` (`UsagePage 0xFF91`, `Usage 0x0000`, `33` bytes).
2. **Todos os 6 chamadores de `0x43A8F0`:**
   - `0x40EAC0` (`0C 51 ...`): Macros.
   - `0x40F220` (`0C 08 14 00 ...`): Botões.
   - `0x40F380` (`0C 63 10 00 ...`): 7 estágios de DPI.
   - `0x40F710` (`0C 61 0B 00 ...`): Polling rate, debounce, sleep, esports, sensor, LOD, scroll.
   - `0x40F9F0` (`0C 21 0B 00 00 <modo>`): **Iluminação** (zera bytes `6..32`).
   - `0x40FA50` (`0C 1F FF ...`): Consulta inicial.
3. **Varredura de padrões `0C 20 / 0C 21 / 0C 22` em `.text`:** Apenas `0x40FA22` (`0x40F9F0`) constrói pacote de iluminação. Não há nenhuma outra função oculta enviando bytes RGB.
4. **Comparação USB (`PID 8208`) vs Wireless 2.4 GHz (`PID 8373`):** `MouseHub.exe` utiliza exatamente a mesma função `0x40F9F0` para ambos os modos; não existe comando RGB exclusivo para modo cabeado no software oficial.
5. **`dpi_group*_rgb` (`0x41D9F0`) e `color_value`/`brightness`/`speed` (`0x429E..`/`0x42BA..`):** Usados apenas para exibição na UI / SQLite / exportação XML, nunca serializados para o barramento HID.

## 2. Conclusão Técnica
- **Software oficial (`MouseHub.exe` v1.0.0.3):** Comprovadamente incapaz de enviar cores RGB personalizadas.
- **Firmware do mouse:** Classificado como **"RGB personalizado não confirmado"** (sem comando documentado em fontes públicas para `248A:8208`/`8373` além de `0C 21 0B 00 00 <modo>`). Sem fuzzing ou envio de comandos desconhecidos, não há base segura para escrita experimental.
