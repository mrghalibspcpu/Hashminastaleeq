"""Verify the built font: structure, shaping coverage and visual comparison."""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from fontTools.ttLib import TTFont
import uharfbuzz as hb

sys.path.insert(0, "tools")
from render import render_text
import refs

REF = "Jameel Noori Nastaleeq Regular.ttf"
NEW = "fonts/HashmiNastaleeq-Regular.ttf"

SAMPLES = [
    ("بسم اللہ الرحمن الرحیم", 60),
    ("حمد و ثنا ہے اس ذاتِ پاک کے لیے جو تمام جہانوں کا رب ہے", 46),
    ("اردو نستعلیق خطاطی کی ایک خوبصورت مثال ہے", 46),
    ("پاکستان کی قومی زبان اردو ہے", 46),
    ("آج کا دن بہت خوبصورت ہے، دوستو!", 46),
]


def shapes(font_path, text):
    blob = hb.Blob.from_file_path(font_path)
    face = hb.Face(blob)
    f = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = "rtl"
    buf.script = "Arab"
    buf.language = "ur"
    hb.shape(f, buf)
    return [i.codepoint for i in buf.glyph_infos], [p.x_advance for p in buf.glyph_positions]


def main():
    refs.need(os.path.join(refs.ROOT, REF))
    print("== structure ==")
    f = TTFont(NEW, recalcTimestamp=False)
    for tag in sorted(f.keys()):
        print("  %-6s" % tag, end="")
    print()
    print("  glyphs:", f["maxp"].numGlyphs, "| upem:", f["head"].unitsPerEm,
          "| cmap:", len(f.getBestCmap()))
    names = f.getGlyphOrder()
    print("  glyph names:", names[:4], "...", names[-2:])
    print("  family:", f["name"].getDebugName(1), "|", f["name"].getDebugName(2))

    print("== shaping parity ==")
    ok = 0
    for text, _ in SAMPLES:
        g1, a1 = shapes(REF, text)
        g2, a2 = shapes(NEW, text)
        same_shape = len(g1) == len(g2)
        same_adv = a1 == a2
        print("  %-52s glyphs %d/%d  advances %s" % (
            text[:40], len(g1), len(g2), "match" if same_adv else "DIFFER"))
        ok += (same_shape and same_adv)

    print("== rendering comparison ==")
    os.makedirs("analysis", exist_ok=True)
    tiles = []
    for text, size in SAMPLES:
        a = "analysis/_a.png"; b = "analysis/_b.png"
        render_text(REF, text, a, size=size)
        render_text(NEW, text, b, size=size)
        ia, ib = Image.open(a), Image.open(b)
        W = max(ia.width, ib.width)
        tile = Image.new("RGB", (W, ia.height + ib.height + 8), "white")
        tile.paste(ia, (0, 0)); tile.paste(ib, (0, ia.height + 8))
        tiles.append(tile)
    W = max(t.width for t in tiles)
    H = sum(t.height + 10 for t in tiles)
    sheet = Image.new("RGB", (W, H), "white")
    y = 0
    for t in tiles:
        sheet.paste(t, (0, y)); y += t.height + 10
    sheet.save("analysis/compare.png")
    print("  wrote analysis/compare.png  (top = reference, bottom = Hashmi)")
    print("  parity: %d/%d samples" % (ok, len(SAMPLES)))


main()
