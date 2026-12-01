#!/usr/bin/env python3
"""Render workshop/preview.png: a Civ VII-style logo lockup reading
"SID MEIER'S / CIVILIZATION / VI.5".

Run from the repo root:  python3 tools/make-preview.py
Requires Pillow and numpy. The typeface is the game's own Skema Pro Livro,
copied from the Civ VII install; pass CIV7_GAME_DIR to override detection.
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
        light = folder / "skemaprolivro-light.otf"
        if medium.is_file() and light.is_file():
            return medium, light
    raise SystemExit(
        "error: cannot find the Civ VII fonts. Set CIV7_GAME_DIR to the game folder."
    )


MEDIUM, LIGHT = find_fonts()


def background():
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    dx = (x - S / 2) / (S / 2)
    dy = (y - S / 2) / (S / 2)
    r = np.clip(np.sqrt(dx * dx + dy * dy) / 1.15, 0, 1)
    t = (r * r * (3 - 2 * r))[..., None]

    centre = np.array([27, 41, 65], np.float32)
    edge = np.array([6, 9, 16], np.float32)
    bg = centre * (1 - t) + edge * t

    # Warm light behind the wordmark.
    glow = np.exp(
        -(
            ((x - S / 2) / (S * 0.44)) ** 2
            + ((y - S * 0.46) / (S * 0.34)) ** 2
        )
        * 2.0
    )
    bg += np.array([72, 53, 22], np.float32) * glow[..., None] * 0.55

    # Fine grain so the flat gradient does not band.
    rng = np.random.default_rng(7)
    bg += rng.normal(0, 2.2, bg.shape).astype(np.float32)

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


def main():
    canvas = background()

    cream_stops = [
        (0.00, (253, 248, 232)),
        (0.30, (240, 221, 176)),
        (0.62, (205, 168, 104)),
        (0.86, (146, 104, 48)),
        (1.00, (109, 72, 28)),
    ]
    gold_stops = [
        (0.00, (255, 247, 209)),
        (0.26, (245, 214, 136)),
        (0.55, (214, 165, 74)),
        (0.80, (158, 106, 36)),
        (1.00, (95, 60, 18)),
    ]
    deep_outline = (28, 19, 9)

    # SID MEIER'S
    small = ImageFont.truetype(str(LIGHT), int(16.5 * SS))
    mask = text_mask("SID MEIER'S", small, tracking=int(6 * SS))
    layer = metal(
        mask,
        [(0.0, (242, 222, 180)), (1.0, (190, 160, 110))],
        bevel=int(1.2 * SS),
        highlight=(255, 248, 222),
        shade=(62, 42, 16),
        outline=(20, 14, 7),
        outline_alpha=120,
        outline_width=int(0.45 * SS),
    )
    stamp(canvas, layer, (S / 2, 0.225 * S), shadow=int(1.5 * SS))

    # CIVILIZATION
    civ = ImageFont.truetype(str(MEDIUM), int(62 * SS))
    mask = text_mask("CIVILIZATION", civ)
    layer = metal(
        mask,
        cream_stops,
        bevel=int(3.4 * SS),
        highlight=(255, 248, 224),
        shade=(55, 36, 12),
        outline=deep_outline,
    )
    stamp(
        canvas,
        layer,
        (S / 2, 0.345 * S),
        glow=int(5 * SS),
        shadow=int(4 * SS),
    )

    # VI.5
    vi = ImageFont.truetype(str(MEDIUM), int(214 * SS))
    mask = text_mask("VI.5", vi, tracking=int(2 * SS))
    layer = metal(
        mask,
        gold_stops,
        bevel=int(6 * SS),
        highlight=(255, 250, 226),
        shade=(48, 30, 8),
        outline=deep_outline,
    )
    stamp(
        canvas,
        layer,
        (S / 2, 0.615 * S),
        glow=int(11 * SS),
        shadow=int(8 * SS),
    )

    canvas = canvas.convert("RGB").resize((OUT, OUT), Image.LANCZOS)
    target = REPO / "workshop" / "preview.png"
    canvas.save(target, optimize=True)
    print(f"wrote {target} ({canvas.width}x{canvas.height})")


if __name__ == "__main__":
    main()
