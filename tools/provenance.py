"""Provenance report: how our fonts differ from the references they track.

Prints, for each font we ship, the numbers that show the files are our own
work rather than repackaged copies — point and contour counts, the tables each
file actually contains, and how many outlines are *byte-identical* to the
reference (the answer should be zero).

    python3 tools/provenance.py
    python3 tools/provenance.py --json analysis/provenance.json
"""
import argparse
import hashlib
import json
import os
import tempfile
import zipfile

from fontTools.ttLib import TTFont

import refs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FONTS = [
    ("Hashmi Nastaleeq", "Jameel Noori Nastaleeq Regular.ttf",
     "fonts/HashmiNastaleeq-Regular.ttf"),
    ("Hashmi Nastaleeq Kasheeda", "Jameel-Noori-Nastaleeq-Kasheeda.ttf",
     "fonts/HashmiNastaleeqKasheeda-Regular.ttf"),
    ("Hashmi Qalmi Arabic", "Al Qalam Quran Majeed Web.ttf",
     "fonts/HashmiQalmiArabic-Regular.ttf"),
    # The Helvetica reference travels inside the zip that was uploaded for the
    # Latin build, so nothing extra is committed; `<zip>#<member>` unpacks it to
    # a temporary file for the measurement.
    ("Hashmi Grotesk", "helvetica-sans-serif-font.zip#Helvetica-BF6a1d3eb74f83d.ttf",
     "fonts/HashmiGrotesk-Regular.ttf"),
]

IGNORED_TABLES = {"GlyphOrder"}


def resolve(path):
    """Return a real file for `path`, unpacking `<zip>#<member>` if needed."""
    if "#" not in path:
        return os.path.join(ROOT, path)
    archive, member = path.split("#", 1)
    archive = refs.need(os.path.join(ROOT, archive))
    tmp = os.path.join(tempfile.gettempdir(), "hashmi-ref-" + os.path.basename(member))
    if not os.path.exists(tmp):
        with zipfile.ZipFile(archive) as zf:
            names = [n for n in zf.namelist() if n.endswith(".ttf")]
            pick = member if member in zf.namelist() else (names[0] if names else None)
            if pick is None:
                raise SystemExit("no .ttf inside %s" % archive)
            with open(tmp, "wb") as fh:
                fh.write(zf.read(pick))
    return tmp


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def outline_signature(glyf, name):
    g = glyf[name]
    if g.isComposite():
        return ("composite", tuple((c.glyphName, c.x, c.y) for c in g.components))
    if g.numberOfContours == 0:
        return ("empty",)
    coords, end_pts, flags = g.getCoordinates(glyf)
    return (tuple(map(tuple, coords)), tuple(end_pts), tuple(flags))


def stats(path):
    font = TTFont(path, lazy=False)
    glyf = font["glyf"]
    order = font.getGlyphOrder()
    points = contours = 0
    for name in order:
        g = glyf[name]
        if g.numberOfContours > 0:
            points += len(g.coordinates)
            contours += g.numberOfContours
    return {
        "path": path,
        "bytes": os.path.getsize(path),
        "sha256": sha256(path),
        "glyphs": len(order),
        "cmap": len(font.getBestCmap()),
        "points": points,
        "contours": contours,
        "tables": sorted(set(font.keys()) - IGNORED_TABLES),
        "upem": font["head"].unitsPerEm,
        "font": font,
    }


def compare(ref_stats, new_stats):
    ref, new = ref_stats["font"], new_stats["font"]
    rc, nc = ref.getBestCmap(), new.getBestCmap()
    shared = sorted(set(rc) & set(nc))
    ref_glyf, new_glyf = ref["glyf"], new["glyf"]

    identical = identical_drawn = drawn = same_advance = 0
    for cp in shared:
        ref_sig = outline_signature(ref_glyf, rc[cp])
        new_sig = outline_signature(new_glyf, nc[cp])
        is_drawn = ref_sig[0] != "empty"
        drawn += int(is_drawn)
        if ref_sig == new_sig:
            identical += 1
            identical_drawn += int(is_drawn)
        if ref["hmtx"][rc[cp]][0] == new["hmtx"][nc[cp]][0]:
            same_advance += 1

    ref_names = set(ref.getGlyphOrder())
    new_names = set(new.getGlyphOrder())
    return {
        "shared_codepoints": len(shared),
        "drawn_glyphs": drawn,
        "identical_outlines": identical,
        "identical_drawn_outlines": identical_drawn,
        "same_advance": same_advance,
        "shared_glyph_names": len(ref_names & new_names),
        "only_in_reference_tables": sorted(set(ref.keys()) - set(new.keys())),
        "only_in_ours_tables": sorted(set(new.keys()) - set(ref.keys())),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json")
    args = ap.parse_args()

    out = []
    for name, ref_rel, new_rel in FONTS:
        print("=" * 78)
        print(name)
        print("  reference:", ref_rel)
        print("  ours:     ", new_rel)
        ref = stats(refs.need(resolve(ref_rel)))
        new = stats(os.path.join(ROOT, new_rel))
        diff = compare(ref, new)

        print("  %-22s %14s %14s" % ("", "reference", "ours"))
        for key, label in (("bytes", "file size (bytes)"), ("glyphs", "glyphs"),
                           ("cmap", "mapped characters"), ("points", "outline points"),
                           ("contours", "contours")):
            print("  %-22s %14s %14s" % (label, format(ref[key], ","),
                                         format(new[key], ",")))
        print("  %-22s %14s %14s" % ("sha256 (first 16)", ref["sha256"][:16],
                                     new["sha256"][:16]))
        print("  %-22s %14s %14s" % ("tables", len(ref["tables"]), len(new["tables"])))
        print("  drawn outlines byte-identical to the reference: %d of %d"
              % (diff["identical_drawn_outlines"], diff["drawn_glyphs"]))
        print("  blank glyphs identical (space, ZWJ, bidi marks — no outline): %d of %d"
              % (diff["identical_outlines"] - diff["identical_drawn_outlines"],
                 diff["shared_codepoints"] - diff["drawn_glyphs"]))
        print("  advance widths equal: %d of %d"
              % (diff["same_advance"], diff["shared_codepoints"]))
        print("  glyph names shared with the reference: %d" % diff["shared_glyph_names"])
        if diff["only_in_reference_tables"]:
            print("  tables we drop:", ", ".join(diff["only_in_reference_tables"]))
        if diff["only_in_ours_tables"]:
            print("  tables we add:", ", ".join(diff["only_in_ours_tables"]))

        out.append({
            "name": name,
            "reference": ref_rel,
            "ours": new_rel,
            "reference_stats": {k: v for k, v in ref.items() if k != "font"},
            "our_stats": {k: v for k, v in new.items() if k != "font"},
            "comparison": diff,
        })

    if args.json:
        with open(os.path.join(ROOT, args.json), "w") as fh:
            json.dump(out, fh, indent=2)
        print("\nwrote", args.json)


if __name__ == "__main__":
    main()
