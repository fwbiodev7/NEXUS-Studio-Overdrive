# Matriz Comparativa — ELG KAUS Wireless (`MouseHub.exe` vs NEXUS RGB 2.0)

| Funcionalidade Original | Local na UI Oficial | Evidência Técnica (`MouseHub.exe` / DB) | Protocolo (`MI_02&COL02`, `0xFF91`) | Estado no NEXUS 2.0 | Validação Física | Limitações Conhecidas |
|---|---|---|---|---|---|---|
| **Iluminação (Modos)** | Aba *Light* | `0x40F9F0`, `t_light_data`, `1033.lan` | `0C 21 0B 00 00 <modo>` (`0..6`) | **Implementado** | **Validado** (Modos `0, 1, 6` com ACK 33B) | `MouseHub.exe` não serializa RGB custom; apenas índice de modo. |
| **DPI (Estágios e Ativo)** | Aba *DPI* | `0x40F380`, `dpi_count`, `dpi_index`, `dpi_group0..6` | `0C 63 10 00 06 <idx> <dpi_le16[7]>` | **Implementado** | Pendente de teste físico | `dpi_group*_rgb` não é enviado no pacote `0x40F380`. |
| **Polling Rate** | Aba *DPI / Report Rate* | `0x40F710`, `report_rate` | `0C 61 0B 00 <rr> <rr> <rr> ...` | **Implementado** | Pendente de teste físico | Valores típicos `1=125Hz, 2=250Hz, 3=500Hz, 4=1000Hz`. |
| **Sensor (LOD, Ripple, Angle, Motion Sync, Glass, Esports)** | Aba *Config* | `0x40F710`, `sensor_flag`, `liftoff_height`, `e-sports_flag` | `0C 61 0B 00 ... <debounce> <sleep> <esports> 00 <lod> <scroll>` | **Implementado** | Pendente de teste físico | Bitmask exata de `sensor_flag` (`16` padrão) preservada. |
| **Mapeamento de Botões** | Aba *Buttons* | `0x40F220`, `0x413AF0`, `mouse-m3.xml` | `0C 08 14 00 <4B * 5 slots>` | **Implementado (UI + Codec)** | Pendente de teste físico | Bloqueio de segurança impede remover Botão Esquerdo sem substituto. |
| **Macros** | Aba *Macro* | `0x40EAC0`, `t_macro_data`, `t_macrorecord` | `0C 51 <len> <off_lo> <off_hi> <27B>` | **Implementado (Editor Local)** | Pendente de teste físico | Gravação apenas explícita na janela; sem hook global permanente. |
| **Energia / Sono** | Aba *Config* | `0x40F710`, `sleep_light` | Byte 10 de `0C 61 0B` | **Implementado** | Pendente de teste físico | Leitura de bateria sem percentual confirmado (reportado como `unknown`). |
