"""Zero-training screen of candidate shapes (REVIEW 2026-12-07 11:25): does each point's neighbourhood stay the same when the volume grows?
The motif (16 points in a slice cross-section of radius 1) is placed along a closed centre line of length T (one slice per unit length), with
the cross-section carried by the curve's own frame. For the points of slice 0, every partner within reach (1.6) is listed with its distance.
Distortion between length 8 (where a rule would be trained) and length 128: mean and largest change of distance over partners that are within
reach at either length (a partner present at one length and absent at the other counts by how far into the reach it is); and how many partners
are 'far along the shape' (more than 2 slices away along the curve) but within reach through space.
Shapes: straight loop (distance round the loop), bent ring (the trained torus), and coils: the centre line wound round a ring, coil radius rho,
k turns per slice (k*T whole for closure)."""
import numpy as np, json, sys
REACH = 1.6
rng = np.random.default_rng(5); K = 16; u = rng.random((K, 3)); r = np.sqrt(u[:, 0]).clip(0.05, 0.95); th = 2 * np.pi * u[:, 1]; z = u[:, 2].clip(0.02, 0.98)


def curve(kind, T, rho=0.0, k=0.0, n=20000):
    t = np.linspace(0, 1, n, endpoint=False)
    if kind == 'ring' or rho == 0:
        R = T / (2 * np.pi); c = np.stack([R * np.cos(2 * np.pi * t), R * np.sin(2 * np.pi * t), 0 * t], 1); return c, t, R
    m = k * T; lo, hi = 0.0, T
    for _ in range(60):                                   # ring radius so that the coil's length is T
        R = (lo + hi) / 2; psi = 2 * np.pi * m * t; ph = 2 * np.pi * t
        c = np.stack([(R + rho * np.cos(psi)) * np.cos(ph), (R + rho * np.cos(psi)) * np.sin(ph), rho * np.sin(psi)], 1)
        L = np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1).sum()
        lo, hi = (R, hi) if L < T else (lo, R)
    return c, t, R


def positions(kind, T, rho=0.0, k=0.0):
    if kind == 'loop':                                    # distance round the loop: no embedding needed, handled in pairs()
        return None
    c, t, R = curve(kind, T, rho, k); n = len(c)
    seg = np.linalg.norm(np.diff(np.vstack([c, c[:1]]), axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)[:-1]]) * T / seg.sum()      # arc length, total T
    d1 = (np.roll(c, -1, 0) - np.roll(c, 1, 0)); tan = d1 / np.linalg.norm(d1, axis=1, keepdims=True)
    d2 = np.roll(tan, -1, 0) - np.roll(tan, 1, 0); nrm = d2 - (d2 * tan).sum(1, keepdims=True) * tan; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True); bin_ = np.cross(tan, nrm)
    P = []; S = []
    for sl in range(T):
        for i in range(K):
            si = (sl + z[i]) % T; j = int(np.searchsorted(s, si)) % n
            P.append(c[j] + r[i] * np.cos(th[i]) * nrm[j] + r[i] * np.sin(th[i]) * bin_[j]); S.append(si)
    return np.array(P), np.array(S)


def pairs(kind, T, rho=0.0, k=0.0):
    """dict (i, j, slice offset) -> distance, for i in slice 0 and every partner within reach; and the number of partners that are far along the shape"""
    out = {}; far = 0
    if kind == 'loop':
        for i in range(K):
            for o in range(-2, 3):
                for j in range(K):
                    if o == 0 and i == j: continue
                    dz = o + z[j] - z[i]; d = np.sqrt((r[j] * np.cos(th[j]) - r[i] * np.cos(th[i])) ** 2 + (r[j] * np.sin(th[j]) - r[i] * np.sin(th[i])) ** 2 + dz ** 2)
                    if d < REACH: out[(i, j, o)] = d
        return out, 0
    P, S = positions(kind, T, rho, k)
    for i in range(K):
        for q in range(len(P)):
            if q == i: continue
            d = np.linalg.norm(P[q] - P[i])
            if d < REACH:
                o = q // K; o = o if o <= T // 2 else o - T; key = (i, q % K, o)
                if abs(o) > 2: far += 1
                out[key] = d
    return out, far


def distortion(a, b):
    keys = set(a) | set(b); diffs = [abs(a.get(k_, REACH) - b.get(k_, REACH)) for k_ in keys]; return float(np.mean(diffs)), float(np.max(diffs)), len(keys)


rows = []
shapes = [('loop', 0, 0), ('ring', 0, 0)] + [('coil', rho, k) for k in (0.125, 0.25, 0.5) for rho in (0.5, 1.0, 2.0)]
for kind, rho, k in shapes:
    base, _ = pairs(kind, 128, rho, k); res = []
    for T in (8, 16, 32, 64):
        cur, far = pairs(kind, T, rho, k); mn, mx, nk = distortion(cur, base); res.append((T, mn, mx, far))
    _, far128 = pairs(kind, 128, rho, k)
    name = kind if kind != 'coil' else f'coil rho {rho} k {k}'
    print(f'{name:22s} | ' + ' | '.join(f'T{T}: mean change {mn:.3f}, largest {mx:.2f}, far partners {far}' for T, mn, mx, far in res) + f' | far partners at 128: {far128}', flush=True)
    rows.append(dict(shape=name, rho=rho, k=k, by_T=[dict(T=T, mean=mn, max=mx, far=far) for T, mn, mx, far in res], far128=far128))
json.dump(rows, open('results/review_shape_screen.json', 'w'), indent=1)
