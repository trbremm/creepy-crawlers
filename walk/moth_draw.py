"""Close-up fly drawn after the owner's pyrography moth: line work only (owner: "more like line work and cross hatching and stippling";
LOG 2026-12-05, docs/style/STYLE.md). No filled shapes: darkness comes from cross-hatching, half-tones from single hatching, texture from stippling.
moth(ax, pitch_view, sweep_center, sweep_amp, rng): side view in inset coordinates (about -2.4..2.4 x -1.7..2.6)."""
import numpy as np
from matplotlib.path import Path
WOOD, BURN, SCORCH = '#e9d3a6', '#3a2212', '#6b4423'


def _rot(p, a): c, s = np.cos(a), np.sin(a); return p @ np.array([[c, s], [-s, c]])


def stroke(ax, pts, rng, lw=1.0, color=BURN, alpha=0.9, amp=0.008, passes=1):
    for k in range(passes):
        q = pts + amp * rng.standard_normal(pts.shape); ax.plot(q[:, 0], q[:, 1], color=color, lw=lw * (1.0 if k == 0 else 0.5), alpha=alpha * (1.0 if k == 0 else 0.5), solid_capstyle='round')


def hatch(ax, region, rng, angle, spacing, lw=0.45, alpha=0.75, keep=None, color=BURN):
    """Parallel burnt lines at `angle` clipped to the polygon `region`; keep(points) -> bool mask limits them further (e.g. shadow side)."""
    P = Path(region); lo, hi = region.min(0), region.max(0); c = (lo + hi) / 2; r = np.linalg.norm(hi - lo) / 2 + spacing
    d = np.array([np.cos(angle), np.sin(angle)]); nrm = np.array([-d[1], d[0]])
    for off in np.arange(-r, r, spacing):
        t = np.linspace(-r, r, 60); pts = c + off * nrm + t[:, None] * d + 0.004 * rng.standard_normal((60, 2)); m = P.contains_points(pts)
        if keep is not None: m &= keep(pts)
        idx = np.nonzero(m)[0]
        if len(idx) < 2: continue
        for seg in np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1):
            if len(seg) > 1: ax.plot(pts[seg, 0], pts[seg, 1], color=color, lw=lw, alpha=alpha, solid_capstyle='round')


def stipple(ax, region, rng, n, keep=None, s=1.3, alpha=0.8):
    P = Path(region); lo, hi = region.min(0), region.max(0); pts = lo + (hi - lo) * rng.random((n * 3, 2)); m = P.contains_points(pts)
    if keep is not None: m &= keep(pts)
    pts = pts[m][:n]; ax.scatter(pts[:, 0], pts[:, 1], s=s, color=BURN, alpha=alpha, lw=0)


LIGHT = np.array([-0.35, 0.65, 0.68]); LIGHT = LIGHT / np.linalg.norm(LIGHT)   # light from the upper front-left


def spheroid_dark(c, rx, ry, ang):
    """Darkness 0 (lit) .. 1 (deep) of a round body seen from the side, Lambert shading with LIGHT."""
    def f(p):
        q = _rot(p - c, -ang); u, v = q[:, 0] / rx, q[:, 1] / ry; w = np.sqrt(np.clip(1 - u ** 2 - v ** 2, 0, 1))
        n = np.stack([u, v, w], 1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        return np.clip(1 - (n @ LIGHT) * 1.15, 0, 1)
    return f


def value_hatch(ax, region, rng, dark, ang, spacing, layers=((0.35, 0.0), (0.55, 1.4), (0.75, 0.7)), lw=0.45):
    """Build tone in layers: each (threshold, angle offset) adds a hatch where darkness exceeds the threshold; light areas stay bare."""
    for thr, da in layers: hatch(ax, region, rng, ang + da, spacing * (1.0 if da == 0 else 0.9), lw=lw, alpha=0.8, keep=lambda p, t=thr: dark(p) > t)


def value_stipple(ax, region, rng, dark, n):
    P = Path(region); lo, hi = region.min(0), region.max(0); pts = lo + (hi - lo) * rng.random((n * 4, 2)); pts = pts[P.contains_points(pts)]
    d = dark(pts); pts = pts[rng.random(len(pts)) < d ** 1.5][:n]; ax.scatter(pts[:, 0], pts[:, 1], s=1.2, color=BURN, alpha=0.85, lw=0)


def ellipse_pts(c, rx, ry, ang, n=48):
    t = np.linspace(0, 2 * np.pi, n); return c + _rot(np.stack([rx * np.cos(t), ry * np.sin(t)], 1), ang)


def _wing(length, width, n=40, bulge=0.25):
    t = np.linspace(0, np.pi, n); x = length * (1 - np.cos(t)) / 2; y = width * np.sin(t) * (1 + bulge * np.cos(t)) / 2
    return np.concatenate([np.stack([x, y], 1), np.stack([x[::-1], -0.35 * y[::-1]], 1)])


def wing(ax, base, ang, length, width, rng, alpha=1.0, detail=True):
    shape = _rot(_wing(length, width), ang) + base
    stroke(ax, np.vstack([shape, shape[:1]]), rng, lw=0.8, alpha=0.8 * alpha, amp=0.006)
    if not detail: return
    for f in (0.2, 0.45, 0.7):                                                              # veins
        tip = _rot(np.array([[length * 0.93, width * (f - 0.4) * 0.8]]), ang)[0] + base
        stroke(ax, np.stack([base, base + 0.5 * (tip - base) + 0.02 * rng.standard_normal(2), tip]), rng, lw=0.45, alpha=0.55 * alpha, amp=0.004)
    near = lambda p: np.linalg.norm(p - base, axis=1) < 0.45 * length
    hatch(ax, shape, rng, ang + 1.2, 0.07, lw=0.35, alpha=0.5 * alpha, keep=near)           # light hatching toward the root
    edge = lambda p: np.linalg.norm(p - base, axis=1) > 0.75 * length
    stipple(ax, shape, rng, 60, keep=edge, s=0.9, alpha=0.6 * alpha)                          # stippled outer margin


def moth(ax, pv, mid, amp, rng):
    """pv: body pitch as drawn (nose up positive); mid, amp: wing sweep centre and width (rad, in drawing coordinates)."""
    R = np.array([[np.cos(pv), -np.sin(pv)], [np.sin(pv), np.cos(pv)]]); B = lambda p: (R @ np.asarray(p, float).T).T
    base = B([[0.25, 0.22]])[0]
    for fr in np.linspace(0, 0.8, 5):                                                        # motion: ghost outlines along the sweep
        wing(ax, base, mid - amp / 2 + amp * fr, 1.7, 0.75, rng, alpha=0.15 + 0.35 * fr, detail=False)
    ang = mid + amp / 2
    wing(ax, base + B([[-0.15, 0.0]])[0], ang - 0.35, 1.15, 0.7, rng, alpha=0.85)            # hind wing
    wing(ax, base, ang, 1.7, 0.75, rng, alpha=1.0)                                          # fore wing
    for rr in (1.85, 2.05):                                                                 # speed strokes
        t = np.linspace(mid - amp / 2, mid + amp / 2, 20); stroke(ax, base + rr * np.stack([np.cos(t), np.sin(t)], 1), rng, lw=0.6, alpha=0.3, amp=0.008)
    # abdomen: outline, band strokes, hatching and stippling on the underside
    t = np.linspace(0, np.pi, 50); L = 1.75; xs = 0.1 - L * (1 - np.cos(t)) / 2; half = 0.33 * np.sin(t) ** 0.8 * (1 - 0.55 * (1 - np.cos(t)) / 2)
    ab = B(np.concatenate([np.stack([xs, half - 0.05], 1), np.stack([xs[::-1], -half[::-1] - 0.05], 1)]))
    bands = np.array([0.1, -0.35, -0.7, -1.0, -1.28, -1.65])
    def ab_dark(p):
        q = (np.linalg.inv(R) @ p.T).T; x, y = q[:, 0], q[:, 1] + 0.05; k = np.clip(np.searchsorted(-bands, -x) - 1, 0, len(bands) - 2)
        x0, x1 = bands[k], bands[k + 1]; sgm = (x - x0) / (x1 - x0)                         # 0..1 along each segment
        hh = np.interp(x, xs[::-1], half[::-1]) + 1e-6; v = np.clip(y / hh, -1, 1)
        nx = -0.55 * np.cos(np.pi * sgm); ny = v; nz = np.sqrt(np.clip(1 - v ** 2, 0, 1))     # each segment bulges: its ends turn away
        n = np.stack([nx, ny, nz], 1); n = (_rot(n[:, :2], -pv) if False else n[:, :2]); n3 = np.stack([n[:, 0], n[:, 1], nz], 1); n3 /= np.linalg.norm(n3, axis=1, keepdims=True)
        return np.clip(1 - (n3 @ LIGHT) * 1.1, 0, 1)
    value_hatch(ax, ab, rng, ab_dark, pv + 0.9, 0.05, lw=0.4); value_stipple(ax, ab, rng, ab_dark, 220)
    stroke(ax, np.vstack([ab, ab[:1]]), rng, lw=1.1, alpha=0.9, amp=0.005)
    for x in (-0.35, -0.7, -1.0, -1.28):
        k = np.argmin(np.abs(xs - x)); hh = half[k]; yy = np.linspace(-hh, hh, 8) - 0.05
        stroke(ax, B(np.stack([x + 0.04 * np.sin(np.linspace(0, np.pi, 8)), yy], 1)), rng, lw=0.8, alpha=0.65, amp=0.004)
    # thorax: outline, dense cross-hatching, fuzz
    c = B([[0.35, 0.0]])[0]; th = ellipse_pts(c, 0.43, 0.36, pv)
    td = spheroid_dark(c, 0.43, 0.36, pv); value_hatch(ax, th, rng, td, pv + 0.8, 0.04); value_stipple(ax, th, rng, td, 90)
    stroke(ax, np.vstack([th, th[:1]]), rng, lw=1.1, alpha=0.9, amp=0.004)
    for a in rng.uniform(0, 2 * np.pi, 40):
        p0 = c + np.array([0.43 * np.cos(a), 0.36 * np.sin(a)]); stroke(ax, np.stack([p0, p0 + 0.12 * np.array([np.cos(a), np.sin(a)]) + 0.03 * rng.standard_normal(2)]), rng, lw=0.55, alpha=0.7, amp=0.002)
    # head: outline, cross-hatching, the eye glint left as bare wood
    h = B([[0.95, 0.12]])[0]; hd = ellipse_pts(h, 0.25, 0.23, 0); glint = h + np.array([0.08, 0.06])
    off_glint = lambda p: np.linalg.norm(p - glint, axis=1) > 0.07
    hdk = spheroid_dark(h, 0.25, 0.23, 0); hd_dark = lambda p: np.where(off_glint(p), np.clip(hdk(p) + 0.25, 0, 1), 0.0)   # the head is darker overall
    value_hatch(ax, hd, rng, hd_dark, 0.7, 0.032); value_stipple(ax, hd, rng, hd_dark, 50)
    stroke(ax, np.vstack([hd, hd[:1]]), rng, lw=1.0, alpha=0.9, amp=0.003)
    for side in (0, 1):                                                                     # curled antennae
        t = np.linspace(0, 1, 40); start = h + B([[0.12, 0.18 + 0.05 * side]])[0]
        path = np.stack([0.75 * t + 0.1 * side, 0.55 * t - 0.15 * t ** 2], 1); ct = np.linspace(0, 1.6 * np.pi, 25)
        curl = path[-1] + 0.09 * np.stack([np.sin(ct), -1 + np.cos(ct)], 1)
        stroke(ax, B(np.vstack([path, curl])) + start, rng, lw=0.9, alpha=0.85, amp=0.003)
    for k, x in enumerate((0.55, 0.3, 0.05)):                                               # legs: outlined tubes with knee knots
        hip = B([[x, -0.25]])[0]; knee = hip + B([[0.12 - 0.12 * k, -0.45]])[0]; foot = knee + B([[-0.25 + 0.05 * k, -0.4]])[0]
        for off in (-0.025, 0.025): o = np.array([off, 0]); stroke(ax, np.stack([hip + o, knee + o, foot + o]), rng, lw=0.7, alpha=0.85, amp=0.003)
        ax.scatter([knee[0]], [knee[1]], s=6, color=BURN, lw=0)
