"""Where along the loop do hybrid errors sit? Per-slice bit error of `half` hybrids at 32 bits (A owns slices 8-23; seam at join 0),
averaged over 40 random non-self ordered pairs from results/hybrid.json, and the error right after each boundary when the carry into it is 1 vs 0.
  python hybrid_profile.py -> results/hybrid_profile.json"""
import os, sys, json, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hybrid as H, modadd as MA, seamfun as SF
R = [r for r in json.load(open(f'{HERE}/results/hybrid.json')) if r['kind'] != 'self']; g = np.random.default_rng(0); pick = [R[i] for i in g.choice(len(R), 40, replace=False)]
n = 32; x, _ = MA.batch(np.random.default_rng(999 + n), 200, n); A, Bb = x[..., 0].numpy(), x[..., 1].numpy()
s0, s1, ok0, ok1 = SF.predict(A, Bb, [0], 'not'); want = np.where(ok0[:, None], s0, s1)
# carry INTO each slice for the designed answer (start carry chosen as in predict)
cin = np.zeros((200, n), int); c = np.where(ok0, 0, 1)
for t in range(n):
    if t == 0: c = 1 - c                                                     # seam at join 0: carry from the top is turned over entering slice 0
    cin[:, t] = c; v = A[:, t] + Bb[:, t] + c; c = v // 2
P = {}; err = []; out = []
for r in pick:
    for k in (r['A'], r['B']):
        if k not in P: P[k] = H.load(H.VOLS[k][0])
    p = (H.run((P[r['A']], P[r['B']]), H.arrangement('half', n), x, n, 3 * n) > 0).numpy().astype(int); e = (p != want); err.append(e.mean(0))
    out.append(dict(A=r['A'], B=r['B'], kind=r['kind'], per_slice=e.mean(0).round(4).tolist(),
                    after_BA_c1=float(e[cin[:, 8] == 1, 8].mean()), after_BA_c0=float(e[cin[:, 8] == 0, 8].mean()), after_AB_c1=float(e[cin[:, 24] == 1, 24].mean()), after_AB_c0=float(e[cin[:, 24] == 0, 24].mean())))
m = np.mean(err, 0); print('per-slice bit error (A owns 8-23):'); print(' '.join(f'{t}:{v:.3f}' for t, v in enumerate(m)))
for key in ('after_BA_c1', 'after_BA_c0', 'after_AB_c1', 'after_AB_c0'): print(key, round(float(np.mean([o[key] for o in out])), 3))
json.dump(dict(mean_per_slice=m.round(4).tolist(), pairs=out), open(f'{HERE}/results/hybrid_profile.json', 'w'), indent=1)
