"""
Independent renderer: HarfBuzz shaping + FreeType rasterisation.

This is deliberately *not* the project's own rasteriser — it is the same
pipeline a browser or an operating system uses, so the pictures it produces are
an unbiased check of what people will actually see.

    python3 tools/ft_render.py FONT.ttf "اردو متن" out.png --size 64
"""
import sys

import numpy as np
from PIL import Image

import freetype
import uharfbuzz as hb


def shape(font_path, text, direction="rtl"):
    blob = hb.Blob.from_file_path(font_path)
    face = hb.Face(blob)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = direction
    if direction == "rtl":
        buf.script = "Arab"
        buf.language = "ur"
    else:
        buf.guess_segment_properties()
    hb.shape(font, buf)
    return buf.glyph_infos, buf.glyph_positions


def render(font_path, text, out_path, size=64, padding=24,
           fg=(20, 20, 28), bg=(255, 255, 255), direction="rtl", max_width=None):
    infos, positions = shape(font_path, text, direction)

    face = freetype.Face(font_path)
    face.set_pixel_sizes(0, size)
    upem = face.units_per_EM

    # layout in pixels
    items = []
    pen = 0.0
    for info, pos in zip(infos, positions):
        x = pen + pos.x_offset * size / upem
        y = -pos.y_offset * size / upem
        items.append((info.codepoint, x, y))
        pen += pos.x_advance * size / upem
    total_w = pen

    # render each glyph
    glyphs = []
    for gid, x, y in items:
        face.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        bmp = face.glyph.bitmap
        if bmp.width == 0 or bmp.rows == 0:
            continue
        arr = np.array(bmp.buffer, dtype=np.uint8).reshape(bmp.rows, bmp.width)
        arr = arr[:, :bmp.width].astype(np.float32) / 255.0
        left = x + face.glyph.bitmap_left
        top = y - face.glyph.bitmap_top
        glyphs.append((arr, left, top))

    if not glyphs:
        Image.new("RGB", (10, 10), "white").save(out_path)
        return

    x0 = min(g[1] for g in glyphs)
    y0 = min(g[2] for g in glyphs)
    x1 = max(g[1] + g[0].shape[1] for g in glyphs)
    y1 = max(g[2] + g[0].shape[0] for g in glyphs)

    W = int(np.ceil(x1 - x0)) + 2 * padding
    H = int(np.ceil(y1 - y0)) + 2 * padding
    if max_width:
        W = min(W, max_width)

    cov = np.zeros((H, W), dtype=np.float32)
    for arr, left, top in glyphs:
        gx = int(round(left - x0)) + padding
        gy = int(round(top - y0)) + padding
        h, w = arr.shape
        gx2, gy2 = min(gx + w, W), min(gy + h, H)
        if gx2 <= gx or gy2 <= gy:
            continue
        cov[gy:gy2, gx:gx2] = np.maximum(cov[gy:gy2, gx:gx2],
                                         arr[:gy2 - gy, :gx2 - gx])

    img = np.ones((H, W, 3), dtype=np.float32) * np.array(bg, np.float32) / 255.0
    a = cov[..., None]
    img = img * (1 - a) + np.array(fg, np.float32) / 255.0 * a
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out_path)


if __name__ == "__main__":
    font = sys.argv[1]
    text = sys.argv[2]
    out = sys.argv[3]
    size = 64
    for i, a in enumerate(sys.argv):
        if a == "--size":
            size = int(sys.argv[i + 1])
    render(font, text, out, size=size)
    print("wrote", out)
