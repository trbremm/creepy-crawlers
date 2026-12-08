"""Screen (no training): does a plain wave refocus at the opposite point on a sphere, at every size? Same points and reach as spherevol.py.
A wave medium built by hand from the distance coupling: u'' = Lap(u) - damping * u'; Lap from a Gaussian kernel within reach 1.6 (sigma 0.5).
Kick one point; for every point record the strongest |u| it reaches between t = 2R (the wave has left the source) and 6R (before it comes back to the source). Where is the brightest point?
Flat disc: same area and spacing; the target is the point mirrored through the centre. 40 sources per shape."""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.environ['STEPS'] = '0'
torch.set_default_dtype(torch.float64)
SIG, DT, DAMP = 0.5, 0.1, 0.02
out = {}
for geo in ('sphere', 'flat'):
    os.environ['GEO'] = geo
    if 'spherevol' in sys.modules: del sys.modules['spherevol']
    import spherevol as V
    for R in (2.0, 3.0, 4.0, 6.0, 8.0):
        sh = V.Shape(R); n = sh.n
        k = torch.exp(-sh.d ** 2 / (2 * SIG ** 2)); K = torch.sparse_coo_tensor(torch.stack([sh.I, sh.J]), k, (n, n)).coalesce()
        deg = torch.zeros(n).index_add_(0, sh.I, k); scale = 1.0 / deg.mean()          # unit wave speed scale
        rng = np.random.default_rng(0); src = torch.tensor(rng.integers(0, n, 40)); B = len(src)
        u = torch.zeros(n, B); v = torch.zeros(n, B); u[src, torch.arange(B)] = 1.0
        for _ in range(4): u = (torch.sparse.mm(K, u) + u) / (deg[:, None] + 1)         # a smooth bump (width ~1): a single-point kick is mostly short waves, which the grid slows down and keeps near the source
        u = u / u.abs().max(0).values
        Tend, T0 = 6 * R, 2 * R              # the wave reaches the opposite point at t ~ 4.2 R (measured) and is back at the source at ~ 8.4 R; T0: it has left the source
        peak = torch.zeros(n, B); tpk = torch.zeros(n, B); t = 0.0
        while t < Tend:
            lap = scale * (torch.sparse.mm(K, u) - deg[:, None] * u) * 8.0
            v = v + DT * (lap - DAMP * v); u = u + DT * v; t += DT
            if t > T0 + 0 * DT: m = u.abs() > peak; tpk = torch.where(m, torch.full_like(tpk, t), tpk); peak = torch.maximum(peak, u.abs())
        T = sh.T[src].T                                                                 # (n, B): distance of each point from that source's target
        Dsrc = sh.T[sh.opp[src.numpy()]].T if geo == 'sphere' else None
        best = peak.argmax(0); hit = (T[best, torch.arange(B)] < 0.6).double().mean().item()
        tgt = (peak * (T < 0.6)).max(0).values; med = peak.median(0).values; gain = (tgt / med).median().item()
        # also: where does the brightest point sit, as distance from the target
        dbest = T[best, torch.arange(B)].median().item(); ttgt = (tpk * (T < 0.3)).max(0).values.median().item()
        out[f'{geo}_R{R}'] = dict(n=n, hit=hit, focus_gain=gain, best_dist_from_target=dbest, target_peak_time=ttgt)
        print(f'{geo} R{R} ({n} points): brightest point at the target {hit:.2f} | target peak / median peak {gain:.1f} | brightest point lies {dbest:.2f} from target | target peaks at t={ttgt:.1f}', flush=True)
json.dump(out, open(f'{HERE}/results/sphere_screen.json', 'w'), indent=1)
