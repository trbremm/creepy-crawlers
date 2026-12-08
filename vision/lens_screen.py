"""Lens screen (no training; owner, 2026-12-08 13:50: "If a sphere concentrates a dot, can't we make lens volumes?").
Question: can POINT DENSITY alone make a disc of points focus a flat wave from a direction onto one spot on the far rim (a Luneburg lens),
when every point runs the same rule in units of its own neighbours?
Points: concentric rings in a disc of radius R; local spacing s(r) = S0 / n(r). LENS: n(r) = sqrt(2 - (r/R)^2) (Luneburg: denser inside).
CONTROL: n = 1 (even spacing, same rule). Rule (the same at every point, with no position term): u'' = C * sum_j k_ij (u_j - u_i) / sum_j k_ij
- damping u', with k_ij = exp(-d^2 / (2 sig_ij^2)), sig_ij = 0.6 (s_i + s_j)/2, cut at 3 sig. "Move toward the neighbours' average" with
neighbours counted in local spacings: the wave speed is then proportional to the local spacing, so denser points = slower = higher index.
C = 2 / sig0^2 makes the speed 1 at n = 1.
Input: a flat wave from direction theta, entered through the rim: each rim point facing the wave (cos(phi - theta) > 0) is driven with a
short pulse at the time the flat front reaches it (t = R (1 - cos(phi - theta))). Output: the strongest |u| each rim point on the far half
reaches. Score: angular error of the brightest far-rim point from theta + pi, and focus share = (energy within +-20 deg of the target)
/ (energy on the far half). 24 directions per shape.
  python lens_screen.py          -> results/lens_screen.json"""
import os, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); torch.set_default_dtype(torch.float64); torch.set_num_threads(int(os.environ.get('THREADS', '1')))
S0, DT, DAMP = float(os.environ.get('S0', '0.5')), 0.02, 0.05


def points(R, lens):
    n = (lambda r: math.sqrt(2 - (r / R) ** 2)) if lens else (lambda r: 1.0)
    P, S, rim = [(0.0, 0.0)], [S0 / n(0)], []; r = 0.0; rng = np.random.default_rng(0)
    while True:
        r += S0 / n(r)
        if r > R - 0.25 * S0 / n(R): r = R; last = True
        else: last = False
        m = max(6, int(round(2 * math.pi * r * n(r) / S0))); ph = rng.uniform(0, 2 * math.pi)
        for k in range(m):
            a = ph + 2 * math.pi * k / m; P.append((r * math.cos(a), r * math.sin(a))); S.append(S0 / n(r))
            if last: rim.append(len(P) - 1)
        if last: break
    return torch.tensor(P), torch.tensor(S), torch.tensor(rim)


def run(R, lens, thetas):
    P, S, rim = points(R, lens); N = len(P); d = torch.cdist(P, P); sig = 0.6 * (S[:, None] + S[None]) / 2
    k = torch.exp(-d ** 2 / (2 * sig ** 2)) * (d < 3 * sig) * (1 - torch.eye(N)); kn = k / k.sum(1, keepdim=True)
    C = 2 / (0.6 * S0) ** 2; phi = torch.atan2(P[rim, 1], P[rim, 0]); B = len(thetas); th = torch.tensor(thetas)
    face = torch.cos(phi[:, None] - th[None]); tarr = R * (1 - face)                                       # [rim, B]
    u = torch.zeros(N, B); v = torch.zeros(N, B); peak = torch.zeros(len(rim), B); T = 5.0 * R; t = 0.0; w = 0.6
    while t < T:
        lap = kn @ u - u; v = v + DT * (C * lap - DAMP * v)
        drive = torch.where(face > 0, torch.exp(-((t - tarr) / (w / 2)) ** 2) * face, torch.zeros_like(face))
        v[rim] = v[rim] + DT * 20 * drive; u = u + DT * v; t += DT
        peak = torch.maximum(peak, u[rim].abs())
    far = face < -0.05; tgt = th + math.pi; out = []
    for b in range(B):
        pk = torch.where(far[:, b], peak[:, b], torch.zeros_like(peak[:, b])); i = int(pk.argmax())
        err = abs(math.remainder(float(phi[i] - tgt[b]), 2 * math.pi)) * 180 / math.pi
        near = (torch.remainder(phi - tgt[b] + math.pi, 2 * math.pi) - math.pi).abs() < math.radians(20)
        e = pk ** 2; share = float(e[near & far[:, b]].sum() / e.sum()); contrast = float(pk.max() / pk[far[:, b]].mean())
        out.append(dict(err=err, share=share, contrast=contrast))
    return dict(n_points=N, n_rim=len(rim), err_med=float(np.median([o['err'] for o in out])), share_med=float(np.median([o['share'] for o in out])),
                contrast_med=float(np.median([o['contrast'] for o in out])), per_dir=out)


def main():
    thetas = [2 * math.pi * i / 24 for i in range(24)]; res = {}
    for R in (3.0, 4.0, 6.0, 8.0):
        for lens in (True, False):
            r = run(R, lens, thetas); res[f'{"lens" if lens else "even"}_R{R:g}'] = r
            print(f'R {R:g} {"lens" if lens else "even"}: {r["n_points"]} points ({r["n_rim"]} on the rim); brightest far-rim point off by {r["err_med"]:.1f} deg (median of 24); '
                  f'focus share (+-20 deg) {r["share_med"]:.2f}; peak / far-rim mean {r["contrast_med"]:.2f}', flush=True)
    fn = f'{HERE}/results/lens_screen.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(res, open(fn, 'w'), indent=1)


if __name__ == '__main__':
    main()
