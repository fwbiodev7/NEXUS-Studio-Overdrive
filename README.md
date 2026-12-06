# NEXUS RGB 2.0 — Universal Control Hub

Central desktop modular em Python + PySide6 para gerenciamento unificado de iluminação RGB e periféricos no Windows, com suporte nativo ao **ELG KAUS Wireless (MGKS)** e integração automatizada com **OpenRGB SDK**.

> **Aviso:** Projeto independente, sem afiliação oficial com ELG, ASUS, Kingston, Gigabyte, Semico ou Telink.

## Executáveis Portáteis (Windows x64)
- **v2.0 (Atual):** `builds\NEXUS-RGB-2.0.exe`
- **v1.0 (Preservada):** `builds\NEXUS-RGB.exe`

## Funcionalidades Principais (v2.0)
- **Identidade Visual NEXUS 2.0:** Dark mode (`#080B0A` / `#101512` / `#00E878`), logotipo vetorial original, barra lateral recolhível 100% em PT-BR e notificações em toast.
- **Visualização Interativa & Layout Espacial:** Representações vetoriais dinâmicas para Placa-mãe, Memórias RAM, GPU, Mouse e Teclado com modo *Organizar Setup* arrastável salvo localmente.
- **Editor Profissional de Iluminação:** Roda de tonalidade + quadrado SV customizados (`QPainter`), HEX/RGB, brilho, velocidade, favoritas e controle por zonas (`Aura Mainboard`, `ARGB Header 1/2`, `Fury Slot 1/2`).
- **Motor de Efeitos & Presets:** 11 efeitos em tempo real (~20 FPS assíncrono em dispositivos Direct Mode) e 8 presets cinematográficos (*Deus das Histórias*, *Gothic Eclipse*, *Cyberpunk*, *Arcane*, *Stealth*, *Pure White*, *Frost*, *Inferno*) + perfis customizados.
- **Módulo ELG KAUS:** Modos oficiais (`0C 21 0B 00 00 <modo>`), DPI (`0C 63 10 ...`) e sistema/LOD (`0C 61 0B ...`), mantendo transparência sobre a ausência de RGB customizado no firmware/software oficial.
- **Integrações & Concorrência:** Gerenciamento do servidor OpenRGB SDK (`127.0.0.1:6742`) e detecção/pausa temporária do `SignalRgb.Service` com restauração.

## Execução e Testes
```powershell
python app\main.py
python -m pytest tests\ -v
```
