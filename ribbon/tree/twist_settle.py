"""Does the twisted tree's root error go away with longer settling? (LOG 2026-12-07 17:29 runs) Trained volumes, no retraining; every-node-right
and root at settle counts 6, 12, 24 x depth; same 200 trees per depth as each other (seed 999).  GEO=hyp python twist_settle.py -> results/twist_settle_<geo>.json"""
import os, sys, json, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import twisttree as T, treevol as TV
out = {}
with torch.no_grad():
    for s in (1, 2, 3):
        net = TV.Vol(s); net.load_state_dict(torch.load(f'{HERE}/runs/twist_{T.GEO}_a0.7_s{s}.pt')['state']); rng = np.random.default_rng(999)
        for depth in (3, 4, 5):
            f = T.flips(rng, 20, depth); bits = torch.tensor(rng.integers(0, 2, (20, 10, 2 ** depth)), dtype=torch.float64); y = T.targets(bits, f, depth)
            St = [6 * depth, 12 * depth, 24 * depth]; ls = T.run_shapes(net, f, bits, depth, St)
            r = [(float(((l > 0).double() == y).all(-1).double().mean()), float(((l[..., 0] > 0).double() == y[..., 0]).double().mean())) for l in ls]
            out[f's{s}_d{depth}'] = dict(steps=St, all_root=r); print(f's{s} depth {depth}: ' + '  '.join(f'S={a}: all {b:.3f} root {c:.3f}' for a, (b, c) in zip(St, r)), flush=True)
json.dump(out, open(f'{HERE}/results/twist_settle_{T.GEO}.json', 'w'), indent=1)
