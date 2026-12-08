"""Interpolator volume between two parts (owner, 2026-12-08: "Would an interpolator volume work?"; design LOG 2026-12-08 11:40).
Between part A and part B, k bridge slices whose parameters blend from A's slice to B's (no training). B's points are matched to A's by
place first (both sorted by angle, best cyclic shift). Parts: fieldport.py dip parts, joined with no port.
  CODE=dip python interp.py   -> results/interp_pairs_<code>.json"""
import os, sys, json, math
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fieldport as F


def match(A, B):
    """reorder B's points to sit on A's: sort both by angle, best cyclic shift by summed place distance"""
    K = F.K; ia, ib = torch.argsort(torch.remainder(A['th'], 2 * math.pi)), torch.argsort(torch.remainder(B['th'], 2 * math.pi)); best = None
    xy = lambda P, i: torch.stack([P['r'][i] * torch.cos(P['th'][i]), P['r'][i] * torch.sin(P['th'][i]), P['z'][i]], 1)
    for s in range(K):
        jb = torch.roll(ib, s); d = (xy(A, ia) - xy(B, jb)).norm(dim=1).sum()
        if best is None or d < best[0]: best = (d, jb)
    perm = torch.empty(K, dtype=torch.long); perm[ia] = best[1]
    return {k: (v[perm] if v.dim() and v.shape[0] == K else v) for k, v in B.items()}


def blend(A, B, a):
    out = {k: (1 - a) * A[k] + a * B[k] for k in A}
    dth = torch.remainder(B['th'] - A['th'] + math.pi, 2 * math.pi) - math.pi; out['th'] = A['th'] + a * dth
    return out


def main():
    code = F.CODE; pool = {}
    for job in ('body', 'invert'):
        for s in (1, 2, 3):
            fn = f'field_{code}_{job}_s{s}'
            if json.load(open(f'{HERE}/results/{fn}.json'))['test']['alone_12']['followed'] == 1.0: pool[(job, s)] = F.load(fn, s)
    res = []
    for k in (0, 2, 4):
        for a in pool:
            for b in pool:
                if a == b: continue
                Bm = match(pool[a], pool[b]); Ps = [pool[a], pool[b]] + [blend(pool[a], Bm, (i + 1) / (k + 1)) for i in range(k)]
                pieces = [(0, 6, a[0])] + [(2 + i, 1, 'body') for i in range(k)] + [(1, 6, b[0])]
                r = F.score(Ps, pieces, False, np.random.default_rng(3), B=32); res.append(dict(k=k, a=f'{a[0]}{a[1]}', b=f'{b[0]}{b[1]}', same_job=a[0] == b[0], **r))
        e = [x for x in res if x['k'] == k]
        for sj in (True, False):
            ee = [x for x in e if x['same_job'] == sj]
            print(f"k={k} {'same job' if sj else 'mixed jobs'}: {len(ee)} pairs; phase-free 1.00 in {sum(x['followed_pf'] == 1 for x in ee)}, strict 1.00 in {sum(x['followed'] == 1 for x in ee)}, median tail amp {np.median([x['amp_tail'] for x in ee]):.2f}", flush=True)
        print(f"k={k} all: phase-free {sum(x['followed_pf'] == 1 for x in e)}/{len(e)}, strict {sum(x['followed'] == 1 for x in e)}/{len(e)}", flush=True)
    fn = f'{HERE}/results/interp_pairs_{code}.json'
    while os.path.exists(fn): fn = fn.replace('.json', '_r.json')
    json.dump(res, open(fn, 'w'), indent=1)


if __name__ == '__main__':
    main()
