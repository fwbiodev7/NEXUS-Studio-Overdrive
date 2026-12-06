"""Generate pixel-art assets for NEXUS Studio 4.0 Overdrive (Artistic Polish).

Combines the 6 master `image-generator` 16-bit illustrations with deterministic
Pillow pixel-art compositing, Bayer dithering, palette grading, and crisp
hardware sprite rendering to produce:
- frontend/public/assets/pixel-room.webp
- frontend/public/assets/nyx-mascot.png (transparent background)
- frontend/public/assets/worlds/<world_id>.webp (37 exclusive world banners)
- frontend/public/assets/effects/<effect_id>.webp (62 effect thumbnails)
- frontend/public/assets/hardware/*.png (6 detailed pixel-art hardware sprites)
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.effects.library import EFFECT_LIBRARY
from core.worlds.themes import NEXUS_WORLDS

BRAIN_DIR = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\77306c00-1417-41b0-a4f3-2fc0d071c8de")
OUT_DIR = ROOT / "frontend" / "public" / "assets"

MASTER_FILES = {
    "room": BRAIN_DIR / "pixel_room_cyberpunk_setup_1796566934050.jpg",
    "nyx": BRAIN_DIR / "nyx_pixel_mascot_1796566976165.jpg",
    "deus": BRAIN_DIR / "deus_das_historias_banner_clean_1796567004387.jpg",
    "gothic": BRAIN_DIR / "gothic_eclipse_banner_1796566976058.jpg",
    "forest": BRAIN_DIR / "natural_enchanted_forest_banner_1796567023916.jpg",
    "retro": BRAIN_DIR / "retro_pixel_arcade_banner_1796567025051.jpg",
}


def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    s = h.strip().lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def lerp_rgb(a: Tuple[int, int, int], b: Tuple[int, int, int], t: float) -> Tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
    )


def prepare_room_and_mascot() -> None:
    room = Image.open(MASTER_FILES["room"]).convert("RGB")
    room = room.resize((1280, 720), Image.Resampling.LANCZOS)
    room.save(OUT_DIR / "pixel-room.webp", "WEBP", quality=88, method=4)

    nyx = Image.open(MASTER_FILES["nyx"]).convert("RGBA")
    nyx = nyx.resize((256, 256), Image.Resampling.NEAREST)
    px = nyx.load()
    w, h = nyx.size
    # Flood-fill outer dark background to transparent while preserving dark cat fur inside
    visited = set()
    stack = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
    while stack:
        x, y = stack.pop()
        if (x, y) in visited or not (0 <= x < w and 0 <= y < h):
            continue
        visited.add((x, y))
        r, g, b, _ = px[x, y]
        if r < 24 and g < 28 and b < 24:
            px[x, y] = (0, 0, 0, 0)
            stack.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    nyx.save(OUT_DIR / "nyx-mascot.png", "PNG", optimize=True)


def tint_plate(img: Image.Image, palette: List[str], accent: str, seed: int) -> Image.Image:
    """Grade a master pixel-art plate into a target palette while keeping crisp detail."""
    c_dark = (6, 10, 8)
    c_mid = hex_to_rgb(palette[0]) if palette else (0, 43, 24)
    c_hi = hex_to_rgb(palette[-1]) if len(palette) > 1 else hex_to_rgb(accent)
    c_acc = hex_to_rgb(accent)

    small = img.resize((320, 110), Image.Resampling.BILINEAR).convert("RGB")
    sp = small.load()
    for y in range(110):
        for x in range(320):
            r, g, b = sp[x, y]
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            if lum < 0.35:
                t = lum / 0.35
                nc = lerp_rgb(c_dark, c_mid, t)
            elif lum < 0.72:
                t = (lum - 0.35) / 0.37
                nc = lerp_rgb(c_mid, c_acc, t)
            else:
                t = (lum - 0.72) / 0.28
                nc = lerp_rgb(c_acc, c_hi, t)
            # Subtle 2x2 Bayer pixel-art shimmer
            bayer = ((x & 1) * 2 + (y & 1)) * 3 - 4
            sp[x, y] = (
                max(0, min(255, nc[0] + bayer)),
                max(0, min(255, nc[1] + bayer)),
                max(0, min(255, nc[2] + bayer)),
            )

    rng = random.Random(seed)
    draw = ImageDraw.Draw(small)
    # Atmospheric pixel particles & energy wisps
    for _ in range(38):
        px = rng.randint(8, 312)
        py = rng.randint(6, 98)
        col = c_acc if rng.random() > 0.35 else c_hi
        draw.point((px, py), fill=col)
        if rng.random() > 0.7:
            draw.point((px + 1, py), fill=col)

    return small.resize((640, 220), Image.Resampling.NEAREST)


def draw_procedural_world(world_id: str, collection: str, palette: List[str], accent: str) -> Image.Image:
    """Create bespoke 320x110 pixel-art scenes for worlds without a direct master plate."""
    rng = random.Random(world_id)
    w, h = 320, 110
    img = Image.new("RGB", (w, h), (6, 10, 8))
    draw = ImageDraw.Draw(img)
    c_acc = hex_to_rgb(accent)
    c0 = hex_to_rgb(palette[0]) if palette else (10, 16, 24)
    c1 = hex_to_rgb(palette[1]) if len(palette) > 1 else c_acc
    c2 = hex_to_rgb(palette[-1]) if len(palette) > 2 else (230, 255, 240)

    # Sky gradient with pixel banding
    for y in range(h):
        band = (y // 3) * 3 / h
        col = lerp_rgb((5, 8, 10), c0, band * 0.85)
        draw.line([(0, y), (w, y)], fill=col)

    if collection == "Cyberpunk":
        # Wet neon city skyline + rain + reflections
        for i in range(28):
            bx = i * 12 + rng.randint(-2, 2)
            bw = rng.randint(9, 15)
            bh = rng.randint(25, 76)
            by = 80 - bh
            bcol = lerp_rgb((8, 12, 16), c0, 0.45)
            draw.rectangle([bx, by, bx + bw, 80], fill=bcol)
            # Neon roof trim & windows
            if rng.random() > 0.3:
                draw.line([(bx, by), (bx + bw, by)], fill=c1 if i % 2 == 0 else c_acc)
            for wy in range(by + 4, 76, 5):
                for wx in range(bx + 2, bx + bw - 2, 4):
                    if rng.random() > 0.55:
                        draw.point((wx, wy), fill=c_acc if rng.random() > 0.4 else c2)
        # Wet street reflection
        for y in range(81, h):
            for x in range(0, w, 2):
                if rng.random() > 0.65:
                    draw.line([(x, y), (x + rng.randint(2, 8), y)], fill=lerp_rgb((6, 10, 8), c_acc, 0.35))
        # Rain streaks
        for _ in range(70):
            rx = rng.randint(0, w - 1)
            ry = rng.randint(0, h - 8)
            draw.line([(rx, ry), (rx - 2, ry + 5)], fill=lerp_rgb(c1, c2, 0.5))

    elif collection == "Cósmica":
        # Stars + nebula clouds + planet/black hole/aurora
        for _ in range(110):
            sx, sy = rng.randint(0, w - 1), rng.randint(0, h - 1)
            draw.point((sx, sy), fill=c2 if rng.random() > 0.7 else lerp_rgb(c0, c2, 0.5))
        cx, cy = rng.randint(170, 250), rng.randint(36, 62)
        if "black_hole" in world_id:
            for r in range(32, 14, -1):
                col = lerp_rgb(c1, c_acc, (32 - r) / 18.0)
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col)
            draw.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(4, 4, 6), outline=c_acc)
            draw.line([(cx - 46, cy), (cx + 46, cy)], fill=c2)
        elif "aurora" in world_id:
            for x in range(w):
                ay = int(38 + math.sin(x * 0.035) * 14 + math.cos(x * 0.08) * 6)
                for dy in range(0, 24, 2):
                    col = lerp_rgb(c_acc, c1, dy / 24.0)
                    draw.point((x, ay + dy), fill=col)
        else:
            for r in range(26, 0, -1):
                col = lerp_rgb(c0, c_acc, (26 - r) / 26.0)
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
            draw.arc([cx - 42, cy - 9, cx + 42, cy + 9], 10, 170, fill=c2)

    elif collection == "Minimalista":
        # Clean architectural horizon + subtle pulse bar
        for y in range(74, h):
            draw.line([(0, y), (w, y)], fill=(8, 12, 10))
        draw.line([(0, 74), (w, 74)], fill=c_acc)
        for x in range(20, w - 20, 16):
            draw.line([(x, 74), (x - 24, h)], fill=lerp_rgb((8, 12, 10), c_acc, 0.35))
        # Subtle geometric monolith
        draw.rectangle([215, 22, 238, 74], fill=(12, 18, 15), outline=c_acc)

    elif collection == "Retro Pixel":
        # Perspective grid + pixel sun + scanlines
        cx, cy = 220, 56
        for r in range(24, 0, -1):
            if r % 4 != 0:
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=lerp_rgb(c0, c_acc, (24 - r) / 24.0))
        draw.rectangle([0, 68, w, h], fill=(8, 6, 16))
        for y in range(68, h, 5):
            draw.line([(0, y), (w, y)], fill=c1)
        for dx in range(-160, 180, 24):
            draw.line([(w // 2 + dx // 4, 68), (w // 2 + dx * 2, h)], fill=c_acc)
    else:
        # Natural fallback (ocean / thunderstorm / wildfire / frozen lake)
        for x in range(w):
            wy = int(68 + math.sin(x * 0.05) * 4)
            draw.line([(x, wy), (x, h)], fill=lerp_rgb(c0, c_acc, 0.45))
        if "thunder" in world_id:
            bx = 220
            pts = [(bx, 4), (bx - 10, 28), (bx + 4, 30), (bx - 8, 66)]
            draw.line(pts, fill=c2, width=2)
        for _ in range(45):
            draw.point((rng.randint(0, w - 1), rng.randint(10, 65)), fill=c_acc)

    return img.resize((640, 220), Image.Resampling.NEAREST)


def generate_worlds() -> None:
    worlds_dir = OUT_DIR / "worlds"
    worlds_dir.mkdir(parents=True, exist_ok=True)

    deus = Image.open(MASTER_FILES["deus"]).convert("RGB")
    gothic = Image.open(MASTER_FILES["gothic"]).convert("RGB")
    forest = Image.open(MASTER_FILES["forest"]).convert("RGB")
    retro = Image.open(MASTER_FILES["retro"]).convert("RGB")
    room = Image.open(MASTER_FILES["room"]).convert("RGB")

    for idx, world in enumerate(NEXUS_WORLDS):
        dest = worlds_dir / f"{world.world_id}.webp"
        if world.world_id == "dl_deus_das_historias":
            out = deus.resize((640, 220), Image.Resampling.LANCZOS)
        elif world.world_id == "dl_gothic_eclipse":
            out = gothic.resize((640, 220), Image.Resampling.LANCZOS)
        elif world.world_id == "nat_enchanted_forest":
            out = forest.resize((640, 220), Image.Resampling.LANCZOS)
        elif world.world_id == "ret_synthwave":
            out = retro.resize((640, 220), Image.Resampling.LANCZOS)
        elif world.collection == "DARKLIGHT":
            base = gothic if "eclipse" in world.world_id or "carmesim" in world.world_id else deus
            out = tint_plate(base, world.palette, world.accent_hex, idx + 100)
        elif world.world_id == "cp_night_city":
            crop = room.crop((240, 90, 1040, 365))
            out = tint_plate(crop, world.palette, world.accent_hex, idx + 200)
        elif world.world_id == "ret_arcade_night":
            out = tint_plate(retro, world.palette, world.accent_hex, idx + 300)
        else:
            out = draw_procedural_world(world.world_id, world.collection, world.palette, world.accent_hex)
        out.save(dest, "WEBP", quality=86, method=4)


def generate_effects() -> None:
    eff_dir = OUT_DIR / "effects"
    eff_dir.mkdir(parents=True, exist_ok=True)

    world_map = {w.world_id: OUT_DIR / "worlds" / f"{w.world_id}.webp" for w in NEXUS_WORLDS}

    for idx, eff in enumerate(EFFECT_LIBRARY):
        dest = eff_dir / f"{eff.effect_id}.webp"
        if eff.effect_id in world_map and world_map[eff.effect_id].exists():
            src = Image.open(world_map[eff.effect_id]).convert("RGB")
            src.resize((200, 108), Image.Resampling.LANCZOS).save(dest, "WEBP", quality=84)
            continue

        # Render crisp 100x54 pixel-art algorithmic preview scaled 2x NEAREST -> 200x108
        w, h = 100, 54
        img = Image.new("RGB", (w, h), (6, 10, 8))
        px = img.load()
        pal = [hex_to_rgb(c) for c in (eff.palette or ["#00FF66", "#002B18"])]
        if len(pal) == 1:
            pal.append((6, 10, 8))
        rng = random.Random(eff.effect_id)
        phase = (idx * 0.7) % 6.28

        for y in range(h):
            for x in range(w):
                nx = x / w
                ny = y / h
                if "eclipse" in eff.effect_id or "solar" in eff.effect_id or "black_hole" in eff.effect_id:
                    d = math.hypot(nx - 0.5, (ny - 0.5) * 0.6)
                    v = max(0.0, 1.0 - abs(d - 0.22) * 5.0)
                elif "rain" in eff.effect_id or "matrix" in eff.effect_id or "cascade" in eff.effect_id:
                    v = ((x * 7 + y * 2) % 19) / 19.0
                    v = v ** 2 if (x % 3 == 0) else v * 0.25
                elif "fire" in eff.effect_id or "ember" in eff.effect_id or "lava" in eff.effect_id:
                    v = max(0.0, (1.0 - ny) * 0.8 + math.sin(nx * 14 + ny * 8 + phase) * 0.2)
                else:
                    v = 0.5 + 0.5 * math.sin(nx * 9.0 + math.cos(ny * 6.0 + phase) + phase)

                v = max(0.0, min(0.999, v))
                seg = v * (len(pal) - 1)
                i0 = int(seg)
                i1 = min(len(pal) - 1, i0 + 1)
                col = lerp_rgb(pal[i0], pal[i1], seg - i0)
                if y % 2 == 1:
                    col = (int(col[0] * 0.86), int(col[1] * 0.86), int(col[2] * 0.86))
                px[x, y] = col

        draw = ImageDraw.Draw(img)
        for _ in range(14):
            draw.point((rng.randint(4, w - 5), rng.randint(4, h - 5)), fill=pal[-1])
        img.resize((200, 108), Image.Resampling.NEAREST).save(dest, "WEBP", quality=84)


def generate_hardware_sprites() -> None:
    hw_dir = OUT_DIR / "hardware"
    hw_dir.mkdir(parents=True, exist_ok=True)
    bg = (0, 0, 0, 0)
    dark = (14, 22, 18, 255)
    body = (24, 36, 30, 255)
    edge = (54, 82, 66, 255)
    neon = (0, 255, 102, 255)
    amber = (245, 158, 11, 255)

    def save_sprite(name: str, painter) -> None:
        im = Image.new("RGBA", (32, 24), bg)
        painter(ImageDraw.Draw(im))
        im.resize((96, 72), Image.Resampling.NEAREST).save(hw_dir / f"{name}.png", "PNG")

    def p_mouse(d: ImageDraw.ImageDraw) -> None:
        d.rounded_rectangle([9, 3, 22, 20], radius=5, fill=body, outline=edge)
        d.line([(15, 4), (15, 11)], fill=dark)
        d.rectangle([14, 6, 16, 9], fill=neon)
        d.arc([10, 13, 21, 19], 10, 170, fill=neon)

    def p_keyboard(d: ImageDraw.ImageDraw) -> None:
        d.rectangle([2, 6, 29, 18], fill=body, outline=edge)
        for x in range(4, 28, 3):
            for y in range(8, 16, 3):
                d.rectangle([x, y, x + 1, y + 1], fill=neon if (x + y) % 2 == 0 else amber)

    def p_mobo(d: ImageDraw.ImageDraw) -> None:
        d.rectangle([5, 2, 26, 21], fill=dark, outline=edge)
        d.rectangle([11, 6, 18, 13], fill=body, outline=neon)
        d.rectangle([21, 5, 22, 14], fill=neon)
        d.rectangle([23, 5, 24, 14], fill=neon)
        d.rectangle([8, 16, 22, 18], fill=edge)

    def p_ram(d: ImageDraw.ImageDraw) -> None:
        for bx in (9, 17):
            d.rectangle([bx, 3, bx + 5, 20], fill=body, outline=edge)
            d.rectangle([bx + 1, 4, bx + 4, 6], fill=neon)
            d.line([(bx + 1, 20), (bx + 4, 20)], fill=amber)

    def p_gpu(d: ImageDraw.ImageDraw) -> None:
        d.rectangle([2, 6, 29, 17], fill=body, outline=edge)
        for cx in (9, 16, 23):
            d.ellipse([cx - 3, 8, cx + 3, 14], fill=dark, outline=amber)
        d.line([(4, 6), (27, 6)], fill=amber)

    def p_esp32(d: ImageDraw.ImageDraw) -> None:
        d.rectangle([6, 4, 25, 19], fill=dark, outline=neon)
        d.rectangle([10, 7, 17, 15], fill=body, outline=edge)
        d.rectangle([20, 8, 23, 14], fill=neon)

    for name, fn in [
        ("mouse", p_mouse),
        ("keyboard", p_keyboard),
        ("mobo", p_mobo),
        ("ram", p_ram),
        ("gpu", p_gpu),
        ("esp32", p_esp32),
    ]:
        save_sprite(name, fn)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prepare_room_and_mascot()
    generate_worlds()
    generate_effects()
    generate_hardware_sprites()
    print(f"Generated assets in {OUT_DIR}:")
    print(f"  worlds: {len(list((OUT_DIR / 'worlds').glob('*.webp')))}")
    print(f"  effects: {len(list((OUT_DIR / 'effects').glob('*.webp')))}")
    print(f"  hardware: {len(list((OUT_DIR / 'hardware').glob('*.png')))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
