"""Reviewer: sums with a LONG carry chain (random sums have short ones). One generating pair (1+1), then L pairs that pass a carry on (1+0 or 0+1), then a stopping pair (0+0);
the rest random. The chain starts at a random place, so it often runs across the join where the loop closes (and across the seam, if there is one).
   python review_long.py <plain|seam_half|seam_mirror> <n>"""
import os, sys, json
os.environ.setdefault('D', '1'); os.environ.setdefault('AXIS', '1'); os.environ['GEO'] = 'cyl_loop'
import numpy as np, torch
import review_check as CK
W2, MA = CK.W2, CK.MA
which, n = sys.argv[1], int(sys.argv[2]); rng = np.random.default_rng(777 + n); out = []
with torch.no_grad():
    for seed in (1, 2, 3):
        net = W2.Vol(seed)
        if which == 'plain': net.load_state_dict(torch.load(f'{CK.RIB}/runs/modadd_cyl_loop_D1_A1_s{seed}.pt')['state']); CK.OP['joins'] = (); flips = set()
        else: net.load_state_dict(torch.load(f'{CK.RIB}/runs/twistadd_inv_{which}_s{seed}.pt')['state']); CK.OP['kind'] = which; CK.OP['joins'] = (0,); flips = {0}
        for L in sorted({l for l in (0, 8, 16, 32, 62, n - 2) if l <= n - 2}):
            A = rng.integers(0, 2, (100, n)); B = rng.integers(0, 2, (100, n))
            if L:
                for i in range(100):
                    st = int(rng.integers(n)); A[i, st] = B[i, st] = 1
                    for k in range(1, L + 1): t = (st + k) % n; A[i, t] = int(rng.integers(2)); B[i, t] = 1 - A[i, t]
                    t = (st + L + 1) % n; A[i, t] = B[i, t] = 0
            res = {}
            for mult in (3, 6):
                p = (MA.run(net, torch.tensor(np.stack([A, B], -1)), n, [mult * n])[0] > 0).numpy().astype(int); good = tot = 0
                for i in range(100):
                    s, k = CK.looped_sum(A[i], B[i], flips)
                    if s is not None: tot += 1; good += int((p[i] == np.array(s)).all())
                res[mult] = (good, tot)
            out.append(dict(which=which, n=n, seed=seed, chain=L, settle3=res[3], settle6=res[6])); print(f'{which:11s} {n:3d} bits seed {seed} | carry chain {L:3d} | exact after 3 steps per slice {res[3][0]}/{res[3][1]} | after 6 per slice {res[6][0]}/{res[6][1]}', flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', f'review_long_{which}_{n}.json'), 'w'))
