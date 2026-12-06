# Referências Visuais & Decisões — NEXUS Pixel Core Design System

## 1. Referências Estudadas
- **Softwares:** Aseprite, PixiEditor, Pixelorama (timelines com keyframes em losango, camadas coloridas, grids nítidos), SignalRGB / OpenRGB / Wootility (canvas espacial e separação entre prévia e hardware).
- **Jogos & HUDs:** Hyper Light Drifter, Katana ZERO, SANABI, Dead Cells, ANNO: Mutationem, DARKLIGHT: REQUIEM (grafite escuro, verde esmeralda `#00FF66`, contraste cirúrgico, cantos escalonados).
- **Design Systems & Fontes:** `pixel-art-ds` (stepped corners, shadows em níveis definidos), `Lospec`, `uilingo.dev/styles/pixel-art/`. Fontes pesquisadas: **Pixelify Sans**, **Silkscreen** e **VT323** (todas **SIL OFL 1.1**). Para máxima nitidez offline em escalas 100%–200% no Windows sem depender de fontes externas, combinamos títulos com estética pixel/monospace limpa (`Consolas` / `Cascadia Mono`) e sprites/ícones **pixel-perfect** via `QImage` + `Qt.TransformationMode.FastTransformation` (nearest-neighbor).

## 2. Comparação dos 3 Conceitos Visuais
1. **Dark Pixel Minimal:** Máxima legibilidade, ótimo para formulários técnicos, porém pouco expressivo para o setup.
2. **Cyberpunk Pixel HUD:** Alta personalidade sci-fi, porém risco de poluição visual se houver excesso de neon.
3. **Pixel Art Premium Isometric (Escolhido como principal):** Combina a clareza de painéis minimalistas escuros (`#080C0A` / `#121A16` / `#263D30`) com **Pixel Room isométrica**, sprites pixel art em camadas com iluminação dinâmica, dithering seletivo nos banners e cantos escalonados discretos.
