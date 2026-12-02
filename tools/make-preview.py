#!/usr/bin/env python3
"""Render workshop/preview.png: a pastiche of the Civ VII "hotfix" splash.

The wordmark "SID MEIER'S / CIVILIZATION" sits above a flat gold-outlined
plaque holding "VI.5" where the splash shows HOTFIX. The background is an
original dark, clouded field rather than any game artwork.

Run from the repo root:  python3 tools/make-preview.py
Requires Pillow and numpy. The typefaces are the game's own Skema Pro Livro
and Core Sansar, copied from the Civ VII install; pass CIV7_GAME_DIR to
override detection.
"""

import os
import pathlib

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

OUT = 512
SS = 4  # supersampling factor
S = OUT * SS

REPO = pathlib.Path(__file__).resolve().parent.parent
FONT_REL = "Base/modules/core/fonts"

GOLD = (228, 187, 60)  # sampled from the splash's plaque outline
INK = (15, 16, 18)

CANDIDATES = [
    os.environ.get("CIV7_GAME_DIR", ""),
    os.path.expanduser(
        "~/snap/steam/common/.local/share/Steam/steamapps/common/Sid Meier's Civilization VII"
    ),
    os.path.expanduser(
        "~/.local/share/Steam/steamapps/common/Sid Meier's Civilization VII"
    ),
    os.path.expanduser(
        "~/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/Sid Meier's Civilization VII"
    ),
    os.path.expanduser(
        "~/Library/Application Support/Steam/steamapps/common/Sid Meier's Civilization VII"
    ),
]


def find_fonts():
    for candidate in CANDIDATES:
        if not candidate:
            continue
        folder = pathlib.Path(candidate) / FONT_REL
        medium = folder / "skemaprolivro-medium.otf"
        sans = folder / "coresansar65.otf"
        if medium.is_file():
            # The splash's plaque lettering is a bold sans, unlike the serif
            # wordmark above it, so mirror that split.
            return medium, sans if sans.is_file() else medium
    raise SystemExit(
        "error: cannot find the Civ VII fonts. Set CIV7_GAME_DIR to the game folder."
    )


MEDIUM, DISPLAY = find_fonts()


def value_noise(rng, cells):
    """Smooth, tile-free value noise sampled up to the supersampled canvas."""
    grid = rng.random((cells, cells), dtype=np.float32)
    small = Image.fromarray((grid * 255).astype(np.uint8), "L")
    return np.asarray(small.resize((S, S), Image.BICUBIC), np.float32) / 255.0


def background():
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    nx = x / (S - 1)
    ny = y / (S - 1)

    bg = np.empty((S, S, 3), np.float32)
    bg[:] = INK

    # Warm light pooling behind the wordmark and plaque.
    warm = np.exp(
        -(((nx - 0.5) / 0.46) ** 2 + ((ny - 0.36) / 0.34) ** 2) * 1.55
    )
    bg += np.array([78, 54, 23], np.float32) * warm[..., None] * 0.62

    # Cool edge light in the top-left corner, like the splash's sky.
    cool = np.exp(
        -(((nx - 0.02) / 0.34) ** 2 + ((ny - 0.01) / 0.30) ** 2) * 1.9
    )
    bg += np.array([38, 64, 100], np.float32) * cool[..., None] * 0.50

    # Blurred parchment and gold washes at the edges, mirroring the way the
    # splash keeps its colour at the periphery and its darkness in the middle.
    parchment = np.exp(
        -(((nx + 0.04) / 0.28) ** 2 + ((ny - 0.60) / 0.44) ** 2) * 2.0
    )
    bg += np.array([64, 57, 45], np.float32) * parchment[..., None] * 0.42

    gold_wash = np.exp(
        -(((nx - 1.02) / 0.30) ** 2 + ((ny - 0.52) / 0.46) ** 2) * 1.8
    )
    bg += np.array([92, 72, 36], np.float32) * gold_wash[..., None] * 0.50

    # Faint warm bounce in the lower-right corner.
    bounce = np.exp(
        -(((nx - 0.96) / 0.30) ** 2 + ((ny - 0.92) / 0.32) ** 2) * 2.2
    )
    bg += np.array([52, 42, 24], np.float32) * bounce[..., None] * 0.40

    # Broad, low-contrast cloud structure.
    rng = np.random.default_rng(11)
    n = (
        0.52 * value_noise(rng, 3)
        + 0.26 * value_noise(rng, 6)
        + 0.14 * value_noise(rng, 12)
        + 0.08 * value_noise(rng, 24)
    )
    n = (n - n.mean()) / (n.std() + 1e-6)
    bg *= (1.0 + 0.070 * n)[..., None]

    # Vignette.
    dx = (nx - 0.5) * 2.0
    dy = (ny - 0.5) * 2.0
    r = np.sqrt(dx * dx + dy * dy) / 1.34
    bg *= (1.0 - 0.48 * np.clip(r, 0, 1) ** 1.7)[..., None]

    # Fine grain so the gradient does not band.
    bg += rng.normal(0, 1.7, bg.shape).astype(np.float32)

    return Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), "RGB").convert(
        "RGBA"
    )


def text_mask(text, font, tracking=0):
    widths = [font.getlength(ch) for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    ascent, descent = font.getmetrics()
    pad = 8 * SS
    canvas = Image.new("L", (int(total) + 2 * pad, ascent + descent + 2 * pad), 0)
    draw = ImageDraw.Draw(canvas)
    baseline = pad + ascent
    x = pad
    for ch, width in zip(text, widths):
        draw.text((x, baseline), ch, font=font, fill=255, anchor="ls")
        x += width + tracking
    return canvas.crop(canvas.getbbox())


def vertical_gradient(width, height, stops):
    rows = np.linspace(0, 1, height)
    rgb = np.zeros((height, 3), np.float32)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        seg = (rows >= p0) & (rows <= p1)
        f = (rows[seg] - p0) / max(p1 - p0, 1e-6)
        rgb[seg] = np.array(c0, np.float32) + (
            np.array(c1, np.float32) - np.array(c0, np.float32)
        ) * f[..., None]

    # Specular band across the upper third.
    shine = 1.0 + 0.16 * np.exp(-(((rows - 0.30) / 0.05) ** 2))
    rgb = np.clip(rgb * shine[:, None], 0, 255)

    column = Image.fromarray(rgb.astype(np.uint8).reshape(height, 1, 3), "RGB")
    return column.resize((width, height))


def metal(mask, stops, bevel, highlight, shade, outline, outline_alpha=235, outline_width=None):
    width, height = mask.size
    layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    layer.paste(vertical_gradient(width, height, stops), (0, 0), mask)

    top = ImageChops.subtract(mask, ImageChops.offset(mask, 0, bevel))
    bottom = ImageChops.subtract(mask, ImageChops.offset(mask, 0, -bevel))
    top = top.filter(ImageFilter.GaussianBlur(SS * 0.9))
    bottom = bottom.filter(ImageFilter.GaussianBlur(SS * 0.9))

    hi = Image.new("RGBA", (width, height), highlight + (0,))
    hi.putalpha(top.point(lambda v: int(v * 0.72)))
    lo = Image.new("RGBA", (width, height), shade + (0,))
    lo.putalpha(bottom.point(lambda v: int(v * 0.75)))
    layer = Image.alpha_composite(layer, hi)
    layer = Image.alpha_composite(layer, lo)

    if outline_width is None:
        outline_width = int(SS * 1.2)
    inner = mask.filter(ImageFilter.MinFilter(2 * int(outline_width) + 1))
    ring = ImageChops.subtract(mask, inner)
    edge = Image.new("RGBA", (width, height), outline + (0,))
    edge.putalpha(ring.point(lambda v: int(v * outline_alpha / 255)))
    return Image.alpha_composite(layer, edge)


def stamp(canvas, layer, centre, glow=0, glow_colour=(198, 146, 56), shadow=0):
    width, height = layer.size
    x = int(centre[0] - width / 2)
    y = int(centre[1] - height / 2)
    alpha = layer.getchannel("A")

    if glow:
        halo = alpha.filter(ImageFilter.GaussianBlur(glow))
        tinted = Image.new("RGBA", (width, height), glow_colour + (0,))
        tinted.putalpha(halo.point(lambda v: int(v * 0.55)))
        canvas.alpha_composite(tinted, (x, y))

    if shadow:
        drop = alpha.filter(ImageFilter.GaussianBlur(shadow))
        tinted = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        tinted.putalpha(drop.point(lambda v: int(v * 0.6)))
        canvas.alpha_composite(tinted, (x, y + int(shadow * 0.5)))

    canvas.alpha_composite(layer, (x, y))


def plaque(canvas, box):
    """Flat gold outline on a near-black plate, like the splash's nameplate."""
    x0, y0, x1, y1 = (int(v * SS) for v in box)

    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle(
        [x0 - 7 * SS, y0 - 6 * SS, x1 + 7 * SS, y1 + 9 * SS],
        fill=(0, 0, 0, 150),
    )
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(6 * SS)))

    plate = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(plate).rectangle([x0, y0, x1, y1], fill=(17, 18, 19, 255))
    canvas.alpha_composite(plate)

    border = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(border).rectangle(
        [x0, y0, x1, y1], outline=GOLD + (255,), width=max(1, int(2.5 * SS))
    )
    canvas.alpha_composite(border)


def main():
    canvas = background()

    # SID MEIER'S
    small = ImageFont.truetype(str(MEDIUM), int(17 * SS))
    mask = text_mask("SID MEIER'S", small, tracking=int(5 * SS))
    layer = metal(
        mask,
        [(0.0, (250, 240, 214)), (1.0, (210, 186, 140))],
        bevel=int(1.1 * SS),
        highlight=(255, 253, 240),
        shade=(52, 36, 14),
        outline=(18, 13, 7),
        outline_alpha=100,
        outline_width=int(0.40 * SS),
    )
    stamp(
        canvas,
        layer,
        (S / 2, 0.180 * S),
        glow=int(1.5 * SS),
        shadow=int(1.4 * SS),
    )

    # CIVILIZATION
    civ = ImageFont.truetype(str(MEDIUM), int(54 * SS))
    mask = text_mask("CIVILIZATION", civ)
    layer = metal(
        mask,
        [
            (0.00, (250, 244, 226)),
            (0.28, (238, 222, 184)),
            (0.60, (208, 178, 120)),
            (0.85, (160, 122, 64)),
            (1.00, (112, 78, 32)),
        ],
        bevel=int(3.0 * SS),
        highlight=(255, 248, 224),
        shade=(52, 34, 11),
        outline=(22, 15, 8),
    )
    stamp(
        canvas,
        layer,
        (S / 2, 0.250 * S),
        glow=int(3.5 * SS),
        shadow=int(3.0 * SS),
    )

    # Gold nameplate with VI.5 where the splash puts HOTFIX.
    plaque(canvas, (36, 212, 476, 316))

    vi = ImageFont.truetype(str(DISPLAY), int(88 * SS))
    mask = text_mask("VI.5", vi, tracking=int(3.0 * SS))
    layer = metal(
        mask,
        [
            (0.00, (255, 253, 247)),
            (0.35, (245, 241, 232)),
            (0.72, (214, 207, 193)),
            (1.00, (160, 150, 132)),
        ],
        bevel=int(3.0 * SS),
        highlight=(255, 255, 250),
        shade=(58, 52, 42),
        outline=(24, 20, 14),
        outline_alpha=225,
    )
    stamp(canvas, layer, (S / 2, 0.515 * S), shadow=int(2.2 * SS))

    canvas = canvas.convert("RGB").resize((OUT, OUT), Image.LANCZOS)
    target = REPO / "workshop" / "preview.png"
    canvas.save(target, optimize=True)
    print(f"wrote {target} ({canvas.width}x{canvas.height})")


if __name__ == "__main__":
    main()
