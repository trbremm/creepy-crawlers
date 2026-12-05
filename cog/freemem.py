"""School 3b: a free linear memory (32 units) must recall pokes at lags from NARROW (2-8) or WIDE (2-60). Usage: python freemem.py narrow|wide SEED"""
import sys, json, time, numpy as np, torch, torch.nn as nn
torch.set_num_threads(1); H, LMAX = 32, 60
kind, seed = sys.argv[1], int(sys.argv[2]); torch.manual_seed(seed); rng = np.random.default_rng(seed)
lags = list(range(2, 9)) if kind == 'narrow' else list(range(2, 61))
import os
if os.environ.get('INIT') == 'real': A = nn.Parameter(0.5 * torch.eye(H) + 0.01 * torch.randn(H, H))   # starts with no rotation at all
else: q, _ = torch.linalg.qr(torch.randn(H, H)); A = nn.Parameter(q * 0.9)
Bv = nn.Parameter(torch.randn(H) * 0.3)
R = nn.Parameter(torch.randn(LMAX + 1, H) * 0.1); c = nn.Parameter(torch.zeros(LMAX + 1))   # one linear read-out per lag
opt = torch.optim.Adam([A, Bv, R, c], 3e-3); t0 = time.time()
def run(poke):
    B, T = poke.shape; h = torch.zeros(B, H); hs = []
    for t in range(T): h = h @ A.T + poke[:, t, None] * Bv; hs.append(h)
    return torch.stack(hs, 1)   # B, T, H
for it in range(2000):
    poke = torch.tensor((rng.random((64, 100)) < 0.1).astype(np.float32)); hs = run(poke); loss = 0
    for L in rng.choice(lags, 6):
        lg = hs[:, L:] @ R[L] + c[L]; loss = loss + nn.functional.binary_cross_entropy_with_logits(lg, poke[:, :-L], pos_weight=torch.tensor(9.0))
    opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_([A, Bv, R, c], 1.0); opt.step()
out = dict(kind=kind, seed=seed)
with torch.no_grad():
    # recall at lags never trained (for narrow: a fresh read-out per lag, fitted on the frozen memory, so it asks "is it still in there?")
    trng = np.random.default_rng(5); poke = torch.tensor((trng.random((400, 140)) < 0.1).astype(np.float32)); hs = run(poke)
    rec = {}
    for L in (4, 20, 40, 60):
        X = hs[:, 70:].reshape(-1, H); y = poke[:, 70 - L:140 - L].reshape(-1)
        w = torch.linalg.lstsq(torch.cat([X, torch.ones(len(X), 1)], 1), y[:, None]).solution
        pr = (torch.cat([X, torch.ones(len(X), 1)], 1) @ w)[:, 0]
        best = 0
        for th in np.linspace(0.05, 0.6, 12):
            p = pr > th; t = y > 0.5; best = max(best, 0.5 * (float((p & t).sum() / t.sum()) + float((~p & ~t).sum() / (~t).sum())))
        rec[f'lag {L}'] = round(best, 3)
    out['recall (fresh linear read-out, balanced %)'] = rec
    ev = torch.linalg.eigvals(A); mag = ev.abs(); ang = ev.angle().abs()
    out['eigen'] = dict(complex_pairs=int((ang > 0.05).sum()) // 2, median_size=round(float(mag.median()), 3), sizes_above_0_95=int((mag > 0.95).sum()),
                        distinct_periods_steps=sorted(set(round(float(2 * np.pi / a), 1) for a in ang if a > 0.05))[:20])
out['secs'] = round(time.time() - t0); print(json.dumps(out), flush=True); json.dump(out, open(f'res_freemem_{kind}{"_realinit" if os.environ.get("INIT") == "real" else ""}_{seed}.json', 'w'))
