"""Generate a specimen sheet for Hashmi Nastaleeq.

    python3 tools/specimen.py                     # regular
    python3 tools/specimen.py --font fonts/HashmiNastaleeqKasheeda-Regular.ttf \
        --out analysis/specimen_kasheeda.png --title "ہاشمی نستعلیق کشیدہ" \
        --latin "Hashmi Nastaleeq Kasheeda" --version v1.003
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import flatten_contours, glyph_contours, rasterize, shape_text  # noqa: E402

FONT = "fonts/HashmiNastaleeq-Regular.ttf"
OUT = "analysis/specimen.png"
TITLE = "ہاشمی نستعلیق"
LATIN = "Hashmi Nastaleeq"
TAGLINE = "اردو کے لیے ایک نیا نستعلیق فونٹ"
VERSION = "v1.000"

W = 1500
PAD = 56
BG = (246, 241, 231)
INK = (28, 26, 23)
MUTED = (122, 112, 98)
ACCENT = (150, 116, 52)


def measure(text, size, ttf, direction="rtl"):
    buf, _ = shape_text(FONT, text, direction=direction)
    upem = ttf["head"].unitsPerEm
    return sum(p.x_advance for p in buf.glyph_positions) * size / float(upem)


def wrap(text, size, ttf, max_w, direction="rtl"):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if not cur or measure(trial, size, ttf, direction) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(canvas, ttf, text, y, size, color=INK, x=None, align="right",
               max_w=None, direction="rtl"):
    """Draw one line of shaped text; returns the new y."""
    buf, hbfont = shape_text(FONT, text, direction=direction)
    upem = ttf["head"].unitsPerEm
    scale = size / float(upem)
    names = ttf.getGlyphOrder()

    items = []
    pen = 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        items.append((names[info.codepoint], pen + pos.x_offset, pos.y_offset))
        pen += pos.x_advance
    total = pen * scale

    polys = []
    for name, ox, oy in items:
        for p in flatten_contours(glyph_contours(ttf, name)):
            q = p.copy()
            q[:, 0] += ox
            q[:, 1] += oy
            polys.append(q)
    if not polys:
        return y + size

    xs = np.concatenate([p[:, 0] for p in polys])
    ys = np.concatenate([p[:, 1] for p in polys])
    x0 = (W - PAD - total) if align == "right" else PAD
    if x is not None:
        x0 = x

    cov = rasterize(polys, xs.min(), ys.min(), xs.max(), ys.max(), scale)
    top = int(y)
    left = int(x0 + (xs.min()) * scale)
    h, w = cov.shape
    if top + h > canvas.shape[0] or left + w > canvas.shape[1]:
        return y + size
    a = cov[..., None]
    region = canvas[top:top + h, left:left + w]
    canvas[top:top + h, left:left + w] = (
        region * (1 - a) + np.array(color, dtype=np.float32) * a)
    return y + h


def label(canvas, y, text, color=MUTED, size=15):
    img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    d.text((PAD, y), text, fill=color, font=None)
    out = np.asarray(img, dtype=np.float32)
    canvas[:, :, :] = out
    return y + size + 10


def rule(canvas, y, color=(214, 203, 184)):
    canvas[int(y):int(y) + 1, PAD:W - PAD] = np.array(color, dtype=np.float32)
    return y + 1


def main():
    ttf = TTFont(FONT)
    canvas = np.ones((2600, W, 3), dtype=np.float32) * np.array(BG, dtype=np.float32)

    y = 46
    y = text_block(canvas, ttf, TITLE, y, 150)
    y = text_block(canvas, ttf, LATIN, y + 2, 30, MUTED,
                   direction="ltr", align="right")
    y = text_block(canvas, ttf, TAGLINE, y, 30, ACCENT)
    y += 18
    y = rule(canvas, y + 4)
    y += 34

    y = text_block(canvas, ttf, "بِسْمِ اللّٰهِ الرَّحْمٰنِ الرَّحِيْمِ", y, 96)
    y += 26
    y = rule(canvas, y)
    y += 30

    y = label(canvas, y, "ALPHABET")
    for line in wrap("ا ب پ ت ٹ ث ج چ ح خ د ڈ ذ ر ڑ ز ژ س ش ص ض ط ظ ع غ ف ق ک گ ل م ن و ہ ھ ء ی ے",
                     52, ttf, W - 2 * PAD):
        y = text_block(canvas, ttf, line, y, 52) + 2
    y += 24

    y = label(canvas, y, "TEXT — 40 / 28 / 20 px")
    para = ("اردو دنیا کی خوبصورت زبانوں میں سے ایک ہے۔ اس کی خوبصورتی کا ایک بڑا حصہ "
            "نستعلیق خطاطی ہے، جو کاغذ پر سیاہی کی لہروں کی طرح بہتی ہے۔")
    for size in (40, 28, 20):
        for line in wrap(para, size, ttf, W - 2 * PAD):
            y = text_block(canvas, ttf, line, y, size) + 2
        y += 12
    y += 20

    y = rule(canvas, y)
    y += 26
    y = label(canvas, y, "POETRY")
    y = text_block(canvas, ttf, "ستاروں سے آگے جہاں اور بھی ہیں", y, 44)
    y = text_block(canvas, ttf, "ابھی عشق کے امتحاں اور بھی ہیں", y, 44)
    y += 22

    y = rule(canvas, y)
    y += 26
    y = label(canvas, y, "NUMERALS & PUNCTUATION")
    y = text_block(canvas, ttf, "۱۲۳۴۵۶۷۸۹۰  ! ، ۔ ؟ ؛ : ( )", y, 42)
    y = text_block(canvas, ttf, "0123456789  Aa Bb Cc  ( ) « »", y, 36,
                   direction="ltr")
    y += 22

    y = rule(canvas, y)
    y += 24
    n_glyphs = len(ttf.getGlyphOrder())
    upem = ttf["head"].unitsPerEm
    y = text_block(canvas, ttf,
                   "%s · %s glyphs · UPM %d · %s" % (LATIN, format(n_glyphs, ","), upem, VERSION),
                   y, 22, MUTED, direction="ltr")

    img = Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
    img = img.crop((0, 0, W, min(2600, int(y) + 40)))
    os.makedirs("analysis", exist_ok=True)
    img.save(OUT)
    print("wrote", OUT, img.size)


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="specimen sheet")
    ap.add_argument("--font", default=FONT)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--title", default=TITLE)
    ap.add_argument("--latin", default=LATIN)
    ap.add_argument("--tagline", default=TAGLINE)
    ap.add_argument("--version", default=VERSION)
    return ap.parse_args(argv)


if __name__ == "__main__":
    _a = parse_args()
    FONT, OUT = _a.font, _a.out
    TITLE, LATIN, TAGLINE, VERSION = _a.title, _a.latin, _a.tagline, _a.version
    main()
