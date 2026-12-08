"""Cone screen (no training; owner, 2026-12-08 13:52 "Cones?", 14:01 "Yes" to: the cone as a concentrator, after the lens).
Question: does a tapering volume (a cone of points, wide base, narrow tip) gather what enters its base into a strong signal at its tip,
by shape alone, as the crystalline cone in front of an insect ommatidium gathers light?
Points: slices along z (length LZ, slice gap S0), each slice a filled disc of radius R(z) at even spacing S0 (points thin out toward the tip).
  CONE: R(z) = R0 (1 - (1 - TAU) z / LZ), TAU = tip radius / base radius.   CONTROL: CYLINDER, R(z) = R0.
Rule (the same everywhere, as lens_screen.py): u'' = C * (Gaussian-weighted mean of neighbours - u) - damping u', width 0.6 S0, cut at 3 widths.
Input: a short pulse into base-slice points (all of them, or a spot of radius 0.6 R0 centred at 0, 0.4 R0 or 0.7 R0 off axis).
Output: the strongest |u| reached in each slice (max over its points), and at the tip slice.
TAPER=exp: exponential horn R = R0 TAU^(z/LZ) (12-08, owner "yes" to trying a smoother taper).
Scores: gain = tip peak / base peak (base = first slice after the driven one); spot independence = tip peak for an off-axis spot / centred.
  python cone_screen.py          -> results/cone_screen.json"""
import os, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); torch.set_default_dtype(torch.float64); torch.set_num_threads(int(os.environ.get('THREADS', '1')))
S0, DT, DAMP, LZ = 0.5, 0.02, 0.05, float(os.environ.get('LZ', '8'))
TAPER = os.environ.get('TAPER', 'lin')   # lin: R falls linearly; exp: R = R0 TAU^(z/LZ) (an exponential horn: the same fraction narrower per step)


def points(R0, tau, cone):
    P, sl = [], []; nz = int(round(LZ / S0)) + 1
    for i in range(nz):
        z = i * S0; R = (R0 * (1 - (1 - tau) * z / LZ) if TAPER == 'lin' else R0 * tau ** (z / LZ)) if cone else R0; P.append((0.0, 0.0, z)); sl.append(i); r = S0
        while r <= R + 1e-9:
            m = max(6, int(round(2 * math.pi * r / S0))); ph = 0.37 * i
            for k in range(m): a = ph + 2 * math.pi * k / m; P.append((r * math.cos(a), r * math.sin(a), z)); sl.append(i)
            r += S0
    return torch.tensor(P), torch.tensor(sl)


def run(R0, tau, cone, spots):
    P, sl = points(R0, tau, cone); N = len(P); d = torch.cdist(P, P); sig = 0.6 * S0
    k = torch.exp(-d ** 2 / (2 * sig ** 2)) * (d < 3 * sig) * (1 - torch.eye(N)); kn = k / k.sum(1, keepdim=True); C = 2 / sig ** 2
    base = sl == 0; rad = P[:, :2].norm(dim=1); B = len(spots); drive = torch.zeros(N, B)
    for b, sp in enumerate(spots):
        if sp is None: drive[base, b] = 1.0
        else: c = torch.tensor([sp * R0, 0.0]); drive[base & ((P[:, :2] - c).norm(dim=1) <= 0.6 * R0), b] = 1.0
    u = torch.zeros(N, B); v = torch.zeros(N, B); nz = int(sl.max()) + 1; peak = torch.zeros(nz, B); t = 0.0; T = 4 * LZ
    while t < T:
        v = v + DT * (C * (kn @ u - u) - DAMP * v) + DT * 20 * math.exp(-((t - 0.6) / 0.3) ** 2) * drive; u = u + DT * v; t += DT
        a = u.abs(); peak = torch.maximum(peak, torch.stack([a[sl == i].max(0).values for i in range(nz)]))
    return dict(n_points=N, per_slice=peak.T.tolist(), gain=[float(peak[-1, b] / peak[1, b]) for b in range(B)], tip=[float(peak[-1, b]) for b in range(B)])


def main():
    res = {}; spots = [None, 0.0, 0.4, 0.7]
    for R0 in (2.0, 3.0):
        for tau in (0.15, 0.3):
            for cone in (True, False):
                if not cone and tau != 0.15: continue
                key = f'{"cone" if cone else "cyl"}_{TAPER}_R{R0:g}' + (f'_tau{tau:g}' if cone else ''); r = run(R0, tau, cone, spots); res[key] = r
                g, tp = r['gain'], r['tip']
                print(f'{key}: {r["n_points"]} points; whole base lit: tip / base peak {g[0]:.2f}; spot at 0 / 0.4 / 0.7 R0: tip {tp[1]:.3f} / {tp[2]:.3f} / {tp[3]:.3f} '
                      f'(off-axis / centred {tp[2] / tp[1]:.2f}, {tp[3] / tp[1]:.2f}); gain for the centred spot {g[1]:.2f}', flush=True)
    fn = f'{HERE}/results/cone_screen' + ('' if TAPER == 'lin' else f'_{TAPER}') + '.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(res, open(fn, 'w'), indent=1)


if __name__ == '__main__':
    main()
