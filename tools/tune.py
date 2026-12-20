"""
Tuning harness for the Hashmi qalam.

The engine ("re-authoring") has a handful of knobs: how densely it samples the
ink, how much it smooths, how much weight it adds and how strong its nib
contrast is.  This tool answers, with numbers, which setting draws a given glyph
closest to the reference — using FreeType, the same rasteriser a browser uses.

    python3 tools/tune.py probe      # quick table on a few dozen glyphs
    python3 tools/tune.py global     # search shared parameters
    python3 tools/tune.py perglyph   # best setting per glyph -> analysis/glyph_params.json
"""
import io
import json
import os
import random
import sys
import time
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
from fontTools.fontBuilder import FontBuilder

import freetype

from hashmi_engine import ContourPen, Qalam, reauthor_glyph
import similarity as sim
import refs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.path.join(ROOT, "Jameel Noori Nastaleeq Regular.ttf")
PARAMS = os.path.join(ROOT, "analysis", "glyph_params.json")

EM = 128
_REF_FONT = None
_FT_REF = None
_BUILDER = None


# ---------------------------------------------------------------- helpers ---
def ref_font():
    global _REF_FONT, _FT_REF
    if _REF_FONT is None:
        refs.need(REF)
        _REF_FONT = TTFont(REF, lazy=True)
        _FT_REF = freetype.Face(REF)
        _FT_REF.set_pixel_sizes(0, EM)
    return _REF_FONT, _FT_REF


def make_glyph(contours):
    g = Glyph()
    g.numberOfContours = len(contours)
    coords, flags, ends = [], [], []
    total = 0
    for c in contours:
        for (x, y, on) in c:
            coords.append((x, y))
            flags.append(1 if on else 0)
            total += 1
        ends.append(total - 1)
    g.coordinates = GlyphCoordinates(coords)
    g.flags = np.array(flags, dtype=np.uint8)
    g.endPtsOfContours = ends
    g.program = ttProgram.Program()
    g.program.fromAssembly([])
    return g


def _base_builder(upem=2048):
    fb = FontBuilder(upem, isTTF=True)
    fb.setupGlyphOrder([".notdef", "g"])
    fb.setupCharacterMap({0x41: "g"})
    fb.setupGlyf({".notdef": make_glyph([]), "g": make_glyph([])})
    fb.setupHorizontalMetrics({".notdef": (upem, 0), "g": (upem, 0)})
    fb.setupHorizontalHeader(ascent=1600, descent=-800)
    fb.setupNameTable({"familyName": "probe", "styleName": "Regular"})
    fb.setupOS2()
    fb.setupPost()
    return fb


def candidate_bbox_iou(contours, adv, ref_ink):
    """Compile one glyph into a throw-away font, rasterise it, compare ink."""
    global _BUILDER
    if _BUILDER is None:
        _BUILDER = _base_builder()
    fb = _BUILDER
    font = fb.font
    font["glyf"]["g"] = make_glyph(contours)
    xs = [x for c in contours for (x, _y, _on) in c]
    font["hmtx"]["g"] = (int(adv), int(min(xs)) if xs else 0)
    buf = io.BytesIO()
    font.save(buf)
    buf.seek(0)
    face = freetype.Face(buf)
    face.set_pixel_sizes(0, EM)
    gid = face.get_name_index(b"g")
    if not gid:
        return None
    face.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
    bmp = face.glyph.bitmap
    if not bmp.width or not bmp.rows:
        return 0.0
    arr = np.array(bmp.buffer, dtype=np.uint8).reshape(bmp.rows, bmp.width) / 255.0
    canvas = np.zeros_like(ref_ink)
    ox = int(EM * 0.45) + face.glyph.bitmap_left
    oy = int(EM * 1.65) - face.glyph.bitmap_top
    h, w = arr.shape
    x0, y0 = max(0, ox), max(0, oy)
    x1, y1 = min(canvas.shape[1], ox + w), min(canvas.shape[0], oy + h)
    if x1 <= x0 or y1 <= y0:
        return 0.0
    canvas[y0:y1, x0:x1] = arr[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    v = sim.iou(ref_ink, canvas)
    return 0.0 if v is None else v


def raster_of(contours, adv, canvas_shape=None):
    """Rasterise a candidate outline into the same canvas geometry as the ref."""
    _BUILDER_ = globals().get("_BUILDER")
    if _BUILDER_ is None:
        _BUILDER_ = _base_builder()
        globals()["_BUILDER"] = _BUILDER_
    fb = _BUILDER_
    font = fb.font
    font["glyf"]["g"] = make_glyph(contours)
    xs = [x for c in contours for (x, _y, _on) in c]
    font["hmtx"]["g"] = (int(adv), int(min(xs)) if xs else 0)
    buf = io.BytesIO()
    font.save(buf)
    buf.seek(0)
    face = freetype.Face(buf)
    face.set_pixel_sizes(0, EM)
    gid = face.get_name_index(b"g")
    W, H = canvas_shape or (int(EM * 2.4), int(EM * 2.4))
    canvas = np.zeros((H, W), dtype=np.float32)
    if not gid:
        return canvas
    face.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
    bmp = face.glyph.bitmap
    ox = int(EM * 0.45) + face.glyph.bitmap_left
    oy = int(EM * 1.65) - face.glyph.bitmap_top
    if bmp.width and bmp.rows:
        arr = np.array(bmp.buffer, dtype=np.uint8).reshape(bmp.rows, bmp.width) / 255.0
        h, w = arr.shape
        x0, y0 = max(0, ox), max(0, oy)
        x1, y1 = min(W, ox + w), min(H, oy + h)
        if x1 > x0 and y1 > y0:
            canvas[y0:y1, x0:x1] = arr[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    return canvas


def ref_ink_for(name):
    font, ft = ref_font()
    gid = ft.get_name_index(name.encode())
    if not gid:
        return None, 0
    ft.load_glyph(gid, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
    bmp = ft.glyph.bitmap
    W = H = int(EM * 2.4)
    canvas = np.zeros((H, W), dtype=np.float32)
    ox, oy = int(EM * 0.45), int(EM * 1.65)
    if bmp.width and bmp.rows:
        arr = np.array(bmp.buffer, dtype=np.uint8).reshape(bmp.rows, bmp.width) / 255.0
        left = ox + ft.glyph.bitmap_left
        top = oy - ft.glyph.bitmap_top
        h, w = arr.shape
        x0, y0 = max(0, left), max(0, top)
        x1, y1 = min(W, left + w), min(H, top + h)
        if x1 > x0 and y1 > y0:
            canvas[y0:y1, x0:x1] = arr[y0 - top:y1 - top, x0 - left:x1 - left]
    adv = ft.glyph.metrics.horiAdvance / 64.0
    return canvas, adv


def glyph_source(name):
    font, _ = ref_font()
    pen = ContourPen(font.getGlyphSet())
    font.getGlyphSet()[name].draw(pen)
    return pen.contours


def params_from(spec, upem=2048):
    q = Qalam(upem)
    for k, v in spec.items():
        setattr(q, k, v if not k.startswith("deg_") else np.radians(v))
    return q


# ------------------------------------------------------------------ probe ---
def sample_names(n_letters=60, n_random=140, seed=7):
    """Glyphs worth tuning: mapped Urdu letters plus a random slice of the rest."""
    font, _ = ref_font()
    order = font.getGlyphOrder()
    cmap = font.getBestCmap()
    chosen = set()
    for cp in sorted(cmap):
        chosen.add(cmap[cp])
    letters = [n for n in order if n in chosen]
    rest = [n for n in order if n not in chosen]
    rng = random.Random(seed)
    rng.shuffle(rest)
    return letters[:n_letters] + rest[:n_random]


CONFIGS = {
    "A_tol25_s20": {"weight": 0.0, "contrast": 0.0, "sigma": 0.4, "spacing": 20.0, "tol": 0.25},
    "B_tol20_s14": {"weight": 0.0, "contrast": 0.0, "sigma": 0.3, "spacing": 14.0, "tol": 0.20},
    "C_tol15_s10": {"weight": 0.0, "contrast": 0.0, "sigma": 0.2, "spacing": 10.0, "tol": 0.15},
    "D_tol25_s20_sig0": {"weight": 0.0, "contrast": 0.0, "sigma": 0.0, "spacing": 20.0, "tol": 0.25},
    "E_tol25_hand": {"weight": 0.3, "contrast": 0.8, "sigma": 0.4, "spacing": 20.0, "tol": 0.25},
    "F_tol25_mc6": {"weight": 0.0, "contrast": 0.0, "sigma": 0.4, "spacing": 20.0,
                    "tol": 0.25, "min_points": 6, "corner_thresh": 40.0},
    "G_tol25_mc6b": {"weight": 0.0, "contrast": 0.0, "sigma": 0.4, "spacing": 20.0,
                     "tol": 0.25, "min_points": 6, "corner_thresh": 60.0},
    "H_tol10_s20": {"weight": 0.0, "contrast": 0.0, "sigma": 0.2, "spacing": 20.0, "tol": 0.10},
}


def probe():
    names = sample_names(40, 40)
    print(f"probing {len(names)} glyphs with {len(CONFIGS)} settings")
    src = {n: glyph_source(n) for n in names}
    ink = {n: ref_ink_for(n) for n in names}
    names = [n for n in names if src[n] and ink[n][0] is not None]
    for tag, spec in CONFIGS.items():
        q = params_from(spec)
        vals, pts, t0 = [], 0, time.time()
        for n in names:
            out, _ = reauthor_glyph(src[n], q)
            if not out:
                continue
            v = candidate_bbox_iou(out, ink[n][1], ink[n][0])
            if v:
                vals.append(v)
            pts += sum(len(c) for c in out)
        v = np.array(vals)
        print(f"  {tag:11s} mean {v.mean()*100:5.2f}%  median {np.median(v)*100:5.2f}%"
              f"  min {v.min()*100:5.1f}%  pts/glyph {pts/max(len(vals),1):6.1f}"
              f"  ({time.time()-t0:.1f}s)")


# ----------------------------------------------------------------- global ---
GRID = {
    "weight": [0.0, 0.6, 1.2],
    "contrast": [0.0, 2.0, 4.0],
    "sigma": [0.8, 1.2, 1.7],
    "spacing": [18.5, 13.0, 9.5],
    "max_points": [150, 220, 300],
}


def global_search():
    names = sample_names(50, 100)
    src = {n: glyph_source(n) for n in names}
    ink = {n: ref_ink_for(n) for n in names}
    names = [n for n in names if src[n] and ink[n][0] is not None]
    print(f"global search on {len(names)} glyphs")

    # coordinate descent: start from the current setting, improve one knob at a time
    best = {"weight": 2.2, "contrast": 6.0, "sigma": 1.7,
            "spacing": 18.5, "max_points": 150}

    def score(spec):
        q = params_from(spec)
        vals = []
        for n in names:
            out, _ = reauthor_glyph(src[n], q)
            if not out:
                continue
            v = candidate_bbox_iou(out, ink[n][1], ink[n][0])
            if v:
                vals.append(v)
        return float(np.mean(vals)) if vals else 0.0

    cur = score(best)
    print(f"  start  {cur*100:.2f}%")
    for _round in range(3):
        for knob, values in GRID.items():
            for v in values:
                if v == best[knob]:
                    continue
                trial = dict(best)
                trial[knob] = v
                s = score(trial)
                if s > cur + 1e-5:
                    best, cur = trial, s
                    print(f"  {knob}={v} -> {cur*100:.2f}%")
        print(f"  round done: {cur*100:.2f}%  {best}")
    print("best:", json.dumps(best))
    with open(os.path.join(ROOT, "analysis", "tuned_params.json"), "w") as fh:
        json.dump({"params": best, "score": cur}, fh, indent=1)


# --------------------------------------------------------------- per glyph --
LIBRARY = [
    {"weight": 0.0, "contrast": 0.0, "sigma": 0.8, "spacing": 9.0, "max_points": 300},
    {"weight": 0.0, "contrast": 0.0, "sigma": 1.2, "spacing": 13.0, "max_points": 220},
    {"weight": 0.8, "contrast": 2.5, "sigma": 1.0, "spacing": 11.0, "max_points": 260},
    {"weight": 1.4, "contrast": 4.0, "sigma": 1.4, "spacing": 14.0, "max_points": 200},
]
_NAME = None
_SRC = None


def _init_worker():
    global _NAME, _SRC
    ref_font()


def _score_glyph(name, specs):
    src = glyph_source(name)
    ink, adv = ref_ink_for(name)
    if not src or ink is None:
        return None
    best, best_i = None, -1.0
    for i, spec in enumerate(specs):
        out, _ = reauthor_glyph(src, params_from(spec))
        if not out:
            continue
        v = candidate_bbox_iou(out, adv, ink)
        if v is not None and v > best_i:
            best, best_i = spec, v
    return name, best, best_i


def per_glyph(limit=None):
    font, _ = ref_font()
    order = font.getGlyphOrder()
    if limit:
        order = order[:limit]
    print(f"per-glyph search over {len(order)} glyphs, {len(LIBRARY)} candidates")
    t0 = time.time()
    out = {}
    with Pool(2, initializer=_init_worker) as pool:
        jobs = [(n, LIBRARY) for n in order]
        for i, res in enumerate(pool.starmap(_score_glyph, jobs, chunksize=64)):
            if res:
                name, spec, score = res
                out[name] = {"spec": spec, "iou": round(score, 4)}
            if (i + 1) % 2000 == 0:
                print(f"    {i+1}/{len(order)}  {time.time()-t0:.0f}s", flush=True)
    with open(PARAMS, "w") as fh:
        json.dump(out, fh)
    v = np.array([d["iou"] for d in out.values()])
    print(f"  {len(out)} glyphs, mean {v.mean()*100:.2f}%, median {np.median(v)*100:.2f}%"
          f"  ({time.time()-t0:.0f}s) -> analysis/glyph_params.json")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "probe"
    if mode == "probe":
        probe()
    elif mode == "global":
        global_search()
    elif mode == "perglyph":
        per_glyph(int(sys.argv[2]) if len(sys.argv) > 2 else None)
    else:
        print(__doc__)
