#!/usr/bin/env python3
"""Draw the Android launcher icon with Hashmi Nastaleeq itself.

The word "حشمی" is shaped with HarfBuzz (so the nastaliq joins are the real
ones), each glyph is rasterised with FreeType and composited by hand — no
outside design tool, no copied artwork.

    python3 tools/make_app_icon.py
"""
from __future__ import annotations

import math
import os

import freetype
import numpy as np
import uharfbuzz as hb
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(ROOT, "fonts", "HashmiNastaleeq-Regular.ttf")
RES = os.path.join(ROOT, "android", "app", "src", "main", "res")

BG_TOP = (18, 132, 104)
BG_BOTTOM = (5, 44, 33)
INK = (255, 255, 255)

WORD = "ح"   # first letter of حشمی — reads well even at 48 px


def shaped_mask(text: str, pixel_size: int) -> Image.Image:
    """White-on-transparent raster of `text`, shaped and positioned properly."""
    blob = hb.Blob.from_file_path(FONT)
    face = hb.Face(blob)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)

    ft = freetype.Face(FONT)
    ft.set_pixel_sizes(pixel_size, pixel_size)
    scale = pixel_size / face.upem

    # First pass: where does everything land?
    pen = 0
    placed = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        ft.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER)
        g = ft.glyph
        left = int(round((pen + pos.x_offset) * scale)) + g.bitmap_left
        top = -int(round(pos.y_offset * scale)) - g.bitmap_top
        bmp = g.bitmap
        w, rows, pitch = bmp.width, bmp.rows, bmp.pitch
        if w > 0 and rows > 0:
            data = np.array(bmp.buffer, dtype=np.uint8)[: rows * pitch].reshape(rows, pitch)[:, :w]
            placed.append((left, top, data))
        pen += pos.x_advance

    minx = min(p[0] for p in placed)
    miny = min(p[1] for p in placed)
    maxx = max(p[0] + p[2].shape[1] for p in placed)
    maxy = max(p[1] + p[2].shape[0] for p in placed)

    canvas = Image.new("L", (maxx - minx + 2, maxy - miny + 2), 0)
    for left, top, data in placed:
        layer = Image.fromarray(data, mode="L")
        x, y = left - minx + 1, top - miny + 1
        region = canvas.crop((x, y, x + layer.width, y + layer.height))
        canvas.paste(Image.fromarray(
            np.maximum(np.array(region), np.array(layer)), mode="L"
        ), (x, y))
    return canvas


def rounded_mask(size: int, radius_ratio: float = 0.22) -> Image.Image:
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size * 4 - 1, size * 4 - 1), radius=int(size * 4 * radius_ratio), fill=255
    )
    return mask.resize((size, size), Image.LANCZOS)


def gradient(size: int) -> Image.Image:
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        t = y / max(size - 1, 1)
        # ease so most of the tile stays in the deep green
        e = t ** 1.35
        px_row = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * e) for i in range(3))
        for x in range(size):
            px[x, y] = px_row
    return img.convert("RGBA")


def legacy_icon(size: int) -> Image.Image:
    base = gradient(size)
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse(
        (int(size * 0.18), int(size * 0.06), int(size * 0.92), int(size * 0.80)),
        fill=(255, 255, 255, 26),
    )
    base = Image.alpha_composite(base, glow.filter(ImageFilter.GaussianBlur(size * 0.10)))

    word = shaped_mask(WORD, int(size * 1.30))
    target_w = int(size * 0.56)
    target_h = int(word.height * target_w / word.width)
    word = word.resize((target_w, target_h), Image.LANCZOS)

    ink = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ink.paste(Image.new("RGBA", word.size, INK + (255,)), (
        (size - target_w) // 2, int(size * 0.50) - target_h // 2
    ), word)
    # soft shadow so the strokes stay readable on any wallpaper
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    shadow.paste(Image.new("RGBA", word.size, (0, 0, 0, 110)), (
        (size - target_w) // 2, int(size * 0.50) - target_h // 2 + max(1, size // 90)
    ), word)
    base = Image.alpha_composite(base, shadow.filter(ImageFilter.GaussianBlur(size * 0.012)))
    base = Image.alpha_composite(base, ink)

    base.putalpha(rounded_mask(size))
    return base


def adaptive_foreground(size: int) -> Image.Image:
    """108dp canvas; the safe zone is the middle ~66%, so the word is inset."""
    base = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    word = shaped_mask(WORD, int(size * 0.62))
    target_w = int(size * 0.36)
    target_h = int(word.height * target_w / word.width)
    word = word.resize((target_w, target_h), Image.LANCZOS)
    ink = Image.new("RGBA", word.size, INK + (255,))
    base.paste(ink, ((size - target_w) // 2, (size - target_h) // 2), word)
    return base


def main() -> None:
    densities = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    for name, size in densities.items():
        folder = os.path.join(RES, f"mipmap-{name}")
        os.makedirs(folder, exist_ok=True)
        legacy_icon(size).save(os.path.join(folder, "ic_launcher.png"))
        # adaptive foreground is drawn on a 108dp canvas = 1.5x the legacy size
        adaptive_foreground(int(size * 1.5)).save(
            os.path.join(folder, "ic_launcher_foreground.png")
        )
        print(f"{folder}: {size}px")

    # preview for the docs page
    os.makedirs(os.path.join(ROOT, "docs", "img"), exist_ok=True)
    legacy_icon(512).save(os.path.join(ROOT, "docs", "img", "app-icon.png"))
    legacy_icon(256).save("/tmp/icon-preview.png")
    print("docs/img/app-icon.png written")


if __name__ == "__main__":
    main()
