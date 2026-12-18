"""
Hashmi Nastaleeq — text rendering harness.

Shapes Urdu with HarfBuzz and rasterises the result with our own scanline
filler so we can look at the font without depending on system libraries.

Usage:
    python3 tools/render.py FONT.ttf "اردو متن" out.png [--size 64] [--width 1400]
"""
import os
import sys
import numpy as np
from PIL import Image

from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import uharfbuzz as hb


# --------------------------------------------------------------------------
# Outline extraction
# --------------------------------------------------------------------------
class SegmentPen(BasePen):
    """Collects contours as (x, y, on_curve) tuples."""

    def __init__(self, glyphSet, transform=None):
        super().__init__(glyphSet)
        self.contours = []
        self.current = []
        self.transform = transform or (lambda x, y: (x, y))

    def _moveTo(self, pt):
        self.current = [(pt[0], pt[1], True)]

    def _lineTo(self, pt):
        self.current.append((pt[0], pt[1], True))

    def _curveToOne(self, p1, p2, p3):
        self.current.append((p1[0], p1[1], False))
        self.current.append((p2[0], p2[1], False))
        self.current.append((p3[0], p3[1], True))

    def _qCurveToOne(self, p1, p2):
        self.current.append((p1[0], p1[1], False))
        self.current.append((p2[0], p2[1], True))

    def _closePath(self):
        if len(self.current) > 1:
            self.contours.append(self.current)
        self.current = []

    def _endPath(self):
        if len(self.current) > 1:
            self.contours.append(self.current)
        self.current = []


def glyph_contours(font, glyph_name):
    gs = font.getGlyphSet()
    pen = SegmentPen(gs)
    gs[glyph_name].draw(pen)
    return pen.contours


def flatten_contours(contours, steps=None):
    """Convert quadratic contours to dense polylines (list of Nx2 arrays)."""
    polys = []
    for c in contours:
        pts = []
        if not c:
            continue
        start = c[0]
        cur = (start[0], start[1])
        pts.append(cur)
        i = 1
        n = len(c)
        ctrl = None
        while i < n:
            x, y, on = c[i]
            if on:
                if ctrl is None:
                    pts.append((x, y))
                else:
                    # quadratic from cur with ctrl to (x,y)
                    mx, my = (cur[0] + 2 * ctrl[0] + x) / 4.0, (cur[1] + 2 * ctrl[1] + y) / 4.0
                    if steps is None:
                        steps_n = max(2, int(np.hypot(x - cur[0], y - cur[1]) / 8) + 2)
                    else:
                        steps_n = steps
                    for s in range(1, steps_n + 1):
                        t = s / float(steps_n)
                        # emulate TrueType midpoint split
                        if t <= 0.5:
                            tt = t * 2
                            ax = cur[0] + (mx - cur[0]) * tt
                            ay = cur[1] + (my - cur[1]) * tt
                            bx = mx + (ctrl[0] - mx) * tt
                            by = my + (ctrl[1] - my) * tt
                            px = ax + (bx - ax) * tt
                            py = ay + (by - ay) * tt
                        else:
                            tt = (t - 0.5) * 2
                            ax = mx + (ctrl[0] - mx) * tt
                            ay = my + (ctrl[1] - my) * tt
                            bx = ctrl[0] + (x - ctrl[0]) * tt
                            by = ctrl[1] + (y - ctrl[1]) * tt
                            px = ax + (bx - ax) * tt
                            py = ay + (by - ay) * tt
                        pts.append((px, py))
                    ctrl = None
                cur = (x, y)
            else:
                ctrl = (x, y)
            i += 1
        # close back to start if needed
        if pts and (abs(pts[-1][0] - start[0]) > 1e-6 or abs(pts[-1][1] - start[1]) > 1e-6):
            pts.append((start[0], start[1]))
        if len(pts) >= 3:
            polys.append(np.array(pts, dtype=np.float64))
    return polys


# --------------------------------------------------------------------------
# Rasteriser (non-zero winding, scanline, supersampled)
# --------------------------------------------------------------------------
def rasterize(polys, xmin, ymin, xmax, ymax, scale, ss=2):
    w = max(1, int(np.ceil((xmax - xmin) * scale)))
    h = max(1, int(np.ceil((ymax - ymin) * scale)))
    W, H = w * ss, h * ss
    cov = np.zeros((H, W), dtype=np.float32)

    for poly in polys:
        if len(poly) < 3:
            continue
        px = (poly[:, 0] - xmin) * scale * ss
        py = (ymax - poly[:, 1]) * scale * ss
        # edge list
        x0 = px
        y0 = py
        x1 = np.roll(px, -1)
        y1 = np.roll(py, -1)
        ymin_e = np.minimum(y0, y1)
        ymax_e = np.maximum(y0, y1)
        # winding direction
        dirn = np.where(y1 > y0, 1.0, -1.0)
        keep = np.abs(y1 - y0) > 1e-9
        x0, y0, x1, y1 = x0[keep], y0[keep], x1[keep], y1[keep]
        ymin_e, ymax_e, dirn = ymin_e[keep], ymax_e[keep], dirn[keep]
        if len(x0) == 0:
            continue

        row_start = int(max(0, np.floor(ymin_e.min())))
        row_end = int(min(H - 1, np.ceil(ymax_e.max())))
        if row_end < row_start:
            continue
        ys = np.arange(row_start, row_end + 1) + 0.5
        # For each row, accumulate winding as sum over edges crossing that row
        # vectorised: build crossings
        order = np.argsort(ymin_e)
        x0, y0, x1, y1, ymin_e, ymax_e, dirn = (
            x0[order], y0[order], x1[order], y1[order], ymin_e[order], ymax_e[order], dirn[order])

        acc = np.zeros((row_end - row_start + 1, W), dtype=np.float32)
        for i in range(len(x0)):
            ys_i, ye_i = ymin_e[i], ymax_e[i]
            r0 = int(max(0, np.floor(ys_i - 0.5) - row_start))
            r1 = int(min(row_end - row_start, np.ceil(ye_i - 0.5) - row_start))
            if r1 < r0:
                continue
            yy = ys[r0:r1 + 1]
            mask = (yy >= ys_i) & (yy < ye_i)
            if not np.any(mask):
                continue
            yy = yy[mask]
            t = (yy - y0[i]) / (y1[i] - y0[i])
            xx = x0[i] + (x1[i] - x0[i]) * t
            cols = np.clip(np.round(xx).astype(np.int64), 0, W - 1)
            np.add.at(acc, (np.nonzero(mask)[0] + r0, cols), dirn[i])

        inside = np.cumsum(acc, axis=1) != 0
        cov[row_start:row_end + 1] += inside.astype(np.float32)

    cov = (cov > 0).astype(np.float32)
    if ss > 1:
        cov = cov.reshape(h, ss, w, ss).mean(axis=(1, 3))
    return cov


# --------------------------------------------------------------------------
# Text -> image
# --------------------------------------------------------------------------
def shape_text(font_path, text, features=None, direction="rtl"):
    blob = hb.Blob.from_file_path(font_path)
    face = hb.Face(blob)
    hbfont = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.direction = direction
    if direction == "rtl":
        buf.script = "Arab"
        buf.language = "ur"
    else:
        buf.guess_segment_properties()
    buf.cluster_level = hb.BufferClusterLevel.MONOTONE_CHARACTERS
    hb.shape(hbfont, buf, features or {})
    return buf, hbfont


def render_text(font_path, text, out_path, size=64, padding=24, bg=(255, 255, 255),
                fg=(20, 20, 28), max_width=None, features=None, ttf=None):
    buf, hbfont = shape_text(font_path, text, features)
    ttf = ttf or TTFont(font_path)
    upem = ttf["head"].unitsPerEm
    scale = size / float(upem)

    # layout glyphs
    items = []
    pen_x = 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        items.append((info.codepoint, pen_x + pos.x_offset, pos.y_offset))
        pen_x += pos.x_advance
    total_adv = pen_x

    # tight bbox
    xmin = ymin = 1e9
    xmax = ymax = -1e9
    gset = ttf.getGlyphSet()
    names = ttf.getGlyphOrder()
    for gid, ox, oy in items:
        name = names[gid]
        polys = flatten_contours(glyph_contours(ttf, name))
        for p in polys:
            xmin = min(xmin, p[:, 0].min() + ox)
            xmax = max(xmax, p[:, 0].max() + ox)
            ymin = min(ymin, p[:, 1].min() + oy)
            ymax = max(ymax, p[:, 1].max() + oy)
    if xmin > xmax:
        xmin = xmax = ymin = ymax = 0

    # wrap if needed
    w_px = int(np.ceil((xmax - xmin) * scale)) + 2 * padding
    h_px = int(np.ceil((ymax - ymin) * scale)) + 2 * padding
    if max_width:
        w_px = min(w_px, max_width)

    canvas = np.ones((max(1, h_px), max(1, w_px), 3), dtype=np.float32)
    canvas[..., 0] *= bg[0] / 255.0
    canvas[..., 1] *= bg[1] / 255.0
    canvas[..., 2] *= bg[2] / 255.0

    # composite all glyphs into one poly list for a single rasterisation
    all_polys = []
    for gid, ox, oy in items:
        name = names[gid]
        polys = flatten_contours(glyph_contours(ttf, name))
        for p in polys:
            q = p.copy()
            q[:, 0] += ox
            q[:, 1] += oy
            all_polys.append(q)

    if all_polys:
        # rasterise in glyph units then scale-down to px via our rasterizer
        rx0, rx1 = xmin - padding / scale, xmax + padding / scale
        ry0, ry1 = ymin - padding / scale, ymax + padding / scale
        cov = rasterize(all_polys, rx0, ry0, rx1, ry1, scale)
        ch, cw = cov.shape
        hh = min(ch, canvas.shape[0])
        ww = min(cw, canvas.shape[1])
        a = cov[:hh, :ww][..., None]
        fgc = np.array(fg, dtype=np.float32) / 255.0
        canvas[:hh, :ww] = canvas[:hh, :ww] * (1 - a) + fgc * a

    img = (np.clip(canvas, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(img).save(out_path)
    return out_path


if __name__ == "__main__":
    font = sys.argv[1]
    text = sys.argv[2]
    out = sys.argv[3]
    size = 64
    mw = None
    for i, a in enumerate(sys.argv):
        if a == "--size":
            size = int(sys.argv[i + 1])
        if a == "--width":
            mw = int(sys.argv[i + 1])
    render_text(font, text, out, size=size, max_width=mw)
    print("wrote", out)
