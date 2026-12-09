"""Where a chooser loses 'kept': late settle or switching? python neurons/diag.py <run name> [N] [m]"""
import os, sys, math, json, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import chooser_school as CS
name = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 16; m = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
p = torch.load(f'{HERE}/runs/{name}.pt'); F, Y = CS.episodes(96, N, np.random.default_rng(777 + N))
with torch.no_grad(): o = CS.run(p, F, N, m, np.random.default_rng(778 + N))
col = 2 * math.pi / N; res = {s: [] for s in (8, 12, 16, 20)}; sw = []; lit = []
for j in range(CS.NSC):
    t0 = j * (CS.TON + CS.TOFF); at = CS.arrow(o[:, t0:t0 + CS.TON])
    for b in range(96):
        c = np.array([a for a, _ in Y[b][j]])
        if len(c) < 2: continue
        g = torch.atan2(at[b, :, 1], at[b, :, 0]).numpy(); d = np.abs(np.remainder(c[:, None] - g[None] + np.pi, 2 * np.pi) - np.pi)
        near = np.where(d.min(0) < 0.5 * col, d.argmin(0), -1)
        for s in res: res[s].append(bool((near[s:] == near[-1]).all() and near[-1] >= 0))
        seq = [v for v in near[8:]]; sw.append(sum(1 for a, b2 in zip(seq, seq[1:]) if a != b2))
        lit.append(int((o[b, t0 + CS.TON - 1] > 0.5 * o[b, t0 + CS.TON - 1].max()).sum()))
print(name, 'ties: kept from tick', {s: round(float(np.mean(v)), 2) for s, v in res.items()}, 'median changes of nearest peak 8..30:', float(np.median(sw)),
      'mean changes', round(float(np.mean(sw)), 1), 'columns lit >half max at end (median):', float(np.median(lit)))
fr = {0.5: [], 1.0: []}; first = []
for j in range(CS.NSC):
    t0 = j * (CS.TON + CS.TOFF); at = CS.arrow(o[:, t0:t0 + CS.TON])
    for b in range(96):
        c = np.array([a for a, _ in Y[b][j]])
        if len(c) < 2: continue
        g = torch.atan2(at[b, :, 1], at[b, :, 0]).numpy(); d = np.abs(np.remainder(c[:, None] - g[None] + np.pi, 2 * np.pi) - np.pi) / col
        k = d[:, -1].argmin()
        for tol in fr: fr[tol].append(float((d[k, 8:] < tol).mean()))
        ok = np.where(d[k] < 0.5)[0]; first.append(int(ok[0]) if len(ok) else 99)
print(' share of ticks 8..30 on the final pick: within 0.5 col', round(np.mean(fr[0.5]), 2), 'within 1 col', round(np.mean(fr[1.0]), 2),
      '| first tick on it: median', np.median(first), 'share settled by tick 8:', round(float(np.mean(np.array(first) <= 8)), 2))
