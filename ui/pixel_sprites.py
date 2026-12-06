"""Original multi-layer pixel-art hardware sprites, dithered banners, and black cat mascot."""
from typing import Dict, List, Optional
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPixmap

# Legend:
# '.' = transparent
# 'O' = outline (#080C0A)
# 'B' = body (#1D2722)
# 'S' = shadow (#111714)
# 'H' = highlight/metal (#394D42)
# 'L' = dynamic RGB lighting zone (replaced at runtime!)

_SPRITE_GRIDS: Dict[str, List[str]] = {
    "mouse": [
        "......OOOOOO......",
        "....OOBBBBBBBO....",
        "...OBBBHHLLBBBBO..",
        "..OBBHHHLLLLBBBBO.",
        "..OBBHHHLLLLBBBBO.",
        ".OBBBBBBBLLBBBBBB.",
        ".OBBBBBBBBBBBBBBB.",
        ".OLOOOOOOOOOOOOOLO",
        ".OLBBBBBBBBBBBBBLO",
        ".OBBBBBBBBBBBBBBB.",
        ".OBBBBBBLLBBBBBBB.",
        ".OBBBBBLLLLBBBBBB.",
        ".OBBBBBBBBBBBBBBB.",
        ".OLBBBBBBBBBBBBBLO",
        "..OLBBBBBBBBBBBLO.",
        "..OOLLBBBBBBLLOOO.",
        "....OOLLLLLLOO....",
        "......OOOOOO......",
    ],
    "ram": [
        "..OOOOOO..OOOOOO..",
        ".OLLLLLLO.OLLLLLLO",
        ".OLLLLLLO.OLLLLLLO",
        ".OBBBBBBO.OBBBBBBO",
        ".OBHBBHBO.OBHBBHBO",
        ".OBBBBBBO.OBBBBBBO",
        ".OBSHHBBO.OBSHHBBO",
        ".OBBBBBBO.OBBBBBBO",
        ".OBSHHBBO.OBSHHBBO",
        ".OBBBBBBO.OBBBBBBO",
        ".OSSSSSSO.OSSSSSSO",
        ".OSSSSSSO.OSSSSSSO",
        "..OHOHO....OHOHO..",
        "..OOOOO....OOOOO..",
    ],
    "motherboard": [
        ".OOOOOOOOOOOOOOOO.",
        ".OBBBBBBBBBBBBBBO.",
        ".OBHHBBBSSSSBBBBO.",
        ".OBHHBBBSHHSBBBBO.",
        ".OBBBBBBBBBBBBBBO.",
        ".OLBBBOOOOOOBBBBO.",
        ".OLBBBOSHHSOLLLBO.",
        ".OLBBBOSHHSOLLLBO.",
        ".OLBBBOOOOOOBBBBO.",
        ".OBBBBBBBBBBBBBBO.",
        ".OBHHHHBBBSHHHHBO.",
        ".OBBBBBBBBBBBBBBO.",
        ".OBSSSSBBBSHHHHBO.",
        ".OOOOOOOOOOOOOOOO.",
    ],
    "gpu": [
        ".................. ",
        ".OOOOOOOOOOOOOOOO.",
        ".OBLLLLLLBBBBBBBO.",
        ".OBBBBBBBBBBBBBBO.",
        ".OBOOBOOBOOBOOBBO.",
        ".OBOHBOOHBOOHBBBO.",
        ".OBOOBOOBOOBOOBBO.",
        ".OBBBBBBBBBBBBBBO.",
        ".OSSSSSSSSSSSSSSO.",
        "..OOOOOOOOOOOOOO..",
    ],
    "keyboard": [
        ".OOOOOOOOOOOOOOOO.",
        ".OBBBBBBBBBBBBBBO.",
        ".OBLLBLLBLLBLLBBO.",
        ".OBBBBBBBBBBBBBBO.",
        ".OBLLBLLBLLBLLBBO.",
        ".OBBBBBBBBBBBBBBO.",
        ".OBBBLLLLLLLLBBBO.",
        ".OSSSSSSSSSSSSSSO.",
        "..OOOOOOOOOOOOOO..",
    ],
    "cat_idle_0": [
        "..OO........OO....",
        ".OBBO......OBBO...",
        ".OBBBOOOOOOBBBO...",
        ".OBBBBBBBBBBBBO...",
        ".OBBBLBBBBBLBBO...",
        ".OBBBBBHHBBBBBO...",
        "..OBBBBBBBBBBO....",
        "...OOBBBBBBOO.....",
        "..OBBBBBBBBBBO....",
        "..OBBBBBBBBBBO..OO",
        "..OBBSSSSSSBBO.OBO",
        "..OBBSSSSSSBBOOBO.",
        "...OOBBOOOBBOOO...",
        "...OOBB...OOBBO...",
    ],
    "cat_idle_1": [
        "..OO........OO....",
        ".OBBO......OBBO...",
        ".OBBBOOOOOOBBBO...",
        ".OBBBBBBBBBBBBO...",
        ".OBBBBBBBBBBBBO...",
        ".OBBBBBHHBBBBBO...",
        "..OBBBBBBBBBBO....",
        "...OOBBBBBBOO.....",
        "..OBBBBBBBBBBO....",
        "..OBBBBBBBBBBO.OO.",
        "..OBBSSSSSSBBOOBO.",
        "..OBBSSSSSSBBOBO..",
        "...OOBBOOOBBOOO...",
        "...OOBB...OOBBO...",
    ],
}

_BASE_COLORS = {
    "O": QColor("#060908"),
    "B": QColor("#1A241F"),
    "S": QColor("#101613"),
    "H": QColor("#42594C"),
}


def render_pixel_sprite(kind: str, glow_hex: str, scale: int = 4) -> QPixmap:
    """Render a crisp nearest-neighbor pixel-art sprite with dynamic RGB zone color."""
    grid = _SPRITE_GRIDS.get(kind, _SPRITE_GRIDS["motherboard"])
    h = len(grid)
    w = max(len(r.strip()) for r in grid)
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    glow = QColor(glow_hex)

    for y, row in enumerate(grid):
        for x, ch in enumerate(row[:w]):
            if ch == "." or ch == " ":
                continue
            col = glow if ch == "L" else _BASE_COLORS.get(ch, QColor("#1A241F"))
            img.setPixelColor(x, y, col)

    pix = QPixmap.fromImage(img)
    return pix.scaled(w * scale, h * scale, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.FastTransformation)


def paint_dither_banner(p: QPainter, width: int, height: int, primary_hex: str, bg_hex: str = "#0B110E") -> None:
    """Paint selective 2x2 Bayer dithered pixel gradient band."""
    p.fillRect(0, 0, width, height, QColor(bg_hex))
    prim = QColor(primary_hex)
    step = 4
    bayer = ((0, 2), (3, 1))
    for x in range(0, width, step):
        ratio = max(0.0, min(1.0, (x / max(1, width)) * 1.15 - 0.15))
        for y in range(0, height, step):
            thresh = (bayer[(y // step) % 2][(x // step) % 2] + 0.5) / 4.0
            if ratio > thresh:
                c = QColor(prim)
                c.setAlpha(int(40 + ratio * 110))
                p.fillRect(x, y, step, step, c)
