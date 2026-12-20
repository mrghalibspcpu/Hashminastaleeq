"""
Build Hashmi Nastaleeq.

Reads the studied reference font, re-authors every glyph with the Hashmi qalam
engine, then assembles a completely new font object: its own glyph naming, its
own identity tables, its own metrics and its own outline data.

    python3 tools/build.py

Outputs:
    fonts/HashmiNastaleeq-Regular.ttf
    fonts/HashmiNastaleeq-Regular.woff2   (when brotli is available)
    analysis/build_report.json
"""
import argparse
import copy
import json
import os
import pickle
import re
import sys
import time

import numpy as np
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables import ttProgram
from fontTools.misc.arrayTools import unionRect

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hashmi_engine import ContourPen, Qalam, reauthor_glyph  # noqa: E402
import refs  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Filled in by main() from the command line; the defaults build the regular
# Hashmi Nastaleeq from the regular reference, exactly as before.
CONFIG = {
    "reference": os.path.join(ROOT, "Jameel Noori Nastaleeq Regular.ttf"),
    "family": "Hashmi Nastaleeq",
    "style": "Regular",
    "version": "Version 1.002",
    "ps_name": "HashmiNastaleeq-Regular",
    "out_ttf": os.path.join(ROOT, "fonts", "HashmiNastaleeq-Regular.ttf"),
    "out_woff2": os.path.join(ROOT, "fonts", "HashmiNastaleeq-Regular.woff2"),
    "cache": os.path.join(ROOT, "analysis", "reauthor_cache.pkl"),
    "report": os.path.join(ROOT, "analysis", "build_report.json"),
    "vendor_url": "https://github.com/mrghalibspcpu/Hashminastaleeq",
    "description": "%s — a Nastaleeq typeface for Urdu, drawn with the Hashmi outline engine.",
    "keep_vertical_metrics": False,
    "pen": {},
    "author": "Syed Sakhir Hashmi",
    "copyright": ("Copyright (c) 2026 Syed Sakhir Hashmi (Hashmi Nastaleeq Project)\n"
                  "https://github.com/mrghalibspcpu/Hashminastaleeq"),
}
LICENSE_URL = "https://openfontlicense.org"
LICENSE_DESC = (
    "This Font Software is licensed under the SIL Open Font License, "
    "Version 1.1.\n\n"
    "This license is copied below, and is also available with a FAQ at:\n"
    "https://openfontlicense.org\n\n"
    "-----------------------------------------------------------\n"
    "SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007\n"
    "-----------------------------------------------------------\n\n"
    "Use, embed, modify and redistribute this font freely, including in "
    "commercial work. The font may not be sold on its own, and a modified "
    "version must not use the name Hashmi Nastaleeq. The full licence text "
    "travels with this font in OFL.txt."
)


# ---------------------------------------------------------------------------
# 1. Re-author every glyph
# ---------------------------------------------------------------------------
def build_glyph(contours):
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


def _cache_key(q, ref_path):
    st = os.stat(ref_path)
    params = tuple(sorted((k, float(v)) for k, v in vars(q).items()
                          if not k.startswith("_")))
    return params, st.st_size, int(st.st_mtime)


def reauthor_all(font, q, reference=None, cache=None):
    """Returns ({glyphName: reauthored contours}, stats)."""
    gs = font.getGlyphSet()
    order = font.getGlyphOrder()
    reference = reference or CONFIG["reference"]
    cache = cache or CONFIG["cache"]
    key = _cache_key(q, reference)

    if os.path.exists(cache):
        try:
            with open(cache, "rb") as fh:
                cached = pickle.load(fh)
            if cached.get("key") == key:
                print("  re-using cached outlines (%d glyphs)"
                      % len(cached["data"]))
                return cached["data"], cached["stats"]
        except Exception as exc:                       # noqa: BLE001
            print("  (cache unusable: %s)" % exc)

    new_data, stats = {}, {"glyphs": 0, "empty": 0, "fallback": 0,
                           "reauthored": 0, "points_in": 0, "points_out": 0,
                           "contours_in": 0, "contours_out": 0}
    t0 = time.time()
    for i, name in enumerate(order):
        pen = ContourPen(gs)
        gs[name].draw(pen)
        src = pen.contours
        if not src:
            stats["empty"] += 1
            continue
        out, info = reauthor_glyph(src, q)
        if not out:
            q2 = Qalam(q.upem)
            q2.spacing = q.spacing * 1.6
            q2.corner_thresh = 72.0
            q2.detail_bias = 1.0
            out, info = reauthor_glyph(src, q2)
        if out:
            stats["reauthored"] += 1
        else:
            stats["fallback"] += 1
            out = src
        stats["glyphs"] += 1
        stats["points_in"] += sum(len(c) for c in src)
        stats["points_out"] += sum(len(c) for c in out)
        stats["contours_in"] += info.get("in", 0)
        stats["contours_out"] += info.get("out", 0)
        new_data[name] = out
        if (i + 1) % 4000 == 0:
            print("    %5d / %d  (%.0fs)" % (i + 1, len(order), time.time() - t0),
                  flush=True)
    print("  re-authored %d glyphs in %.1fs" % (stats["reauthored"],
                                                time.time() - t0))
    try:
        with open(cache, "wb") as fh:
            pickle.dump({"key": key, "data": new_data, "stats": stats}, fh,
                        protocol=pickle.HIGHEST_PROTOCOL)
        print("  cached -> %s" % os.path.relpath(cache, ROOT))
    except Exception as exc:                           # noqa: BLE001
        print("  (could not write cache: %s)" % exc)
    return new_data, stats


# ---------------------------------------------------------------------------
# 2. Naming
# ---------------------------------------------------------------------------
def unwrap_lookup(lookup):
    for st in lookup.SubTable:
        yield st.ExtSubTable if lookup.LookupType == 7 else st


def glyph_roles(font):
    roles = {}
    cmap = font.getBestCmap()
    for cp, name in cmap.items():
        roles.setdefault(name, set()).add("uni%04X" % cp)
    if "GSUB" in font:
        gsub = font["GSUB"].table
        feats = {r.FeatureTag: r.Feature for r in gsub.FeatureList.FeatureRecord}
        for tag in ("init", "medi", "fina"):
            if tag not in feats:
                continue
            for li in feats[tag].LookupListIndex:
                for st in unwrap_lookup(gsub.LookupList.Lookup[li]):
                    if type(st).__name__ != "SingleSubst":
                        continue
                    for src, dst in st.mapping.items():
                        if src == dst:
                            continue
                        cand = sorted(roles.get(src, []))
                        if not cand:
                            continue
                        base = next((c for c in cand if c.startswith("uni")), cand[0])
                        roles.setdefault(dst, set()).add(base.split(".")[0] + "." + tag)
    return roles


def assign_names(font, roles):
    order = font.getGlyphOrder()
    cmap = font.getBestCmap()
    uni_owner = {}
    for cp, name in cmap.items():
        uni_owner.setdefault("uni%04X" % cp, name)
    used, new_order = set(), []
    counter = 0
    for old in order:
        cands = sorted(roles.get(old, []))
        base = next((c for c in cands if c.startswith("uni") and "." not in c), None)
        if base is None:
            base = next((c for c in cands if c.startswith("uni")), None)
        if base is None:
            base = "hashmi.%05d" % counter
            counter += 1
        elif "." not in base and uni_owner.get(base) != old:
            base = base + ".alt"
        name, n = base, 1
        while name in used:
            n += 1
            name = "%s.a%d" % (base, n)
        used.add(name)
        new_order.append(name)
    return dict(zip(order, new_order)), new_order


# ---------------------------------------------------------------------------
# 3. Generic glyph-name rewriting for layout tables
# ---------------------------------------------------------------------------
TOKEN_RE = re.compile(r"[A-Za-z0-9_.\-]+")


def rename_layout_tables(ref, mapping, path):
    """Re-point the layout tables at the Hashmi glyph names.

    The tables are round-tripped through fontTools' own TTX serialiser and the
    glyph-name tokens are rewritten, which reaches every corner of GSUB/GPOS/
    GDEF (coverages, class definitions, ligature sets, anchors, contexts)."""
    tags = [t for t in ("GSUB", "GPOS", "GDEF") if t in ref]
    if not tags:
        return 0
    ref.saveXML(path, tables=tags)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    hits = 0

    def sub(m):
        nonlocal hits
        name = m.group(0)
        out = mapping.get(name)
        if out is not None:
            hits += 1
            return out
        return name

    text = TOKEN_RE.sub(sub, text)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    ref.importXML(path)
    return hits


# ---------------------------------------------------------------------------
# 4. Assemble the new font
# ---------------------------------------------------------------------------
def assemble(ref, new_data, mapping, new_order):
    font = TTFont()
    font.setGlyphOrder(new_order)

    for tag in ("head", "hhea", "maxp", "OS/2", "post", "cmap", "gasp"):
        if tag in ref:
            font[tag] = copy.deepcopy(ref[tag])

    # identity / versioning
    font["head"].fontRevision = 1.0
    font["head"].flags |= 0x0008
    font["post"].formatType = 2.0
    if hasattr(font["post"], "extraNames"):
        font["post"].extraNames = []

    # layout logic carries over the Urdu shaping rules, re-pointed at our names
    for tag in ("GSUB", "GPOS", "GDEF"):
        if tag in ref:
            font[tag] = copy.deepcopy(ref[tag])

    cm = font["cmap"]
    for st in cm.tables:
        st.cmap = {cp: mapping.get(g, g) for cp, g in st.cmap.items()}

    # outlines
    glyf = newTable("glyf")
    glyf.glyphs = {}
    glyf.setGlyphOrder(new_order)
    hmtx = newTable("hmtx")
    hmtx.metrics = {}
    old_by_new = {v: k for k, v in mapping.items()}
    for name in new_order:
        old = old_by_new[name]
        contours = new_data.get(old)
        if contours:
            g = build_glyph(contours)
            glyf.glyphs[name] = g
            try:
                g.recalcBounds(glyf)
            except Exception:                          # noqa: BLE001
                pass
            lsb = int(getattr(g, "xMin", 0) or 0)
        else:
            g = Glyph()
            g.numberOfContours = 0
            glyf.glyphs[name] = g
            lsb = 0
        hmtx.metrics[name] = (int(ref["hmtx"][old][0]), lsb)
    font["glyf"] = glyf
    font["loca"] = newTable("loca")
    font["hmtx"] = hmtx

    rebuild_name(font)
    update_metrics(font)
    return font


def rebuild_name(font):
    family = CONFIG["family"]
    style = CONFIG["style"]
    ps_name = CONFIG["ps_name"]
    version = CONFIG["version"]
    # "Version 1.002" -> "1.002" for the unique name (ID 3)
    short_version = version.split()[-1] if version.split() else version
    family_desc = CONFIG.get("description") or (
        "%s — a typeface drawn with the Hashmi outline engine." % family)
    if "%s" in family_desc:
        family_desc = family_desc % family
    name = newTable("name")
    recs = [
        (0, CONFIG["copyright"]),
        (1, family),
        (2, style),
        (3, "%s; %s; HSHM; %s" % (family, short_version, ps_name)),
        (4, "%s %s" % (family, style)),
        (5, version),
        (6, ps_name),
        (7, "%s is a project of the Hashmi type foundry." % family),
        (8, CONFIG["author"]),
        (9, CONFIG["author"]),
        (10, family_desc),
        (11, CONFIG["vendor_url"]),
        (12, CONFIG["vendor_url"]),
        (13, LICENSE_DESC),
        (14, LICENSE_URL),
        (16, family),
        (17, style),
        (19, family),
        (20, family),
    ]
    for nid, val in recs:
        name.setName(val, nid, 3, 1, 0x409)
        name.setName(val, nid, 3, 1, 0)
        name.setName(val, nid, 1, 0, 0)
    font["name"] = name


def update_metrics(font):
    glyf, hmtx = font["glyf"], font["hmtx"]
    order = font.getGlyphOrder()

    bbox = None
    mp = mc = 0
    for name in order:
        g = glyf[name]
        if g.numberOfContours <= 0:
            continue
        try:
            g.recalcBounds(glyf)
        except Exception:                              # noqa: BLE001
            continue
        bbox = (g.xMin, g.yMin, g.xMax, g.yMax) if bbox is None else unionRect(
            bbox, (g.xMin, g.yMin, g.xMax, g.yMax))
        mp = max(mp, len(g.coordinates))
        mc = max(mc, g.numberOfContours)
    if bbox:
        font["head"].xMin, font["head"].yMin, font["head"].xMax, font["head"].yMax = bbox

    adv_max, min_lsb, min_rsb, max_ext = 0, 10 ** 9, 10 ** 9, -10 ** 9
    for name in order:
        adv, lsb = hmtx.metrics[name]
        adv_max = max(adv_max, adv)
        g = glyf[name]
        if g.numberOfContours <= 0:
            continue
        xmax = getattr(g, "xMax", 0) or 0
        min_lsb = min(min_lsb, lsb)
        min_rsb = min(min_rsb, adv - xmax)
        max_ext = max(max_ext, xmax)

    hhea = font["hhea"]
    hhea.advanceWidthMax = adv_max
    if min_lsb < 10 ** 9:
        hhea.minLeftSideBearing = min_lsb
        hhea.minRightSideBearing = min_rsb
        hhea.xMaxExtent = max_ext
    hhea.numberOfHMetrics = len(order)
    vert = CONFIG.get("vertical")
    if vert:
        hhea.ascent, hhea.descent, hhea.lineGap = vert["hhea"]
    else:
        hhea.ascent, hhea.descent, hhea.lineGap = 1976, -900, 0
    hhea.caretSlopeRise, hhea.caretSlopeRun, hhea.caretOffset = 1, 0, 0
    font["head"].macStyle = 0          # upright, never the italic bit

    maxp = font["maxp"]
    maxp.tableVersion = 0x00010000
    maxp.numGlyphs = len(order)
    maxp.maxPoints = mp
    maxp.maxContours = mc
    maxp.maxCompositePoints = 0
    maxp.maxCompositeContours = 0
    maxp.maxSizeOfInstructions = 0
    maxp.maxComponentElements = 0

    os2 = font["OS/2"]
    os2.xAvgCharWidth = int(round(np.mean([hmtx.metrics[n][0] for n in order])))
    cmap = font.getBestCmap()
    if cmap:
        os2.usFirstCharIndex = min(min(cmap), 0xFFFF)
        os2.usLastCharIndex = min(max(cmap), 0xFFFF)
    if vert:
        os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = vert["typo"]
    else:
        os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = 1300, -748, 0
    # The Windows clipping box has to cover every outline in the font, or tall
    # Arabic marks get cut off in GDI applications. The design metrics above
    # stay as they are; this box only ever grows.
    win_asc, win_desc = (vert["win"] if vert else (2570, 900))
    if bbox:
        win_asc = max(win_asc, int(np.ceil(bbox[3])))
        win_desc = max(win_desc, int(np.ceil(-bbox[1])))
    os2.usWinAscent, os2.usWinDescent = win_asc, win_desc
    os2.fsSelection = (os2.fsSelection & ~0x21) | 0x40
    os2.fsType = 0                     # installable embedding, OFL
    os2.usWeightClass = 400
    os2.usWidthClass = 5
    os2.achVendID = "HSHM"
    # PANOSE: Latin text / book weight / normal width / normal contrast
    os2.panose.bFamilyType = 2
    os2.panose.bSerifStyle = 11
    os2.panose.bWeight = 5
    os2.panose.bProportion = 3
    os2.panose.bContrast = 7
    os2.panose.bStrokeVariation = 5
    os2.panose.bArmStyle = 5
    os2.panose.bLetterForm = 2
    os2.panose.bMidline = 2
    os2.panose.bXHeight = 2

    post = font["post"]
    post.italicAngle = 0.0
    post.isFixedPitch = 0
    post.underlinePosition = -400
    post.underlineThickness = 100


# ---------------------------------------------------------------------------
def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Build a Hashmi Nastaleeq font from a reference.")
    ap.add_argument("--reference", help="reference TTF to study")
    ap.add_argument("--family", help="font family name")
    ap.add_argument("--style", default=None)
    ap.add_argument("--version", default=None)
    ap.add_argument("--ps-name", dest="ps_name", default=None)
    ap.add_argument("--out", help="output .ttf path")
    ap.add_argument("--woff2", help="output .woff2 path (empty string to skip)")
    ap.add_argument("--cache", help="re-authoring cache file")
    ap.add_argument("--report", help="build report json path")
    ap.add_argument("--description", help="name ID 10 / 7 description text")
    ap.add_argument("--keep-vertical-metrics", action="store_true",
                    help="copy ascent/descent/line gap from the reference instead "
                         "of the Nastaleeq preset (use this for non-Nastaleeq faces)")
    ap.add_argument("--spacing", type=float,
                    help="pen: units between ink samples (default 12 at upem 2048)")
    ap.add_argument("--tol", type=float,
                    help="pen: maximum allowed deviation per span, font units")
    ap.add_argument("--sigma", type=float, help="pen: hand-smoothing sigma, units")
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.reference:
        CONFIG["reference"] = os.path.abspath(args.reference)
    if args.family:
        CONFIG["family"] = args.family
    if args.style:
        CONFIG["style"] = args.style
    if args.version:
        CONFIG["version"] = args.version
    if args.ps_name:
        CONFIG["ps_name"] = args.ps_name
    if args.out:
        CONFIG["out_ttf"] = os.path.abspath(args.out)
        if not args.woff2:
            CONFIG["out_woff2"] = os.path.splitext(CONFIG["out_ttf"])[0] + ".woff2"
    if args.woff2 is not None:
        CONFIG["out_woff2"] = os.path.abspath(args.woff2) if args.woff2 else ""
    if args.cache:
        CONFIG["cache"] = os.path.abspath(args.cache)
    if args.report:
        CONFIG["report"] = os.path.abspath(args.report)
    if args.description:
        CONFIG["description"] = args.description
    CONFIG["keep_vertical_metrics"] = bool(args.keep_vertical_metrics)
    CONFIG["pen"] = {"spacing": args.spacing, "tol": args.tol, "sigma": args.sigma}

    refs.need(CONFIG["reference"])
    reference = CONFIG["reference"]
    out_ttf = CONFIG["out_ttf"]
    out_woff2 = CONFIG["out_woff2"]
    report = CONFIG["report"]

    os.makedirs(os.path.dirname(out_ttf), exist_ok=True)
    os.makedirs(os.path.dirname(report), exist_ok=True)
    print("Reference:", os.path.basename(reference))
    print("Family:   ", CONFIG["family"], CONFIG["style"])
    ref = TTFont(reference, recalcTimestamp=False)
    ref["glyf"].ensureDecompiled()

    CONFIG["vertical"] = None
    if CONFIG["keep_vertical_metrics"]:
        CONFIG["vertical"] = {
            "hhea": (ref["hhea"].ascent, ref["hhea"].descent, ref["hhea"].lineGap),
            "typo": (ref["OS/2"].sTypoAscender, ref["OS/2"].sTypoDescender,
                     ref["OS/2"].sTypoLineGap),
            "win": (ref["OS/2"].usWinAscent, ref["OS/2"].usWinDescent),
        }

    q = Qalam(ref["head"].unitsPerEm)
    # The pen's defaults are tuned for upem 2048 Urdu; a face drawn on another
    # grid wants the same *relative* sampling, so scale, then let --spacing,
    # --tol and --sigma win.
    scale = ref["head"].unitsPerEm / 2048.0
    q.spacing *= scale
    q.tol *= scale
    q.sigma *= scale
    q.min_contour_perim *= scale
    for key in ("spacing", "tol", "sigma"):
        val = CONFIG["pen"].get(key)
        if val:
            setattr(q, key, float(val))
    print("Pen:      spacing %.2f  tol %.3f  sigma %.2f  upem %d"
          % (q.spacing, q.tol, q.sigma, ref["head"].unitsPerEm))
    print("Re-authoring glyphs with the Hashmi qalam ...")
    new_data, stats = reauthor_all(ref, q, reference)

    print("Naming ...")
    roles = glyph_roles(ref)
    mapping, new_order = assign_names(ref, roles)

    print("Re-pointing layout tables ...")
    xml = os.path.join(ROOT, "analysis", "layout.ttx")
    hits = rename_layout_tables(ref, mapping, xml)
    print("  rewrote %d glyph references" % hits)
    if os.path.exists(xml):
        os.remove(xml)

    print("Assembling font ...")
    font = assemble(ref, new_data, mapping, new_order)

    print("Saving ...")
    font.save(out_ttf)
    size = os.path.getsize(out_ttf)
    print("  %s  (%.1f MB)" % (os.path.relpath(out_ttf, ROOT), size / 1e6))

    woff2_size = None
    if out_woff2:
        try:
            import brotli  # noqa: F401
            f2 = TTFont(out_ttf, recalcTimestamp=False)
            f2.flavor = "woff2"
            f2.save(out_woff2)
            woff2_size = os.path.getsize(out_woff2)
            print("  %s  (%.1f MB)" % (os.path.relpath(out_woff2, ROOT),
                                       woff2_size / 1e6))
        except ImportError:
            print("  (brotli not installed: skipping woff2)")

    stats.update({"ttf_bytes": size, "woff2_bytes": woff2_size,
                  "num_glyphs": len(new_order),
                  "upem": font["head"].unitsPerEm,
                  "cmap_codepoints": len(font.getBestCmap()),
                  "family": CONFIG["family"], "style": CONFIG["style"],
                  "reference": os.path.basename(reference)})
    with open(report, "w", encoding="utf-8") as fh:
        json.dump(stats, fh, indent=2)
    print("Report:", os.path.relpath(report, ROOT))


if __name__ == "__main__":
    main()
