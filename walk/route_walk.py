"""Organic scoring of the route rule (owner, 2026-12-06: a simple cognitive capability of navigating, not a true navigator).
  python route_walk.py  -> results/route_walk.json
A walker follows the frozen rule's read-out on 32 x 32 mazes (and 16 x 16). Plain: always the best side (a fixed read-out either arrives or
circles for ever). With a 'been here' trace: each visit to a cell lowers the score of stepping into it again by LAM (the fast 'empty for
now' idea applied to places just walked); the trace fades by 2% per step. Scores: gets there (within 6 x the shortest route + 20 steps),
stretch = steps walked / shortest route (mean and 90th percentile, for those that get there)."""
import os, sys, json
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import routeschool as R


def walks(lg, L, d, lam, rng, starts=20):
    lg = lg.cpu().numpy(); L = L.cpu().numpy(); B, n = lg.shape[0], lg.shape[2]; got, tot, st_ = 0, 0, []
    for b in range(B):
        cs = np.argwhere(d[b] > 0)
        for i in rng.permutation(len(cs))[:starts]:
            a = tuple(cs[i]); tot += 1; d0 = int(d[b][a]); tr = np.zeros((n, n))
            for st in range(6 * d0 + 21):
                if d[b][a] == 0: got += 1; st_.append(st / d0); break
                tr *= 0.98; tr[a] += 1.0; sc = lg[b, :, a[0], a[1]].copy()
                for k in range(4):
                    if L[b, k][a]: q = (a[0] + R.DX[k][0], a[1] + R.DX[k][1]); sc[k] -= lam * tr[q]
                k = int(sc.argmax()); a = (a[0] + R.DX[k][0], a[1] + R.DX[k][1])
    return dict(gets_there=got / tot, stretch=float(np.mean(st_)) if st_ else None, stretch90=float(np.percentile(st_, 90)) if st_ else None)


def main():
    out = {}
    for n, B, K in ((16, 60, 96), (32, 30, 96), (32, 30, 192)):
        rng = np.random.default_rng(999 + n); L, g, ok, d = R.batch(rng, n, B)
        for s in (1, 2, 3):
            net = R.Sheet().to(R.DEV); net.load_state_dict(torch.load(f'{HERE}/runs/route_{s}.pt', map_location=R.DEV)['state'])
            with torch.no_grad(): lg = net(L, g, K)
            for lam in (0.0, 1.0, 3.0):
                r = walks(lg, L, d, lam, np.random.default_rng(1)); out[f'n{n}_K{K}_seed{s}_lam{lam}'] = r
                print(f"{n} x {n}  K {K:3d}  rule {s}  trace {lam}:  gets there {r['gets_there']:.0%}  stretch {r['stretch']:.2f} (90th pct {r['stretch90']:.2f})", flush=True)
        # the logits' own scale differs between rules, so LAM is in units of the rule's score
    json.dump(out, open(f'{HERE}/results/route_walk.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
