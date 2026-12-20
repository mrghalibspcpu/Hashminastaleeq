"""
Evidence sheets: reference and Hashmi drawn by the browser-grade pipeline.

Everything here is HarfBuzz shaping + FreeType rasterising, i.e. exactly what a
browser or an operating system will show.

    python3 tools/evidence.py
      analysis/compare_freetype.png  five lines, reference above Hashmi
      analysis/zoom.png              one line at 170 px, stacked
      analysis/diff.png              one line at 300 px with a difference map
                                     (red = reference only, blue = Hashmi only)
"""
import argparse
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ft_render
import refs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "Jameel Noori Nastaleeq Regular.ttf")
NEW = os.path.join(ROOT, "fonts", "HashmiNastaleeq-Regular.ttf")
OUT = os.path.join(ROOT, "analysis")
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

TAG = ""
REF_LABEL = "Jameel Noori"
NEW_LABEL = "Hashmi"


def _out(name):
    return os.path.join(OUT, TAG + name)


SETS = {
    "urdu": None,   # filled in below
    "arabic": [
        ("بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ", 60),
        ("الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ الرَّحْمَٰنِ الرَّحِيمِ", 46),
        ("اللَّهُ لَا إِلَٰهَ إِلَّا هُوَ الْحَيُّ الْقَيُّومُ", 46),
        ("إِنَّ مَعَ الْعُسْرِ يُسْرًا وَقُل رَّبِّ زِدْنِي عِلْمًا", 46),
        ("وَالْعَصْرِ إِنَّ الْإِنسَانَ لَفِي خُسْرٍ", 46),
    ],
}
ZOOM_TEXT = "کتاب طوطا ھمارا محبت"
DIFF_TEXT = "کتاب طوطا ھمارا محبت"

LINES = [
    ("بسم اللہ الرحمن الرحیم", 60),
    ("حمد و ثنا ہے اس ذاتِ پاک کے لیے جو تمام جہانوں کا رب ہے", 46),
    ("اردو نستعلیق خطاطی کی ایک خوبصورت مثال ہے", 46),
    ("پاکستان کی قومی زبان اردو ہے", 46),
    ("آج کا دن بہت خوبصورت ہے، دوستو!", 46),
]
SETS["urdu"] = LINES
SETS["latin"] = [
    ("Handgloves Hamburgefonstiv", 64),
    ("The quick brown fox jumps over the lazy dog", 46),
    ("Typography is the craft of endowing human language with a durable visual form", 40),
    ("Hashmi Grotesk Regular 2026  \u2014  aeiou AEIOU", 52),
    ("Numbers 1,234.56 (78%) & [brackets] \u2014 Hashmi Grotesk", 40),
]
DIRECTIONS = {"urdu": "rtl", "arabic": "rtl", "latin": "ltr"}
DIRECTION = "rtl"


def _ink(path, text, size, direction="rtl"):
    tmp = os.path.join(OUT, "_tmp.png")
    ft_render.render(path, text, tmp, size=size, direction=direction)
    im = Image.open(tmp).convert("L")
    a = 1.0 - np.asarray(im, dtype=np.float32) / 255.0
    ys, xs = np.nonzero(a > 0.25)
    if len(ys):
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return a


def _label(draw, xy, text, font, fill=(108, 112, 126)):
    draw.text(xy, text, font=font, fill=fill)


def compare():
    tiles = []
    for text, size in LINES:
        top = _ink(REF, text, size, DIRECTION)
        bot = _ink(NEW, text, size, DIRECTION)
        w = max(top.shape[1], bot.shape[1])
        h = top.shape[0] + bot.shape[0] + 26
        rgb = np.ones((h, w + 20, 3), dtype=np.float32)
        for img, y in ((top, 10), (bot, top.shape[0] + 26)):
            a = img[..., None]
            rgb[y:y + img.shape[0], 10:10 + img.shape[1]] *= (1 - a)
        tiles.append((rgb * 255).astype(np.uint8))
    title = "HarfBuzz + FreeType  —  %s above, %s below" % (REF_LABEL, NEW_LABEL)
    title_w = ImageDraw.Draw(Image.new("RGB", (10, 10))).textlength(title, font=SANS_B and ImageFont.truetype(SANS_B, 26))
    W = max(max(t.shape[1] for t in tiles), int(title_w) + 28)
    H = sum(t.shape[0] + 14 for t in tiles) + 70
    sheet = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(SANS_B, 26)
    fs = ImageFont.truetype(SANS, 17)
    d.text((14, 12), title, font=f, fill=(24, 26, 34))
    y = 56
    for t in tiles:
        sheet.paste(Image.fromarray(t), (0, y))
        y += t.shape[0] + 14
    sheet.save(_out("compare_freetype.png"))
    print("wrote", os.path.relpath(_out("compare_freetype.png"), ROOT), sheet.size)


def zoom():
    text = ZOOM_TEXT
    top = _ink(REF, text, 170, DIRECTION)
    bot = _ink(NEW, text, 170, DIRECTION)
    W = max(top.shape[1], bot.shape[1]) + 24
    H = top.shape[0] + bot.shape[0] + 80
    img = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(img)
    for arr, y, tag in ((top, 44, REF_LABEL), (bot, top.shape[0] + 66, NEW_LABEL)):
        rgb = np.ones((arr.shape[0], arr.shape[1], 3), np.float32) * (1 - arr[..., None])
        img.paste(Image.fromarray((rgb * 255).astype(np.uint8)), (12, y))
        d.text((14, y - 24), tag, font=ImageFont.truetype(SANS, 17), fill=(108, 112, 126))
    img.save(_out("zoom.png"))
    print("wrote", os.path.relpath(_out("zoom.png"), ROOT), img.size)


def diff():
    text = DIFF_TEXT
    a = _ink(REF, text, 300, DIRECTION)
    b = _ink(NEW, text, 300, DIRECTION)
    h = max(a.shape[0], b.shape[0])
    w = max(a.shape[1], b.shape[1])
    A = np.zeros((h, w), np.float32); B = np.zeros((h, w), np.float32)
    A[:a.shape[0], :a.shape[1]] = a
    B[:b.shape[0], :b.shape[1]] = b
    # the two renders are cropped to their own ink box, so allow a small
    # translation before comparing (sub-pixel phase of the first stem)
    ia = A > 0.35
    best, best_shift = 0.0, (0, 0)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            Bs = np.zeros_like(B)
            ys0, ys1 = max(0, dy), min(h, h + dy)
            xs0, xs1 = max(0, dx), min(w, w + dx)
            Bs[ys0:ys1, xs0:xs1] = B[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            ibs = Bs > 0.35
            u = float((ia | ibs).sum())
            if u:
                v = float((ia & ibs).sum()) / u
                if v > best:
                    best, best_shift = v, (dx, dy)
    dx, dy = best_shift
    Bs = np.zeros_like(B)
    ys0, ys1 = max(0, dy), min(h, h + dy)
    xs0, xs1 = max(0, dx), min(w, w + dx)
    Bs[ys0:ys1, xs0:xs1] = B[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
    B = Bs
    ia, ib = A > 0.35, B > 0.35
    rgb = np.ones((h, w, 3), np.float32)
    rgb[ia & ib] = (0.10, 0.10, 0.12)
    rgb[ia & ~ib] = (0.86, 0.16, 0.16)
    rgb[~ia & ib] = (0.16, 0.36, 0.88)
    inter = float((ia & ib).sum())
    union = float((ia | ib).sum())
    W, H = w + 28, h + 86
    sheet = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(sheet)
    d.text((14, 12), "300 px per em — black = both, red = reference only, blue = %s only" % NEW_LABEL,
           font=ImageFont.truetype(SANS_B, 20), fill=(24, 26, 34))
    d.text((14, 40), "ink overlap %.2f%%  (best alignment, shift %+d,%+d px)"
           % (100.0 * inter / max(union, 1), dx, dy),
           font=ImageFont.truetype(SANS, 18), fill=(14, 116, 92))
    sheet.paste(Image.fromarray((rgb * 255).astype(np.uint8)), (14, 72))
    sheet.save(_out("diff.png"))
    print("wrote", os.path.relpath(_out("diff.png"), ROOT), sheet.size,
          "ink overlap %.2f%%" % (100.0 * inter / max(union, 1)))


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--ref", help="reference font (default: Jameel Noori Nastaleeq Regular)")
    ap.add_argument("--new", help="our font (default: fonts/HashmiNastaleeq-Regular.ttf)")
    ap.add_argument("--out", help="output directory (default: analysis)")
    ap.add_argument("--tag", default="", help="filename prefix, e.g. 'kasheeda_'")
    ap.add_argument("--set", default="urdu", choices=sorted(SETS),
                    help="sample text set the sheets are drawn with")
    ap.add_argument("--ref-label", default="Jameel Noori")
    ap.add_argument("--new-label", default="Hashmi")
    return ap.parse_args(argv)


def main(argv=None):
    global REF, NEW, OUT, TAG, REF_LABEL, NEW_LABEL, LINES, ZOOM_TEXT, DIFF_TEXT, DIRECTION
    args = parse_args(argv)
    DIRECTION = DIRECTIONS.get(args.set, "rtl")
    if args.set != "urdu":
        LINES = SETS[args.set]
        ZOOM_TEXT = DIFF_TEXT = LINES[1][0]
    if args.ref:
        REF = os.path.abspath(args.ref)
    if args.new:
        NEW = os.path.abspath(args.new)
    if args.out:
        OUT = os.path.abspath(args.out)
    refs.need(REF)
    TAG, REF_LABEL, NEW_LABEL = args.tag, args.ref_label, args.new_label
    os.makedirs(OUT, exist_ok=True)
    compare()
    zoom()
    diff()


if __name__ == "__main__":
    main()
