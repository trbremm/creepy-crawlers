# Run from ribbon/tree: PAIR=1 PHASE=1 python analysis/pair_plain.py  (LOG 2026-12-07 21:24 / 21:57)
import os, sys, math, json; sys.path.insert(0, os.getcwd())
import numpy as np, torch
import twisttree as T, treevol as TV
torch.set_num_threads(1); out = {}
for tag in ('C s1', 'C s2', 'C s3', 'D s1', 'D s2', 'D s3'):
    arm, s = tag.split(); s = int(s[1]); suf = 'phase1_uniq1_pair' if arm == 'C' else 'phase1_dir0.25_uniq1_pair'
    T.DIR = 0.0 if arm == 'C' else 0.25
    net = TV.Vol(s); T.add_phase(net, s); net.load_state_dict(torch.load(f'runs/twist_hyp_a0.7_s{s}_{suf}.pt')['state']); T.make_paired(net)
    res = {}
    with torch.no_grad():
        for depth in (3, 4):
            n = 2 ** (depth + 1) - 1; L = 2 ** depth; S = 6 * depth
            bits = torch.tensor(np.array([[(i >> k) & 1 for k in range(L)] for i in range(2 ** L)]) if depth == 3 else np.random.default_rng(5).integers(0, 2, (2000, L)), dtype=torch.float64)
            f = torch.zeros(1, n, dtype=torch.long); y = T.targets(bits[None], f, depth)[0]
            p = (T.run_shapes(net, f, bits[None], depth, [S])[0][0] > 0).double()
            lev = torch.tensor([int(math.floor(math.log2(i + 1))) for i in range(n)]); height = depth - lev
            wrong = (p != y)
            row = {}
            for h in range(depth + 1):
                m = height == h
                row[f'h{h}'] = dict(off_wrong=float(wrong[:, m][y[:, m] == 0].double().mean()) if (y[:, m] == 0).any() else None,
                                    on_wrong=float(wrong[:, m][y[:, m] == 1].double().mean()))
            row['all_right'] = float((~wrong).all(-1).double().mean()); res[depth] = row
    out[tag] = res
    print(tag, ' | '.join(f"d{d} all {r['all_right']:.3f} " + ' '.join(f"h{h} off-wrong {r[f'h{h}']['off_wrong'] if r[f'h{h}']['off_wrong'] is None else round(r[f'h{h}']['off_wrong'],3)} on-wrong {r[f'h{h}']['on_wrong']:.3f}" for h in range(1, d + 1)) for d, r in res.items()))
json.dump(out, open('results/twist_pair_plain_errors.json', 'w'), indent=1)
