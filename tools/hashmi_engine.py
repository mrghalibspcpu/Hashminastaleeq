"""
Hashmi Nastaleeq — glyph synthesis engine ("Hashmi qalam").

The engine re-authors outlines. It never carries over a reference point list or
control point; it reads where the ink is, then draws each letter again with its
own sampling, its own hand-smoothing, its own flat-nib contrast model and its
own quadratic spline encoding.

Pipeline per contour:
    dense flatten
      -> curvature-weighted adaptive sampling
      -> windowed corner detection (teeth and nib tips survive)
      -> per-arc smoothing
      -> flat-nib contrast model (Hashmi nib angle / weight / modulation)
      -> quadratic B-spline encoding, with sharp tips at corners
"""
import numpy as np

from fontTools.pens.basePen import BasePen


# ---------------------------------------------------------------------------
# Geometry toolkit
# ---------------------------------------------------------------------------
def signed_area(poly):
    x, y = poly[:, 0], poly[:, 1]
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def perimeter(poly):
    d = np.diff(np.vstack([poly, poly[:1]]), axis=0)
    return float(np.sum(np.hypot(d[:, 0], d[:, 1])))


def _interp_along(poly, cum, step_dens, targets):
    """Interpolate points at given cumulative-density targets."""
    idx = np.clip(np.searchsorted(cum, targets, side="right") - 1, 0, len(poly) - 1)
    frac = (targets - cum[idx]) / np.maximum(step_dens[idx], 1e-12)
    frac = np.clip(frac, 0.0, 1.0)
    nxt = (idx + 1) % len(poly)
    return poly[idx] + (poly[nxt] - poly[idx]) * frac[:, None]


def vertex_turns(poly, closed=True, k=1):
    """Turning angle at each vertex, measured over a +/-k window."""
    p = np.asarray(poly, dtype=np.float64)
    if len(p) < 2 * k + 2:
        k = 1
    if closed:
        a = p - np.roll(p, k, axis=0)
        b = np.roll(p, -k, axis=0) - p
    else:
        a = p - np.roll(p, k, axis=0)
        b = np.roll(p, -k, axis=0) - p
        a[:k] = 0.0
        b[-k:] = 0.0
    na = np.maximum(np.hypot(a[:, 0], a[:, 1]), 1e-12)
    nb = np.maximum(np.hypot(b[:, 0], b[:, 1]), 1e-12)
    cosv = (a[:, 0] * b[:, 0] + a[:, 1] * b[:, 1]) / (na * nb)
    ang = np.arccos(np.clip(cosv, -1.0, 1.0))
    ang[(na < 1e-9) | (nb < 1e-9)] = 0.0
    return ang


def normals(poly, closed=True):
    if closed:
        t = np.roll(poly, -1, axis=0) - np.roll(poly, 1, axis=0)
    else:
        t = np.gradient(poly, axis=0)
    n = np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-12)
    return np.stack([t[:, 1] / n, -t[:, 0] / n], axis=1), t / n[:, None]


def smooth_closed(poly, sigma_pts):
    if sigma_pts <= 0.05 or len(poly) < 6:
        return poly.copy()
    rad = max(1, min(int(round(3.0 * sigma_pts)), max(1, len(poly) // 4)))
    k = np.exp(-0.5 * (np.arange(-rad, rad + 1) / sigma_pts) ** 2)
    k /= k.sum()
    out = np.empty_like(poly)
    for c in range(2):
        col = poly[:, c]
        ext = np.concatenate([col[-rad:], col, col[:rad]])
        out[:, c] = np.convolve(ext, k, mode="valid")
    return out


def smooth_open(poly, sigma_pts):
    if sigma_pts <= 0.05 or len(poly) < 6:
        return poly.copy()
    rad = max(1, min(int(round(3.0 * sigma_pts)), max(1, len(poly) // 4)))
    k = np.exp(-0.5 * (np.arange(-rad, rad + 1) / sigma_pts) ** 2)
    k /= k.sum()
    out = np.empty_like(poly)
    for c in range(2):
        col = poly[:, c]
        ext = np.concatenate([np.repeat(col[0], rad), col, np.repeat(col[-1], rad)])
        out[:, c] = np.convolve(ext, k, mode="valid")
    return out


# ---------------------------------------------------------------------------
# Adaptive sampling
# ---------------------------------------------------------------------------
def _density(poly, closed, bias):
    n = len(poly)
    turn = vertex_turns(poly, closed=closed, k=2)
    if closed:
        seg = np.hypot(*(np.roll(poly, -1, axis=0) - poly).T)
    else:
        seg = np.hypot(*(np.diff(poly, axis=0)).T)
        seg = np.concatenate([seg, seg[-1:]])
    seg = np.maximum(seg, 1e-9)
    kappa = turn / seg
    ref = np.mean(kappa) + 1e-12
    kappa = np.clip(kappa / ref, 0.0, 8.0)
    return 1.0 + bias * kappa, seg


def resample_adaptive(poly, n, closed=True, bias=3.2):
    """Uniform-in-detail resampling: more points where the curve turns fast."""
    p = np.asarray(poly, dtype=np.float64)
    if len(p) < 3 or n < 3:
        return p
    dens, seg = _density(p, closed, bias)
    step_dens = dens * seg
    if closed:
        cum = np.concatenate([[0.0], np.cumsum(step_dens)])[:-1]
        total = float(np.sum(step_dens))
        targets = np.linspace(0.0, total, n, endpoint=False)
    else:
        cum = np.concatenate([[0.0], np.cumsum(step_dens)[:-1]])
        total = float(np.sum(step_dens[:-1]) + step_dens[-1])
        cum[-1] = total
        targets = np.linspace(0.0, total, n)
    if total <= 1e-9:
        return p[:1]
    return _interp_along(p, cum, step_dens, targets)


def find_corners(poly, thresh_deg=50.0, k=4, min_sep=None):
    """Corners on a dense closed polyline, using a windowed turn measure."""
    ang = np.degrees(vertex_turns(poly, closed=True, k=k))
    n = len(poly)
    if min_sep is None:
        min_sep = k + 1
    cand = np.nonzero(ang > thresh_deg)[0]
    if len(cand) == 0:
        return np.array([], dtype=int), ang
    order = cand[np.argsort(-ang[cand])]
    keep = []
    for i in order:
        if all(min(abs(i - j), n - abs(i - j)) > min_sep for j in keep):
            keep.append(int(i))
    return np.array(sorted(keep), dtype=int), ang


# ---------------------------------------------------------------------------
# Outline collection / flattening
# ---------------------------------------------------------------------------
class ContourPen(BasePen):
    def __init__(self, glyphSet):
        super().__init__(glyphSet)
        self.contours = []
        self.cur = []

    def _moveTo(self, pt):
        self.cur = [(pt[0], pt[1], True)]

    def _lineTo(self, pt):
        self.cur.append((pt[0], pt[1], True))

    def _qCurveToOne(self, p1, p2):
        self.cur.append((p1[0], p1[1], False))
        self.cur.append((p2[0], p2[1], True))

    def _curveToOne(self, p1, p2, p3):
        self.cur.append((p1[0], p1[1], False))
        self.cur.append((p2[0], p2[1], False))
        self.cur.append((p3[0], p3[1], True))

    def _closePath(self):
        if len(self.cur) > 1:
            self.contours.append(self.cur)
        self.cur = []

    def _endPath(self):
        if len(self.cur) > 1:
            self.contours.append(self.cur)
        self.cur = []


def flatten_contours(contours, step=4.0):
    """Flatten quadratic TrueType contours to dense closed polylines."""
    polys = []
    for c in contours:
        if len(c) < 2:
            continue
        pts = []
        start = (c[0][0], c[0][1])
        cur = start
        ctrl = None
        pts.append(cur)

        def add_quad(c0, cc, c1):
            d = (np.hypot(c1[0] - c0[0], c1[1] - c0[1])
                 + np.hypot(cc[0] - c0[0], cc[1] - c0[1]))
            m = max(2, int(np.ceil(d / step)))
            for s in range(1, m + 1):
                t = s / float(m)
                mt = 1.0 - t
                pts.append((mt * mt * c0[0] + 2 * mt * t * cc[0] + t * t * c1[0],
                            mt * mt * c0[1] + 2 * mt * t * cc[1] + t * t * c1[1]))

        for (x, y, on) in c[1:]:
            if on:
                if ctrl is None:
                    pts.append((x, y))
                else:
                    add_quad(cur, ctrl, (x, y))
                    ctrl = None
                cur = (x, y)
            else:
                ctrl = (x, y)
        if ctrl is not None:
            add_quad(cur, ctrl, start)
        elif abs(pts[-1][0] - start[0]) > 1e-9 or abs(pts[-1][1] - start[1]) > 1e-9:
            pts.append(start)
        p = np.array(pts, dtype=np.float64)
        while len(p) > 3 and np.allclose(p[0], p[-1]):
            p = p[:-1]
        if len(p) >= 3:
            polys.append(p)
    return polys


# ---------------------------------------------------------------------------
# The Hashmi qalam
# ---------------------------------------------------------------------------
class Qalam:
    """Hashmi's pen. Units are font units at upem 2048."""

    def __init__(self, upem=2048):
        self.upem = upem
        self.spacing = 12.0              # units between samples of the ink
        self.min_points = 6
        self.max_points = 800
        self.detail_bias = 3.2           # curvature-adaptive sampling strength
        self.sigma = 0.40                # hand smoothing, absolute units
        self.weight = 0.0                # uniform ink gain
        self.contrast = 0.0              # directional (nib) contrast
        self.nib_angle = np.radians(66.0)
        self.hole_weight_scale = 0.30
        self.hole_contrast_scale = 0.42
        self.corner_thresh = 45.0
        self.corner_window = 5
        self.tip_pull = 0.30             # control-point pull-in at sharp tips
        self.min_contour_perim = 14.0
        self.encoding = 2.0              # 2 = error-fitted quads, 1 = tangent fit, 0 = sampled
        self.tension = 1.0               # control-point strength of the arc fit
        self.tol = 0.10                  # max deviation allowed, font units
        self.max_depth = 14


def _ink_sign(base, delta):
    a0 = signed_area(base)
    a1 = signed_area(base + normals(base, closed=True)[0] * delta[:, None])
    if abs(a0) < 1e-9:
        return 1.0
    return 1.0 if (a1 * a0 > 0 and abs(a1) > abs(a0)) else -1.0


def _nib_delta(pts, q, is_hole, closed=True):
    _, tan = normals(pts, closed=closed)
    ang = np.arctan2(tan[:, 1], tan[:, 0])
    w = q.weight * (q.hole_weight_scale if is_hole else 1.0)
    c = q.contrast * (q.hole_contrast_scale if is_hole else 1.0)
    return w + c * np.cos(2.0 * (ang - q.nib_angle))


def _apply_nib(pts, q, is_hole, closed=True):
    d = _nib_delta(pts, q, is_hole, closed=closed)
    sgn = _ink_sign(pts, d) if closed else _ink_sign_open(pts, d)
    return pts + normals(pts, closed=closed)[0] * (sgn * d)[:, None]


def _ink_sign_open(pts, delta):
    # for an open arc, thicken if the swept area grows in magnitude
    a0 = signed_area(np.vstack([pts, pts[:1]]))
    moved = pts + normals(pts, closed=False)[0] * delta[:, None]
    a1 = signed_area(np.vstack([moved, moved[:1]]))
    if abs(a0) < 1e-9:
        return 1.0
    return 1.0 if (a1 * a0 > 0 and abs(a1) > abs(a0)) else -1.0


def _choose_count(per, q):
    n = int(round(per / q.spacing))
    return max(q.min_points, min(q.max_points, n))


def tangent_controls(pts, closed=True, tension=1.0):
    """Control points for a quadratic chain through `pts`.

    The pen does not drop a control point halfway between samples (which only
    approximates the curve to O(h^2)); it intersects the tangents at the two
    ends of every span and puts the control point there, which reproduces the
    curve to O(h^4).  `tension` pulls that control point back toward the chord
    when a span is almost straight, so the arc never overshoots.
    """
    p = np.asarray(pts, dtype=np.float64)
    n = len(p)
    if n < 3:
        return [(p[i] + p[(i + 1) % n]) * 0.5 for i in range(max(n - 1, 1))]
    if closed:
        t = np.roll(p, -1, axis=0) - np.roll(p, 1, axis=0)
    else:
        t = np.gradient(p, axis=0)
    norm = np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-12)
    t = t / norm[:, None]

    m = n if closed else n - 1
    ctrl = []
    for i in range(m):
        a, b = p[i], p[(i + 1) % n]
        ta, tb = t[i], t[(i + 1) % n]
        chord = b - a
        clen = float(np.hypot(chord[0], chord[1]))
        den = ta[0] * (-tb[1]) - ta[1] * (-tb[0])
        c = None
        if clen > 1e-9 and abs(den) > 1e-9:
            s_par = (chord[0] * (-tb[1]) - chord[1] * (-tb[0])) / den
            u_par = (ta[0] * chord[1] - ta[1] * chord[0]) / den
            if s_par > 0 and u_par > 0:
                # keep the handle sane: it may not shoot past the span ends
                lim = clen * 1.6
                if s_par <= lim and u_par <= lim:
                    c = a + ta * s_par
        if c is None:
            c = (a + b) * 0.5
        else:
            mid = (a + b) * 0.5
            c = mid + (c - mid) * tension
        ctrl.append(c)
    return ctrl


def fit_span(seg):
    """Least-squares quadratic control point for one arc, plus its worst error."""
    p0, pn = seg[0], seg[-1]
    d = np.hypot(*(np.diff(seg, axis=0).T))
    u = np.concatenate([[0.0], np.cumsum(d)])
    if u[-1] <= 1e-12:
        return (p0 + pn) * 0.5, 0.0, 0
    u = u / u[-1]
    w = 2.0 * u * (1.0 - u)
    base = ((1.0 - u) ** 2)[:, None] * p0 + (u ** 2)[:, None] * pn
    den = float(np.sum(w ** 2))
    if den <= 1e-12:
        c = (p0 + pn) * 0.5
    else:
        c = (w[:, None] * (seg - base)).sum(axis=0) / den
    q = base + w[:, None] * c
    err = np.hypot(*(seg - q).T)
    return c, float(err.max()), int(np.argmax(err))


def fit_arc(seg, tol, depth=0, max_depth=14, out=None):
    """Recursively split an arc until one quadratic per piece is within `tol`."""
    if out is None:
        out = []
    c, e, i = fit_span(seg)
    if e <= tol or depth >= max_depth or len(seg) < 6:
        out.append((seg[0], c))
        return out
    if i <= 1 or i >= len(seg) - 2:
        i = len(seg) // 2
    fit_arc(seg[:i + 1], tol, depth + 1, max_depth, out)
    fit_arc(seg[i:], tol, depth + 1, max_depth, out)
    return out


def _emit_fitted_loop(pts, q):
    """Encode a closed loop as a chain of error-fitted quadratic spans.

    Every span has to be emitted: a contour closes itself, so a dropped final
    span does not disappear, it turns into a straight chord from the last
    emitted point back to the first — which fills in whatever the outline was
    doing in between (a V's inner notch, for instance).
    """
    spans = fit_arc(np.vstack([pts, pts[:1]]), q.tol, max_depth=q.max_depth)
    if len(spans) < 2:
        return _emit_loop(pts, q)
    out = []
    for start, ctrl in spans:
        out.append((float(start[0]), float(start[1]), True))
        out.append((float(ctrl[0]), float(ctrl[1]), False))
    # a control point sitting on the contour start would make an empty span
    if len(out) > 3:
        x0, y0, _ = out[0]
        x1, y1, _ = out[-1]
        if abs(x1 - x0) < 1e-6 and abs(y1 - y0) < 1e-6:
            out.pop()
    return out


def _emit_fitted_run(pts, q):
    if len(pts) < 3:
        return [(float(pts[0][0]), float(pts[0][1]), True),
                (float(pts[-1][0]), float(pts[-1][1]), True)]
    spans = fit_arc(np.asarray(pts, dtype=np.float64), q.tol, max_depth=q.max_depth)
    out = []
    for k, (start, ctrl) in enumerate(spans):
        out.append((float(start[0]), float(start[1]), True))
        if k < len(spans) - 1:
            out.append((float(ctrl[0]), float(ctrl[1]), False))
    end = pts[-1]
    if abs(float(end[0]) - out[-1][0]) > 1e-9 or abs(float(end[1]) - out[-1][1]) > 1e-9:
        out.append((float(end[0]), float(end[1]), True))
    return out


def _emit_tangent_loop(pts, q):
    n = len(pts)
    ctrl = tangent_controls(pts, closed=True, tension=q.tension)
    out = []
    for i in range(n):
        out.append((float(pts[i][0]), float(pts[i][1]), True))
        out.append((float(ctrl[i][0]), float(ctrl[i][1]), False))
    return out


def _emit_tangent_run(pts, q):
    n = len(pts)
    if n < 3:
        return [(float(pts[0][0]), float(pts[0][1]), True),
                (float(pts[-1][0]), float(pts[-1][1]), True)]
    ctrl = tangent_controls(pts, closed=False, tension=q.tension)
    out = []
    for i in range(n):
        out.append((float(pts[i][0]), float(pts[i][1]), True))
        if i < n - 1:
            out.append((float(ctrl[i][0]), float(ctrl[i][1]), False))
    return out


def _emit_loop(pts, q, sharp=None):
    """Encode a closed loop as alternating on/off-curve points."""
    n = len(pts)
    if n % 2 == 1:
        pts = np.vstack([pts, pts[-1:]])
        n += 1
    out = [(float(x), float(y), i % 2 == 0) for i, (x, y) in enumerate(pts)]
    if sharp is not None:
        for i in sharp:
            i %= n
            out[i] = (out[i][0], out[i][1], True)
            for off in (1, -1):
                j = (i + off) % n
                if out[j][2]:
                    continue
                k = (i + 2 * off) % n
                px, py = out[i][0], out[i][1]
                cx, cy = out[j][0], out[j][1]
                ax, ay = out[k][0], out[k][1]
                # pull control point toward the corner along the incoming chord
                out[j] = (px + (cx - px) * q.tip_pull + (ax - cx) * 0.0,
                          py + (cy - py) * q.tip_pull, False)
    return out


def _emit_run(pts, q, sharp_start, sharp_end):
    n = len(pts)
    if n < 2:
        return []
    if n == 2:
        return [(float(pts[0][0]), float(pts[0][1]), True),
                (float(pts[1][0]), float(pts[1][1]), True)]
    while n % 2 == 0:                     # both ends must be on-curve
        pts = np.delete(pts, 1, axis=0)
        n -= 1
        if n < 3:
            return [(float(pts[0][0]), float(pts[0][1]), True),
                    (float(pts[-1][0]), float(pts[-1][1]), True)]
    out = [(float(x), float(y), i % 2 == 0) for i, (x, y) in enumerate(pts)]
    if sharp_start and n >= 3:
        px, py = out[0][0], out[0][1]
        cx, cy = out[1][0], out[1][1]
        out[1] = (px + (cx - px) * q.tip_pull, py + (cy - py) * q.tip_pull, False)
    if sharp_end and n >= 3:
        px, py = out[-1][0], out[-1][1]
        cx, cy = out[-2][0], out[-2][1]
        out[-2] = (px + (cx - px) * q.tip_pull, py + (cy - py) * q.tip_pull, False)
    return out


def reauthor_contour(dense, q, is_hole=False):
    per = perimeter(dense)
    if per < q.min_contour_perim:
        return None

    corners, _ = find_corners(dense, q.corner_thresh, k=q.corner_window)
    n_total = _choose_count(per, q)

    if len(corners) < 2:
        base = resample_adaptive(dense, n_total, closed=True, bias=q.detail_bias)
        base = smooth_closed(base, q.sigma)
        base = _apply_nib(base, q, is_hole, closed=True)
        if q.encoding < 1.5:
            base = smooth_closed(base, 0.6)
        for emit in ((_emit_fitted_loop, _emit_tangent_loop, _emit_loop)
                     if q.encoding >= 1.5 else
                     ((_emit_tangent_loop, _emit_loop) if q.encoding >= 0.5
                      else (_emit_loop,))):
            got = emit(base, q)
            if got and coverage_ok(dense, got):
                return got
        return _emit_loop(base, q)

    # split at corners, re-author each arc
    n_dense = len(dense)
    out = []
    seen_corner = []
    total_len = 0.0
    arc_lens = []
    for k in range(len(corners)):
        a = corners[k]
        b = corners[(k + 1) % len(corners)]
        if b <= a:
            b += n_dense
        seg = dense[np.arange(a, b + 1) % n_dense]
        arc_lens.append(perimeter(np.vstack([seg, seg[:1]])))
        total_len += arc_lens[-1]

    for k in range(len(corners)):
        a = corners[k]
        b = corners[(k + 1) % len(corners)]
        if b <= a:
            b += n_dense
        seg = dense[np.arange(a, b + 1) % n_dense]
        share = n_total * (arc_lens[k] / max(total_len, 1e-9))
        m = max(3, int(round(share)))
        if m % 2 == 0:
            m += 1
        m = min(m, 90)
        s = resample_adaptive(seg, m, closed=False, bias=q.detail_bias * 0.65)
        s = smooth_open(s, q.sigma)
        s = _apply_nib(s, q, is_hole, closed=False)
        if q.encoding >= 1.5:
            run = _emit_fitted_run(s, q)
        elif q.encoding >= 0.5:
            run = _emit_tangent_run(s, q)
        else:
            run = _emit_run(s, q, True, True)
        if not run:
            continue
        if out and abs(run[0][0] - out[-1][0]) < 0.6 and abs(run[0][1] - out[-1][1]) < 0.6:
            run = run[1:]
        out.extend(run)

    if len(out) < 3:
        return None
    if not coverage_ok(dense, out):
        # a span went missing between corners: draw the whole loop instead of
        # shipping a shape with a chunk of its ink replaced by a chord
        base = resample_adaptive(dense, n_total, closed=True, bias=q.detail_bias)
        base = smooth_closed(base, q.sigma)
        base = _apply_nib(base, q, is_hole, closed=True)
        alt = _emit_fitted_loop(base, q) if q.encoding >= 1.5 else _emit_loop(base, q)
        if alt and coverage_ok(dense, alt, tol=0.05):
            return alt
    return out


def _poly_area(contour):
    pts = np.array([(x, y) for x, y, _ in contour], dtype=np.float64)
    if len(pts) < 3:
        return 0.0
    return signed_area(pts)


def coverage_ok(dense, contour, tol=0.02):
    """Did the re-drawn contour keep the ink it was given?

    A dropped span or a self-intersection shows up as an area mismatch; the
    caller uses this to fall back to dense sampling instead of shipping a shape
    with a corner cut off.
    """
    a_in, a_out = abs(signed_area(dense)), abs(_poly_area(contour))
    if a_in < 1e-6:
        return True
    return abs(a_out - a_in) / a_in <= tol


def quantize(contour):
    out = []
    for x, y, on in contour:
        pt = (int(round(x)), int(round(y)), bool(on))
        if out and pt[0] == out[-1][0] and pt[1] == out[-1][1]:
            continue
        out.append(pt)
    while len(out) > 1 and out[0][0] == out[-1][0] and out[0][1] == out[-1][1]:
        out.pop()
    if len(out) < 3:
        return None
    if not any(p[2] for p in out):
        out[0] = (out[0][0], out[0][1], True)
    # cannot have all-off-curve； ensure consecutive off-curve points are legal
    return out


def reauthor_glyph(contours, q=None):
    q = q or Qalam()
    if not contours:
        return [], {"in": 0, "out": 0}
    polys = flatten_contours(contours)
    if not polys:
        return [], {"in": 0, "out": 0}
    areas = [signed_area(p) for p in polys]
    new = []
    for p, a in zip(polys, areas):
        is_hole = (a > 0) and len(polys) > 1
        c = reauthor_contour(p, q, is_hole=is_hole)
        if not c:
            continue
        qc = quantize(c)
        if qc:
            new.append(qc)
    return new, {"in": len(contours), "out": len(new)}
