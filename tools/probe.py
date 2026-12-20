"""Probe: reference vs Hashmi-engine outline, side by side."""
import os
import sys
import numpy as np
from PIL import Image
from fontTools.ttLib import TTFont
sys.path.insert(0, "tools")
from hashmi_engine import ContourPen, flatten_contours, reauthor_glyph, Qalam
from render import rasterize
import refs


def draw(contours, height=230, pad=16):
    polys = flatten_contours(contours)
    if not polys:
        return Image.new("RGB", (50, height + 18), "white")
    xs = np.concatenate([p[:, 0] for p in polys]); ys = np.concatenate([p[:, 1] for p in polys])
    s = height / max(1e-6, ys.max() - ys.min())
    cov = rasterize(polys, xs.min() - pad / s, ys.min() - pad / s,
                    xs.max() + pad / s, ys.max() + pad / s, s)
    img = np.ones((cov.shape[0], cov.shape[1], 3), np.float32) * 255
    a = cov[..., None]
    img = img * (1 - a) + np.array([18, 18, 28]) * a
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def main():
    ref = refs.need(os.path.join(refs.ROOT, "Jameel Noori Nastaleeq Regular.ttf"))
    ttf = TTFont(ref)
    cmap = ttf.getBestCmap()
    specs = sys.argv[1:] or ["U+0628", "U+0627", "U+0633", "U+062F", "U+0639", "U+06AF"]
    q = Qalam()
    rows = []
    for spec in specs:
        gname = cmap[int(spec[2:], 16)] if spec.startswith("U+") else spec
        gs = ttf.getGlyphSet(); pen = ContourPen(gs); gs[gname].draw(pen)
        src = pen.contours
        out, info = reauthor_glyph(src, q)
        a, b = draw(src), draw(out)
        H = max(a.height, b.height)
        row = Image.new("RGB", (a.width + b.width + 30, H), "white")
        row.paste(a, (0, 0)); row.paste(b, (a.width + 30, 0))
        rows.append(row)
        print(f"{gname:12s} contours {info['in']} -> {info['out']}")
    W = max(r.width for r in rows); H = sum(r.height for r in rows)
    sheet = Image.new("RGB", (W, H), "white"); y = 0
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height
    sheet.save("analysis/probe.png")
    print("wrote analysis/probe.png")


main()
