# NEXUS STUDIO 4.0 — PROJECT OVERDRIVE

> **Your hardware. Your rules.**  
> Central universal de gerenciamento de hardware, iluminação RGB/ARGB e periféricos para Windows, com identidade visual **Pixel Core** (16-bit Cyberpunk Dark-Emerald).

[![Download Windows x64](https://img.shields.io/badge/DOWNLOAD-NEXUS_STUDIO_4.0_OVERDRIVE_(Win64)-00FF66?style=for-the-badge&logo=windows&logoColor=050807)](https://github.com/fwbiodev7/NEXUS-Studio-Overdrive/releases/latest/download/NEXUS-STUDIO-4.0-OVERDRIVE-v4.0-win64.zip)
[![Release](https://img.shields.io/github/v/release/fwbiodev7/NEXUS-Studio-Overdrive?style=for-the-badge&color=1e3328)](https://github.com/fwbiodev7/NEXUS-Studio-Overdrive/releases/latest)

---

## Destaques da Arquitetura

- **Frontend Híbrido (React + TypeScript + Vite) em `QWebEngineView`:** Interface responsiva servida localmente sobre `127.0.0.1` pela API Python (`app/api_server.py`), com carregamento rápido e ~310 MB de consumo total de memória.
- **Pixel Room 2.0 Interativo:** Cenário em pixel art 16-bit com **máscaras individuais de iluminação** sobre os componentes (Monitor, Teclado, Mouse, Headset e Gabinete PC), sincronizadas em tempo real com a cor/efeito selecionado e hotspots clicáveis.
- **NEXUS Worlds (6 Coleções / 37 Mundos):** *DARKLIGHT*, *Cyberpunk*, *Cósmica*, *Natural*, *Minimalista* e *Retro Pixel*, cada um com banner cinematográfico exclusivo e ambientação dinâmica.
- **Biblioteca Procedural (62 Efeitos):** Miniaturas em pixel art e motor de renderização determinístico.
- **Controlador Nativo ELG KAUS Wireless (MGKS):** Engenharia reversa validada via HID (`MI_02&COL02`, `UsagePage 0xFF91`, 33 bytes), suportando modos nativos `0..6` e 7 estágios de DPI (`0C 63 10`).
- **NEXUS Sync 4.0:** Políticas independentes por dispositivo (`sync_full`, `native_equivalent`, `keep_current`, `exclude`, `turn_off`) sem interromper o restante do setup.
- **NEXUS Bridge (Simulador ESP32 5V ARGB):** Protocolo `BRG3` v3.0 com trava elétrica contra comandos `12V_RGB` em headers `5V_ARGB` e proteção de corrente (`2500 mA` por canal).
- **Telemetria Real:** Monitoramento de CPU, RAM (`psutil`) e GPU NVIDIA (`nvidia-ml-py` / NVML).

---

## Segurança & Proteção Local

- **Blindagem contra CSRF e DNS Rebinding:** O servidor HTTP local (`127.0.0.1`) valida estritamente `Host`, `Origin` e `Sec-Fetch-Site`, rejeitando requisições externas com `403 Forbidden` (sem `Access-Control-Allow-Origin: *`).
- **Confinamento de Arquivos Estáticos:** Resolução de caminho com `Path.is_relative_to()` contra path traversal e limite de payload JSON (`64 KB`).
- **Headers de Segurança:** `Content-Security-Policy` restritiva (`default-src 'self'`), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` e `Referrer-Policy: no-referrer`.
- **Segurança de Hardware:** Classificação honesta de dispositivos incompatíveis ou de alto risco (ex.: barramento I2C de GPU e teclado sem documentação permanecem em modo **Somente leitura**).

---

## Galeria do Design

### Command Center (1920x1080)
![Command Center](docs/screenshots_v4/08_command_center_1920x1080.png)

### Pixel Room 2.0 Interativo
![Pixel Room](docs/screenshots_v4/02_pixel_room_1366x768.png)

### NEXUS Worlds
![NEXUS Worlds](docs/screenshots_v4/04_nexus_worlds_1366x768.png)

---

## Como Executar em Desenvolvimento

```bash
# 1. Instalar dependências Python
pip install -r requirements.txt

# 2. Build do frontend React
cd frontend
npm install
npm run build
cd ..

# 3. Rodar suíte de testes (24 testes)
python -m pytest tests/ -v

# 4. Iniciar o NEXUS Studio 4.0
python app/overdrive_app.py
```
