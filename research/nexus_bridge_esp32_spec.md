# NEXUS Bridge — Especificação Técnica (ESP32 ARGB 5V)

## 1. Segurança Elétrica (5 V ARGB vs 12 V RGB)
- **5 V ARGB (Endereçável / WS2812B, SK6812):** 3 pinos (`+5V`, `DATA`, `GND`). Controle individual por LED.
- **12 V RGB (Analógico):** 4 pinos (`+12V`, `R`, `G`, `B`). **Incompatível** com pinos de 5 V do ESP32 (risco de dano imediato sem MOSFETs e fonte 12 V isolada). O protocolo NEXUS Bridge **recusa** configuração `12V_RGB` em canais `5V_ARGB`.
- **Limite de corrente:** Máximo `2500 mA` por canal lógico no simulador, calculando ~`60 mA` por LED em branco máximo.

## 2. Protocolo Serial USB (`BRG3`, v3.0)
| Offset | Tamanho | Campo | Descrição |
|---|---|---|---|
| `0..3` | 4 B | Magic | `"BRG3"` |
| `4` | 1 B | `channel_id` | Canal (`0..3`) |
| `5` | 1 B | `led_count` | Quantidade de LEDs |
| `6..8` | 3 B | `R, G, B` | Cor já escalada pelo brilho |
| `9` | 1 B | `checksum` | `sum(bytes[0..8]) & 0xFF` |
