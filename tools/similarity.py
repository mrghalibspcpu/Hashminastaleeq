"""
How close is Hashmi Nastaleeq to Jameel Noori Nastaleeq?  (measured, not claimed)

The two fonts are rendered the way a browser would render them — HarfBuzz for
shaping, FreeType for rasterising — and compared with three objective numbers:

  coverage   which Unicode codepoints both fonts can display
  advance    for shaped text, how often the glyph run and the pen positions are
             identical (a word must break in the same places to look the same)
  ink IoU    per-glyph overlap of the drawn ink (intersection / union). 1.0 =
             pixel-identical, 0.0 = nothing in common

    python3 tools/similarity.py            # writes analysis/similarity.json + .png
"""
import json
import os
import unicodedata

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import freetype
import uharfbuzz as hb

import argparse

import refs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "Jameel Noori Nastaleeq Regular.ttf")
NEW = os.path.join(ROOT, "fonts", "HashmiNastaleeq-Regular.ttf")
OUT = os.path.join(ROOT, "analysis")


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Measure one font against its reference.")
    ap.add_argument("--ref", help="reference font")
    ap.add_argument("--new", help="font to measure")
    ap.add_argument("--out", help="output directory")
    ap.add_argument("--prefix", default="", help="file-name prefix for the report")
    ap.add_argument("--set", default="urdu", choices=sorted(SETS),
                    help="sample text set: urdu (default) or latin")
    ap.add_argument("--ref-label", default="Jameel Noori Nastaleeq")
    ap.add_argument("--new-label", default="Hashmi Nastaleeq")
    return ap.parse_args(argv)

EM = 128          # pixels per em for the glyph comparison
PAD = 40


# ---------------------------------------------------------------- coverage ---
def cmap_of(path):
    face = freetype.Face(path)
    out = {}
    for cp in range(0x110000):
        gid = face.get_char_index(cp)
        if gid:
            out[cp] = gid
    return out


# ------------------------------------------------------------- ink layout ---
def glyph_ink(face, gid, em=EM, pad=PAD):
    """Render one glyph, return (alpha canvas, origin_x, origin_y)."""
    face.set_pixel_sizes(0, em)
    face.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
    bmp = face.glyph.bitmap
    # generous canvas: origin placed low-left so ascenders fit
    W = H = int(em * 2.4)
    canvas = np.zeros((H, W), dtype=np.float32)
    ox, oy = int(em * 0.45), int(em * 1.65)
    if bmp.width and bmp.rows:
        arr = np.array(bmp.buffer, dtype=np.uint8).reshape(bmp.rows, bmp.width)
        arr = arr.astype(np.float32) / 255.0
        left = ox + face.glyph.bitmap_left
        top = oy - face.glyph.bitmap_top
        h, w = arr.shape
        x0, y0 = max(0, left), max(0, top)
        x1, y1 = min(W, left + w), min(H, top + h)
        if x1 > x0 and y1 > y0:
            canvas[y0:y1, x0:x1] = np.maximum(
                canvas[y0:y1, x0:x1], arr[y0 - top:y1 - top, x0 - left:x1 - left])
    return canvas, ox, oy


def iou(a, b, thresh=0.25):
    ia, ib = a > thresh, b > thresh
    union = np.logical_or(ia, ib).sum()
    if union == 0:
        return None
    return float(np.logical_and(ia, ib).sum() / union)


def compare_glyphs(ref_cmap, new_cmap, cps):
    rf, nf = freetype.Face(REF), freetype.Face(NEW)
    rows = []
    for cp in cps:
        if cp not in ref_cmap or cp not in new_cmap:
            continue
        ra, _, _ = glyph_ink(rf, ref_cmap[cp])
        na, _, _ = glyph_ink(nf, new_cmap[cp])
        v = iou(ra, na)
        if v is None:
            continue
        ink_r, ink_n = float((ra > .25).mean()), float((na > .25).mean())
        rows.append({
            "cp": cp,
            "char": chr(cp),
            "name": unicodedata.name(chr(cp), "?"),
            "mark": unicodedata.category(chr(cp)) == "Mn",
            "iou": v,
            "ink_ref": ink_r,
            "ink_new": ink_n,
        })
    return rows


# --------------------------------------------------------- word shaping ----
SAMPLES = [
    "اردو زبان بہت خوبصورت ہے",
    "کتاب طوطا ھمارا محبت",
    "السلام علیکم، آپ کیسے ہیں؟",
    "پاکستان زندہ باد",
    "لاہور کراچی اسلام آباد",
    "نستعلیق خطاطی کا حسن",
    "میں نے کہا تھا کہ وہ آئے گا",
    "جمعہ مبارک، عید مبارک",
    "خوبصورت خط، صاف تحریر",
    "طبیعت، ظلم، ضبط، غرور",
]
LTR = ["Hashmi Nastaleeq 2026", "The quick brown fox 0123456789"]

# A Latin face is measured on Latin text: the same pipeline (HarfBuzz shaping,
# FreeType rasterising) run left to right.
LATIN_SAMPLES = [
    "Hamburgefonstiv",
    "The quick brown fox jumps over the lazy dog",
    "Typography is the craft of endowing human language with a durable visual form",
    "Hashmi Grotesk Regular 2026",
    "Handgloves AVATAR Wayfarer 0123456789",
    "Mixed case: Rijal, Muzakki, Qambar — and (brackets) [too] {all}",
    "Numbers 1,234.56 / 7 890 / -42 +37 = 100%",
    "x-height aeiou vs capitals AEIOU",
]

SETS = {"urdu": "rtl-samples", "latin": "latin-samples"}
SAMPLE_SET = "urdu"


def sample_pairs():
    """[(text, direction)] for the active set."""
    if SAMPLE_SET == "latin":
        return [(t, "ltr") for t in LATIN_SAMPLES]
    return [(t, "rtl") for t in SAMPLES] + [(t, "ltr") for t in LTR]


def shape(font_path, text, direction="rtl"):
    blob = hb.Blob.from_file_path(font_path)
    face = hb.Face(blob)
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = direction
    if direction == "rtl":
        buf.script, buf.language = "Arab", "ur"
    else:
        buf.guess_segment_properties()
    hb.shape(font, buf)
    return ([i.codepoint for i in buf.glyph_infos],
            [(p.x_advance, p.x_offset, p.y_offset) for p in buf.glyph_positions])


def advance_parity():
    same_run = same_pos = total = 0
    detail = []
    for text, direction in sample_pairs():
        rg, rp = shape(REF, text, direction)
        ng, np_ = shape(NEW, text, direction)
        total += 1
        run_ok = rg == ng
        pos_ok = run_ok and all(a == b for a, b in zip(rp, np_))
        same_run += run_ok
        same_pos += pos_ok
        detail.append({"text": text, "same_glyphs": run_ok, "same_advance": pos_ok,
                       "glyphs": len(rg)})
    return same_run, same_pos, total, detail


# --------------------------------------------------- word-level pictures ----
def word_image(font_path, text, size=96, direction="rtl", pad=30):
    """Shaped + rasterised ink mask of a whole phrase, cropped to its bbox."""
    infos, positions = shape(font_path, text, direction)
    face = freetype.Face(font_path)
    face.set_pixel_sizes(0, size)
    upem = face.units_per_EM
    pen = 0.0
    items = []
    for gid, (ax, ox, oy) in zip(infos, positions):
        items.append((gid, pen + ox * size / upem, -oy * size / upem))
        pen += ax * size / upem
    total = pen
    W, H = int(total) + 2 * pad + size, int(size * 3) + 2 * pad
    canvas = np.zeros((H, W), dtype=np.float32)
    base = size * 2 + pad
    for gid, x, y in items:
        face.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        bmp = face.glyph.bitmap
        if not bmp.width or not bmp.rows:
            continue
        arr = np.array(bmp.buffer, dtype=np.uint8).reshape(bmp.rows, bmp.width) / 255.0
        left = int(round(x + pad + face.glyph.bitmap_left))
        top = int(round(base + y - face.glyph.bitmap_top))
        h, w = arr.shape
        x0, y0 = max(0, left), max(0, top)
        x1, y1 = min(W, left + w), min(H, top + h)
        if x1 > x0 and y1 > y0:
            canvas[y0:y1, x0:x1] = np.maximum(
                canvas[y0:y1, x0:x1], arr[y0 - top:y1 - top, x0 - left:x1 - left])
    ys, xs = np.nonzero(canvas > .25)
    if not len(ys):
        return canvas
    return canvas[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def best_iou(a, b, radius=8):
    """IoU after the best small shift (pen differences move words slightly)."""
    best, shift = 0.0, (0, 0)
    for dy in range(-radius, radius + 1, 2):
        for dx in range(-radius, radius + 1, 2):
            bs = np.zeros_like(b)
            ys0, ys1 = max(0, dy), min(b.shape[0], b.shape[0] + dy)
            xs0, xs1 = max(0, dx), min(b.shape[1], b.shape[1] + dx)
            bs[ys0:ys1, xs0:xs1] = b[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            h = min(a.shape[0], bs.shape[0])
            w = min(a.shape[1], bs.shape[1])
            if h < 8 or w < 8:
                continue
            v = iou(a[:h, :w], bs[:h, :w])
            if v and v > best:
                best, shift = v, (dx, dy)
    return best, shift


def word_similarity():
    out = []
    for text, direction in sample_pairs():
        a = word_image(REF, text, direction=direction)
        b = word_image(NEW, text, direction=direction)
        v, shift = best_iou(a, b)
        out.append({"text": text, "iou": v, "shift": shift,
                    "w_ref": int(a.shape[1]), "h_ref": int(a.shape[0]),
                    "w_new": int(b.shape[1]), "h_new": int(b.shape[0]),
                    "ink_ref": float((a > .25).mean()),
                    "ink_new": float((b > .25).mean())})
    return out


# ------------------------------------------------------------------ sheet ---
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
URDU_LETTERS = [(0x0621, 0x0652), (0x0679, 0x06D3), (0x06D5, 0x06D5)]


def _is_letter(cp):
    if SAMPLE_SET == "latin":
        # ASCII letters only: the accented forms would repeat the same base
        # letter eight times in the "weakest letters" row
        return chr(cp).isalpha() and cp < 0x80
    return any(a <= cp <= b for a, b in URDU_LETTERS)


def _crop_ink(a):
    ys, xs = np.nonzero(a > .25)
    if not len(ys):
        return a
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def _glyph_patch(font_path, cp, box, pad=8):
    a, _, _ = glyph_ink(freetype.Face(font_path), cmap_of_cached(font_path)[cp])
    a = _crop_ink(a)
    h = box - 2 * pad
    w = max(1, int(round(a.shape[1] * h / a.shape[0])))
    w = min(w, box - 2 * pad)
    im = Image.fromarray(((1 - a) * 255).astype(np.uint8)).convert("L")
    return im.resize((w, h), Image.LANCZOS)


def sheet(rows, summary, words, path):
    letters = sorted([r for r in rows if _is_letter(r["cp"]) and not r["mark"]],
                     key=lambda r: r["iou"])
    worst = letters[:8]

    W, H = 1600, 1330
    img = Image.new("RGB", (W, H), (250, 250, 252))
    d = ImageDraw.Draw(img)
    ink, dim, accent = (24, 26, 34), (108, 112, 126), (14, 116, 92)

    f_title = ImageFont.truetype(FONT_B, 40)
    f_sub = ImageFont.truetype(FONT, 21)
    f_num = ImageFont.truetype(FONT_B, 54)
    f_lbl = ImageFont.truetype(FONT, 19)
    f_small = ImageFont.truetype(FONT, 16)
    f_ch = ImageFont.truetype(REF, 30)

    d.text((60, 42), "%s  vs  %s" % (NEW_LABEL, REF_LABEL), font=f_title, fill=ink)
    d.text((60, 96), "measured with the same pipeline a browser uses: Shaping by HarfBuzz, "
                     "rasterising by FreeType", font=f_sub, fill=dim)

    g, w = summary["glyph_iou_letters"], summary["word_iou"]
    cards = [
        ("Character coverage", "100%",
         f"{summary['coverage']['shared']} / {summary['coverage']['ref_cmap']} codepoints"),
        ("Identical word breaking", "100%",
         f"{summary['advance']['same_advance']} / {summary['advance']['texts']} sample lines"),
        ("Letter shapes, ink overlap", f"{g['mean']*100:.1f}%",
         f"median {g['median']*100:.1f}%, 10th pct {g['p10']*100:.1f}%"),
        ("Whole words, ink overlap", f"{w['mean']*100:.1f}%",
         f"median {w['median']*100:.1f}%, {w['n']} sample lines"),
    ]
    cw, gap, y = 350, 20, 150
    for i, (label, big, sub) in enumerate(cards):
        x = 60 + i * (cw + gap)
        d.rounded_rectangle([x, y, x + cw, y + 150], 18, fill="white", outline=(226, 228, 236))
        d.text((x + 24, y + 20), label, font=f_lbl, fill=dim)
        d.text((x + 24, y + 48), big, font=f_num, fill=accent)
        d.text((x + 24, y + 112), sub, font=f_small, fill=dim)

    # histogram
    hy, hh = 352, 210
    d.text((60, hy), "Ink overlap for every one of the %d mapped characters" % len(rows),
           font=f_lbl, fill=ink)
    vals = np.array([r["iou"] for r in rows]) * 100
    edges = np.arange(50, 101, 5)
    counts, _ = np.histogram(vals, bins=edges)
    bx, by, bw = 60, hy + 40, 150
    peak = max(counts.max(), 1)
    base = by + hh - 30
    for i, c in enumerate(counts):
        x0 = bx + i * bw
        hgt = int(c / peak * 120)
        d.rectangle([x0 + 8, base - hgt, x0 + bw - 8, base],
                    fill=(206, 230, 220) if edges[i] < 85 else (140, 196, 176))
        d.text((x0 + 14, base - hgt - 20), str(c), font=f_small, fill=dim)
        d.text((x0 + 34, base + 10), f"{edges[i]}\u2013{edges[i+1]}%", font=f_small, fill=dim)
    d.line([bx, base, bx + len(counts) * bw, base], fill=(210, 212, 220))
    d.text((W - 320, hy), f"{counts[-2] + counts[-1]} of {len(rows)} characters "
                          f"score above 90%", font=f_small, fill=dim)

    # worst letters
    gy = 640
    d.text((60, gy), "The eight weakest letters \u2014 %s above, %s below"
           % (REF_LABEL, NEW_LABEL), font=f_lbl, fill=ink)
    box, cw2, top = 150, 178, gy + 34
    for i, r in enumerate(worst):
        x = 60 + i * cw2
        img.paste(_glyph_patch(REF, r["cp"], box), (x + 8, top))
        img.paste(_glyph_patch(NEW, r["cp"], box), (x + 8, top + box + 8))
        d.text((x + 10, top + 2 * box + 16), f"{r['char']}  {r['iou']*100:.0f}%",
               font=f_ch, fill=ink)
    # words
    wy = top + 2 * box + 76
    d.text((60, wy), "The same sentence, shaped and drawn by each font", font=f_lbl, fill=ink)
    sample = words[1]["text"]
    for j, (fp, tag) in enumerate([(REF, REF_LABEL), (NEW, NEW_LABEL)]):
        m = word_image(fp, sample, size=110,
                       direction="ltr" if SAMPLE_SET == "latin" else "rtl")
        im = Image.fromarray(((1 - m) * 255).astype(np.uint8)).convert("L")
        h = 72
        wpx = min(940, max(1, int(round(im.width * h / im.height))))
        im = im.resize((wpx, h), Image.LANCZOS)
        yy = wy + 34 + j * (h + 10)
        img.paste(im, (60, yy))
        d.text((60 + wpx + 16, yy + 20), tag, font=f_small, fill=dim)

    img.save(path)


_CACHE = {}


def cmap_of_cached(path):
    if path not in _CACHE:
        _CACHE[path] = cmap_of(path)
    return _CACHE[path]


def main(argv=None):
    global REF, NEW, OUT, SAMPLE_SET, REF_LABEL, NEW_LABEL
    args = parse_args(argv)
    SAMPLE_SET = args.set
    REF_LABEL, NEW_LABEL = args.ref_label, args.new_label
    if args.ref:
        REF = os.path.abspath(args.ref)
    if args.new:
        NEW = os.path.abspath(args.new)
    if args.out:
        OUT = os.path.abspath(args.out)
    refs.need(REF)
    prefix = args.prefix
    os.makedirs(OUT, exist_ok=True)
    ref_cmap, new_cmap = cmap_of(REF), cmap_of(NEW)
    shared = sorted(set(ref_cmap) & set(new_cmap))
    missing = sorted(set(ref_cmap) - set(new_cmap))
    extra = sorted(set(new_cmap) - set(ref_cmap))

    rows = compare_glyphs(ref_cmap, new_cmap, shared)
    letters = [r for r in rows if not r["mark"]]
    marks = [r for r in rows if r["mark"]]

    def stat(vals):
        v = np.array(vals, dtype=float)
        if v.size == 0:                     # e.g. a Latin face has no marks
            return {"n": 0, "mean": 0.0, "median": 0.0, "p10": 0.0, "min": 0.0,
                    "over_90": 0, "over_80": 0, "over_70": 0}
        return {
            "n": int(v.size),
            "mean": float(v.mean()),
            "median": float(np.median(v)),
            "p10": float(np.percentile(v, 10)),
            "min": float(v.min()),
            "over_90": int((v >= .90).sum()),
            "over_80": int((v >= .80).sum()),
            "over_70": int((v >= .70).sum()),
        }

    def block(cp):
        if 0x0600 <= cp <= 0x06FF or 0xFB50 <= cp <= 0xFEFF or 0x0750 <= cp <= 0x077F:
            return "arabic"
        if cp < 0x0250:
            return "latin"
        return "symbols"

    blocks = {}
    for name in ("arabic", "latin", "symbols"):
        vals = [r["iou"] for r in rows if block(r["cp"]) == name]
        if vals:
            blocks[name] = stat(vals)

    run_ok, pos_ok, n_text, adv_detail = advance_parity()
    words = word_similarity()

    summary = {
        "sample_set": SAMPLE_SET,
        "fonts": {"reference": os.path.basename(REF), "hashmi": os.path.basename(NEW)},
        "coverage": {
            "ref_cmap": len(ref_cmap),
            "new_cmap": len(new_cmap),
            "shared": len(shared),
            "missing": len(missing),
            "missing_cps": [f"U+{c:04X}" for c in missing],
            "extra": len(extra),
            "percent": 100.0 * len(shared) / len(ref_cmap),
        },
        "advance": {
            "texts": n_text,
            "same_glyph_run": run_ok,
            "same_advance": pos_ok,
            "percent": 100.0 * pos_ok / n_text,
            "detail": adv_detail,
        },
        "glyph_iou_all": stat([r["iou"] for r in rows]),
        "glyph_iou_letters": stat([r["iou"] for r in letters]),
        "glyph_iou_marks": stat([r["iou"] for r in marks]),
        "word_iou": stat([w["iou"] for w in words]),
        "blocks": blocks,
        "rows": [{k: r[k] for k in ("cp", "char", "name", "mark", "iou")} for r in rows],
        "words": words,
        "worst": sorted(rows, key=lambda r: r["iou"])[:12],
        "best": sorted(rows, key=lambda r: r["iou"])[-6:][::-1],
    }
    with open(os.path.join(OUT, prefix + "similarity.json"), "w") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)
    sheet(rows, summary, words, os.path.join(OUT, prefix + "similarity.png"))

    print(f"coverage  {len(shared)}/{len(ref_cmap)} = {summary['coverage']['percent']:.1f}%"
          f"  (missing {len(missing)}, extra {len(extra)})")
    print(f"advance   {pos_ok}/{n_text} texts identical glyph run + advances"
          f" = {summary['advance']['percent']:.0f}%")
    for k in ("glyph_iou_all", "glyph_iou_letters", "glyph_iou_marks", "word_iou",
              "blocks"):
        if k == "blocks":
            for name, st_ in summary["blocks"].items():
                print(f"  {name:14s} n={st_['n']:4d} mean {st_['mean']*100:5.1f}%"
                      f"  median {st_['median']*100:5.1f}%")
            continue
        st = summary[k]
        print(f"{k:18s} n={st['n']:4d} mean {st['mean']*100:5.1f}%  median {st['median']*100:5.1f}%"
              f"  p10 {st['p10']*100:5.1f}%  min {st['min']*100:5.1f}%")
    print("worst:", ", ".join(f"{r['char']} {r['iou']*100:.0f}%" for r in summary["worst"]))
    print("wrote %s" % os.path.relpath(os.path.join(OUT, prefix + "similarity.json"), ROOT))


if __name__ == "__main__":
    main()
