# Ideal-ish observer: for each channel, the best lag's count of (poke at t-L, flash at t), lags 1..80; pick the channel with the larger peak
# (minus its expected chance count). Tells how hard each test is, apart from any lobe.
import numpy as np, corr
rng = np.random.default_rng(4242)
for name, kw in {'in range (delay 2-8)': dict(), 'delay 12-16': dict(dmin=12, dmax=16), 'delay 40-60 (160 steps)': dict(dmin=40, dmax=60, T=160), 'weak link 60%': dict(link=0.6)}.items():
    x, y = corr.batch(rng, 2000, **kw); T = x.shape[1]; ok = 0
    for b in range(2000):
        p, A, B = x[b, :, 0], x[b, :, 1], x[b, :, 2]; best = []
        for ch in (A, B):
            sc = [];
            for L in range(1, min(80, T - 1)):
                c = (p[:T - L] * ch[L:]).sum(); e = p[:T - L].sum() * ch[L:].mean(); sc.append((c - e) / np.sqrt(e + 1))
            best.append(max(sc))
        ok += (best[0] > best[1]) == bool(y[b])
    print(f'{name}: ideal-ish observer {ok / 2000:.3f}')
