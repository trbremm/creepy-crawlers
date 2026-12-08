"""Same trained AND/OR volumes, depth 7, settled longer (no training): are the curved volume's errors a matter of time?"""
import os, sys, json
import numpy as np, torch
os.environ['TASK'] = 'andor'; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
out = []
for geo, a in (('hyp', '0.7'), ('flat', '0.7')):
    os.environ['GEO'] = geo; os.environ['ALPHA'] = a
    for m in [k for k in list(sys.modules) if k in ('treevol', 'geom')]: del sys.modules[m]
    import treevol as TV
    for s in (1, 2, 3):
        net = TV.Vol(s); net.load_state_dict(torch.load(f'{HERE}/runs/tree_{geo}_a{a}_s{s}_andor.pt')['state'])
        rng = np.random.default_rng(999); tr = TV.Tree(7); bits = torch.tensor(rng.integers(0, 2, (200, 128)), dtype=torch.float64); ops = TV.gates(tr, 200, rng); y = TV.targets_andor(tr, bits, ops)
        with torch.no_grad(): ls = net.run(tr, bits, [42, 84, 168], ops=ops)
        r = [(float(((l > 0).double() == y).all(1).double().mean()), float(((l > 0).double() == y).double().mean())) for l in ls]
        print(f'{geo} {a} seed {s} | depth 7, every node right / nodes right after 42, 84, 168 steps: ' + ' | '.join(f'{x:.2f} / {z:.3f}' for x, z in r), flush=True); out.append(dict(geo=geo, alpha=a, seed=s, steps=[42, 84, 168], all_nodes=[x for x, z in r], nodes=[z for x, z in r]))
json.dump(out, open(HERE + '/results/andor_longer_settling.json', 'w'), indent=1)
