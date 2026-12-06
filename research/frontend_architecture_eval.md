# Avaliação de Arquitetura Frontend — NEXUS Studio 3.0

| Alternativa | Prós | Contras / Requisitos no Ambiente | Consumo Estimado | Decisão |
|---|---|---|---|---|
| **PySide6 + Widgets/QSS** (Atual) | Zero IPC extra; empacotamento único (`PyInstaller` ~50 MB); integração direta com `win_hid`, `OpenRGB`, `psutil`, `NVML`. | Ilustrações complexas exigem assets PNG/SVG/spritesheets externos (não QPainter puro). | ~70–110 MB RAM, <1% CPU em repouso. | **Mantido para entrega estável**, carregando assets reais de `assets/`. |
| **PySide6 + QML / Qt Quick** | Animações GPU fluidas, shaders GLSL para efeitos/dithering, separação declarativa. | Exige reescrever todas as telas atuais para QML. | ~85–130 MB RAM. | **Candidato ideal** para evolução incremental dentro do PySide6. |
| **Tauri + React/TypeScript** | UI web moderna (CSS pixel-perfect, Bento Grid, Tailwind), binário pequeno. | `cargo` (Rust) **não está instalado** neste PC; exigiria ponte WebSocket/JSON-RPC para o backend Python. | ~60–100 MB RAM (WebView2). | Viável após instalar Rust/Cargo. |
| **Electron + React/TypeScript** | Ecossistema web completo (`Node v24.21` instalado). | Alto consumo de RAM/disco (~150–250 MB+) e empacotamento pesado. | ~180–300 MB RAM. | **Descartado** por meta de leveza. |
| **Híbrido Web Local (FastAPI/WS + React)** | Preserva 100% do backend Python + UI web moderna no WebView2/navegador. | Exige servidor local + gerenciamento de janela WebView. | ~100–160 MB RAM. | Recomendado caso migre a UI para React/TS. |

## Carregamento de Assets Reais (`assets/`)
`ui/pixel_dashboard.py` verifica automaticamente `assets/hero_deus_das_historias.png`, `assets/pixel_room_base.png` e `assets/cat_mascot.png` para renderização direta com `QPixmap` (nearest-neighbor).
