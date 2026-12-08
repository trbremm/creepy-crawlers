# Run from ribbon/tree: PAIR=1 PHASE=1 python analysis/pair_combo.py  (LOG 2026-12-07 21:24 / 21:57)
import os, sys, math, json; sys.path.insert(0, os.getcwd())
import numpy as np, torch
import twisttree as T, treevol as TV
torch.set_num_threads(1); out = {}; K = T.K; M = K // 2
for tag in ('C s1', 'C s2', 'C s3', 'D s1', 'D s2', 'D s3'):
    arm, s = tag.split(); s = int(s[1]); suf = 'phase1_uniq1_pair' if arm == 'C' else 'phase1_dir0.25_uniq1_pair'
    T.DIR = 0.0 if arm == 'C' else 0.25
    net = TV.Vol(s); T.add_phase(net, s); net.load_state_dict(torch.load(f'runs/twist_hyp_a0.7_s{s}_{suf}.pt')['state']); T.make_paired(net)
    with torch.no_grad():
        P = T.phase_P(net); anti = float(torch.dot(P[:M], P[M:]) / (P[:M].norm() * P[M:].norm()))
        rho = 0.6 * torch.sigmoid(net.rho[:M]); phi = torch.remainder(net.phi[:M] + math.pi, 2 * math.pi) - math.pi
        depth = 3; n = 15; rng = np.random.default_rng(7); Pn = 200
        f = T.flips(rng, Pn, depth); bits = torch.tensor(rng.integers(0, 2, (Pn, 8, 8)), dtype=torch.float64); y = T.targets(bits, f, depth)
        p = (T.run_shapes(net, f, bits, depth, [18])[0] > 0).double()
        # height-2 nodes 1, 2 (children 3,4 / 5,6) and root 0 (children 1, 2): by (child value, edge twist) for both children
        cnt = {}
        for node in (0, 1, 2):
            c1, c2 = 2 * node + 1, 2 * node + 2
            for a in range(Pn):
                for b in range(8):
                    key = ('root' if node == 0 else 'h2', tuple(sorted([(int(y[a, b, c1]), int(f[a, c1])), (int(y[a, b, c2]), int(f[a, c2]))])))
                    w = cnt.setdefault(key, [0, 0]); w[0] += 1; w[1] += int(p[a, b, node] != y[a, b, node])
    rows = sorted((k, v) for k, v in cnt.items() if v[1] > 0)
    out[tag] = dict(P=P.tolist(), anti_cos=anti, rho=rho.tolist(), phi=phi.tolist(), errors={f'{k[0]} {k[1]}': v for k, v in cnt.items()})
    print(f"{tag}: cos(P[:4], P[4:]) {anti:+.2f}  P {' '.join(f'{v:+.2f}' for v in P.tolist())}  phi {' '.join(f'{v:+.2f}' for v in phi.tolist())}")
    print('   wrong (node, ((value, twist) of children)): ' + '; '.join(f'{k[0]} {k[1]} {v[1]}/{v[0]}' for k, v in rows))
json.dump(out, open('results/twist_pair_combos.json', 'w'), indent=1)
