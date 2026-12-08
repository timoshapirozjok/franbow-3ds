#!/usr/bin/env python3
"""Generate the Fran Bow themed lower-screen artwork for the 3DS app.

The 3DS lower screen is 320x240.  The top 320x192 is the touch pad (the same
5:3 aspect ratio as the upper 400x240 screen); the bottom 48 px strip carries
the A/B button legend and the game wordmark.

Everything here is original artwork: aged paper/wood, tarnished brass, deep
wine-red accents and a small black-cat silhouette.  No game textures are used.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "cinnamon-runner"
ROMFS = RUNNER / "resources" / "3ds" / "romfs" / "franbow"
META = RUNNER / "resources" / "3ds" / "franbow" / "meta"

W, H = 320, 240
PAD_H = 192
STRIP_H = H - PAD_H

BG = (18, 15, 13)
BG_TOP = (28, 23, 19)
BG_BOTTOM = (9, 8, 8)
PANEL = (25, 20, 16)
STRIP = (20, 16, 13)
BRASS = (154, 121, 72)
BRASS_DARK = (86, 63, 35)
BRASS_LIGHT = (196, 163, 104)
WINE = (92, 24, 28)
WINE_LIGHT = (142, 38, 42)
IVORY = (219, 204, 172)
IVORY_DIM = (151, 134, 105)

FONT_SERIF = "/usr/share/fonts/TTF/C059-Bold.ttf"
FONT_SERIF_ITALIC = "/usr/share/fonts/TTF/C059-BdIta.ttf"
FONT_SMALL = "/usr/share/fonts/TTF/DejaVuSerifCondensed.ttf"

# The C059 fonts are not installed everywhere.  Fall back to DejaVu (present on
# most Linux distributions) and finally to Pillow's built-in font.
FONT_FALLBACKS = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
    "/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSerif.ttf",
    "/usr/share/fonts/dejavu/DejaVuSerif.ttf",
)


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    for candidate in (path, *FONT_FALLBACKS):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


def lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size: tuple[int, int], top: tuple[int, int, int],
                      bottom: tuple[int, int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = lerp(top, bottom, t)
    return img.resize((w, h), Image.Resampling.BILINEAR)


def add_grain(img: Image.Image, rng: random.Random, amount: int = 9) -> None:
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            n = rng.randint(-amount, amount)
            r, g, b, a = px[x, y]
            px[x, y] = (
                max(0, min(255, r + n)),
                max(0, min(255, g + n)),
                max(0, min(255, b + n)),
                a,
            )


def add_scratches(img: Image.Image, rng: random.Random, count: int = 90) -> None:
    draw = ImageDraw.Draw(img, "RGBA")
    w, h = img.size
    for _ in range(count):
        x = rng.randrange(w)
        y = rng.randrange(h)
        length = rng.randint(4, 40)
        angle = rng.uniform(-0.65, 0.65)
        dx = math.cos(angle) * length
        dy = math.sin(angle) * length
        light = rng.random() < 0.3
        color = (190, 170, 138, rng.randint(2, 5)) if light else (0, 0, 0, rng.randint(7, 18))
        draw.line([(x, y), (x + dx, y + dy)], fill=color, width=1)


def add_vignette(img: Image.Image, strength: int = 120) -> None:
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    cx, cy = w / 2, h / 2
    maxd = math.hypot(cx, cy)
    # Coarse but smooth radial falloff.
    step = 4
    for y in range(0, h, step):
        for x in range(0, w, step):
            dist = math.hypot(x - cx, y - cy) / maxd
            val = int(max(0.0, dist - 0.38) ** 1.7 * strength)
            d.rectangle([x, y, x + step - 1, y + step - 1], fill=min(255, val))
    mask = mask.filter(ImageFilter.GaussianBlur(8))
    shadow = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    img.paste(shadow, (0, 0), mask)


def draw_corner(draw: ImageDraw.ImageDraw, x: int, y: int, sx: int, sy: int) -> None:
    """Draw one gothic corner ornament. (sx, sy) are +1/-1 direction signs."""
    def p(px: float, py: float) -> tuple[float, float]:
        return x + sx * px, y + sy * py

    # Outer bracket.
    draw.line([p(2, 26), p(2, 8), p(8, 2), p(26, 2)], fill=BRASS + (210,), width=2)
    draw.line([p(7, 30), p(7, 12), p(12, 7), p(30, 7)], fill=BRASS_DARK + (190,), width=1)
    # Leaf/scroll curls.
    for radius, box in ((14, (0, 0, 28, 28)), (8, (4, 4, 22, 22))):
        cx, cy = p(15, 15)
        bbox = [cx - radius, cy - radius, cx + radius, cy + radius]
        start = 180 if sx * sy > 0 else 180
        draw.arc(bbox, start=start, end=start + 92, fill=BRASS + (170,), width=2)
    # Wine-red inlay.
    draw.line([p(20, 4), p(26, 4)], fill=WINE_LIGHT + (150,), width=2)
    draw.line([p(4, 20), p(4, 26)], fill=WINE_LIGHT + (150,), width=2)
    draw.ellipse([p(9, 9)[0] - 2, p(9, 9)[1] - 2, p(9, 9)[0] + 2, p(9, 9)[1] + 2],
                 fill=BRASS_LIGHT + (190,))


def draw_divider(draw: ImageDraw.ImageDraw, y: int, y2: int) -> None:
    cx = W // 2
    # A keyhole motif flanked by thin rules.
    draw.line([(38, y), (cx - 22, y)], fill=BRASS_DARK + (150,), width=1)
    draw.line([(cx + 22, y), (W - 38, y)], fill=BRASS_DARK + (150,), width=1)
    draw.line([(38, y2), (cx - 30, y2)], fill=WINE + (110,), width=1)
    draw.line([(cx + 30, y2), (W - 38, y2)], fill=WINE + (110,), width=1)
    draw.ellipse([cx - 7, y - 7, cx + 7, y + 7], outline=BRASS + (190,), width=1)
    draw.ellipse([cx - 3, y - 3, cx + 3, y + 3], fill=BRASS_LIGHT + (170,))
    draw.polygon([(cx - 2, y + 3), (cx + 2, y + 3), (cx + 1, y + 10), (cx - 1, y + 10)],
                 fill=BRASS_LIGHT + (150,))


def draw_cat(draw: ImageDraw.ImageDraw, x: int, y: int, scale: float = 1.0) -> None:
    """Tiny black-cat silhouette with two candle-yellow eyes."""
    def s(v: float) -> float:
        return v * scale

    # Body
    draw.ellipse([x - s(9), y - s(7), x + s(9), y + s(12)], fill=(9, 8, 8, 255))
    # Head
    draw.ellipse([x - s(8), y - s(16), x + s(8), y - s(1)], fill=(9, 8, 8, 255))
    # Ears
    draw.polygon([(x - s(7), y - s(13)), (x - s(9), y - s(22)), (x - s(2), y - s(16))],
                 fill=(9, 8, 8, 255))
    draw.polygon([(x + s(7), y - s(13)), (x + s(9), y - s(22)), (x + s(2), y - s(16))],
                 fill=(9, 8, 8, 255))
    # Tail
    draw.arc([x + s(5), y - s(2), x + s(19), y + s(12)], start=250, end=80,
             fill=(9, 8, 8, 255), width=max(2, int(s(3))))
    # Eyes
    eye = (214, 176, 92, 255)
    draw.ellipse([x - s(5), y - s(10), x - s(2), y - s(7)], fill=eye)
    draw.ellipse([x + s(2), y - s(10), x + s(5), y - s(7)], fill=eye)
    # Highlight
    draw.point((x - s(4), y - s(9)), fill=(255, 244, 200, 255))
    draw.point((x + s(3), y - s(9)), fill=(255, 244, 200, 255))


def draw_button_badge(draw: ImageDraw.ImageDraw, cx: int, cy: int, letter: str) -> None:
    r = 12
    draw.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=(0, 0, 0, 120))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(35, 15, 16, 255),
                 outline=BRASS_DARK + (255,), width=2)
    draw.ellipse([cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3],
                 outline=WINE_LIGHT + (190,), width=1)
    f = font(FONT_SERIF, 15)
    box = draw.textbbox((0, 0), letter, font=f)
    draw.text((cx - (box[2] - box[0]) / 2, cy - (box[3] - box[1]) / 2 - box[1]),
              letter, font=f, fill=IVORY + (255,))


def main() -> None:
    rng = random.Random(0xF4A2B0)
    ROMFS.mkdir(parents=True, exist_ok=True)
    META.mkdir(parents=True, exist_ok=True)

    img = vertical_gradient((W, PAD_H), BG_TOP, BG_BOTTOM).convert("RGBA")
    # Distant wood/paper bands.
    overlay = Image.new("RGBA", (W, PAD_H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for i in range(26):
        y = rng.randrange(PAD_H)
        amp = rng.uniform(1.0, 4.0)
        color = (70, 54, 36, rng.randint(8, 22))
        points = [(x, y + math.sin(x / rng.uniform(18, 42) + i) * amp) for x in range(0, W + 1, 4)]
        od.line(points, fill=color, width=1)
    img = Image.alpha_composite(img, overlay)

    draw = ImageDraw.Draw(img, "RGBA")
    # Frame.
    draw.rectangle([0, 0, W - 1, PAD_H - 1], outline=(5, 4, 4, 255), width=3)
    draw.rectangle([5, 5, W - 6, PAD_H - 6], outline=BRASS_DARK + (220,), width=2)
    draw.rectangle([9, 9, W - 10, PAD_H - 10], outline=(52, 34, 22, 190), width=1)
    for cx, cy, sx, sy in ((6, 6, 1, 1), (W - 7, 6, -1, 1), (6, PAD_H - 7, 1, -1),
                           (W - 7, PAD_H - 7, -1, -1)):
        draw_corner(draw, cx, cy, sx, sy)

    draw_divider(draw, 22, 30)

    # Very faint central keyhole watermark; the cursor is drawn on top by citro2d.
    wm = Image.new("RGBA", (W, PAD_H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wm)
    cx, cy = W // 2, 92
    wd.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], outline=(196, 163, 104, 20), width=2)
    wd.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(196, 163, 104, 16))
    wd.polygon([(cx - 4, cy + 4), (cx + 4, cy + 4), (cx + 7, cy + 34), (cx - 7, cy + 34)],
               fill=(196, 163, 104, 14))
    wm = wm.filter(ImageFilter.GaussianBlur(0.7))
    img = Image.alpha_composite(img, wm)

    # Hint along the bottom edge of the touch area.
    f_hint = font(FONT_SMALL, 9)
    hint = "S T I C K   /   S T Y L U S   T O   A I M"
    box = draw.textbbox((0, 0), hint, font=f_hint)
    draw.text(((W - (box[2] - box[0])) / 2, PAD_H - 22), hint, font=f_hint,
              fill=(196, 163, 104, 62))

    add_scratches(img, rng, 42)
    add_vignette(img, 118)
    add_grain(img, rng, 7)

    # Status strip.  Expand the touch-pad artwork to the full 320x240 screen.
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    canvas.paste(img, (0, 0))
    strip = vertical_gradient((W, STRIP_H), (28, 22, 17), STRIP).convert("RGBA")
    canvas.paste(strip, (0, PAD_H))
    img = canvas
    draw = ImageDraw.Draw(img, "RGBA")
    draw.line([(0, PAD_H), (W, PAD_H)], fill=BRASS_DARK + (255,), width=1)
    draw.line([(0, PAD_H + 2), (W, PAD_H + 2)], fill=WINE + (190,), width=1)
    draw.line([(0, H - 2), (W, H - 2)], fill=(0, 0, 0, 220), width=2)

    # Button legend.  Keep these coordinates in sync with 3ds_franbow_ui.h.
    draw_button_badge(draw, 24, PAD_H + 24, "A")
    f_btn = font(FONT_SERIF, 13)
    draw.text((43, PAD_H + 16), "CLICK", font=f_btn, fill=IVORY + (235,))
    draw_button_badge(draw, 110, PAD_H + 24, "B")
    draw.text((129, PAD_H + 16), "BACK", font=f_btn, fill=IVORY + (235,))

    # Wordmark and cat.
    f_title = font(FONT_SERIF, 17)
    title = "FRAN BOW"
    box = draw.textbbox((0, 0), title, font=f_title)
    tx = 236 - (box[2] - box[0]) / 2
    draw.text((tx + 1, PAD_H + 13), title, font=f_title, fill=(0, 0, 0, 180))
    draw.text((tx, PAD_H + 12), title, font=f_title, fill=IVORY + (238,))
    draw.line([(tx + 4, PAD_H + 32), (tx + (box[2] - box[0]) - 4, PAD_H + 32)],
              fill=WINE_LIGHT + (150,), width=1)
    draw_cat(draw, 300, PAD_H + 31, 0.72)

    # Slight grain in the strip too, but keep text readable.
    strip_img = img.crop((0, PAD_H, W, H))
    add_grain(strip_img, rng, 3)
    img.paste(strip_img, (0, PAD_H))

    # Soft inner edge where the touch area meets the strip.
    shade = Image.new("RGBA", (W, 10), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    for y in range(10):
        sd.line([(0, y), (W, y)], fill=(0, 0, 0, 22 - y * 2))
    img.alpha_composite(shade, (0, PAD_H - 10))

    img.save(ROMFS / "bottom_bg.png", optimize=True)

    # Application icon (48x48) and banner (256x128), original artwork.
    icon = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(icon)
    idraw.rounded_rectangle([1, 1, 46, 46], radius=7, fill=(21, 17, 14, 255),
                            outline=(120, 91, 52, 255), width=2)
    idraw.rounded_rectangle([5, 5, 42, 42], radius=5, outline=(82, 22, 26, 220), width=1)
    idraw.ellipse([17, 12, 31, 26], outline=(196, 163, 104, 235), width=2)
    idraw.ellipse([21, 16, 27, 22], fill=(196, 163, 104, 235))
    idraw.polygon([(21, 24), (27, 24), (29, 37), (19, 37)], fill=(196, 163, 104, 235))
    draw_cat(idraw, 33, 39, 0.52)
    icon.save(META / "icon.png")

    banner = Image.new("RGBA", (256, 128), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(banner)
    bdraw.rounded_rectangle([0, 0, 255, 127], radius=10,
                            fill=(20, 16, 13, 255), outline=(120, 91, 52, 255), width=2)
    bdraw.rounded_rectangle([7, 7, 248, 120], radius=7, outline=(82, 22, 26, 220), width=1)
    bdraw.line([(20, 18), (236, 18)], fill=(120, 91, 52, 140), width=1)
    bdraw.line([(20, 110), (236, 110)], fill=(120, 91, 52, 140), width=1)
    f_big = font(FONT_SERIF, 34)
    t1 = "FRAN BOW"
    box = bdraw.textbbox((0, 0), t1, font=f_big)
    bdraw.text(((256 - (box[2] - box[0])) / 2 + 1, 37), t1, font=f_big, fill=(0, 0, 0, 180))
    bdraw.text(((256 - (box[2] - box[0])) / 2, 36), t1, font=f_big, fill=IVORY + (255,))
    f_sub = font(FONT_SMALL, 12)
    sub = "N I N T E N D O   3 D S"
    box = bdraw.textbbox((0, 0), sub, font=f_sub)
    bdraw.text(((256 - (box[2] - box[0])) / 2, 80), sub, font=f_sub, fill=(196, 163, 104, 220))
    draw_cat(bdraw, 221, 82, 0.8)
    bdraw.ellipse([23, 76, 31, 84], outline=(196, 163, 104, 180), width=1)
    banner.save(META / "banner.png")

    print(f"wrote {ROMFS / 'bottom_bg.png'}")
    print(f"wrote {META / 'icon.png'}")
    print(f"wrote {META / 'banner.png'}")


if __name__ == "__main__":
    main()
