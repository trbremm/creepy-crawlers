"""Boards from one family only (board_diag.py: parts write the port in the reference's convention, 'normal', or swapped, 'inverted').
Random boards of 4-bit segments drawn from one family (>= 2 different parts), joined through ports; 40 boards per family and length.
  python board_family.py -> results/board_family.json"""
import os, sys, json, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import board as BD, wave2 as W2
d = json.load(open(f'{HERE}/results/board_diag.json'))['port']; P0 = BD.port()
fam = dict(normal=[k for k, v in d.items() if v['d0'] < .3 and v['d1'] < .3], inverted=[k for k, v in d.items() if v['d0'] > .8 and v['d1'] > .8 and v['sep'] > .8])
def load(k):
    f, kind, s = k.split('_'); net = W2.Vol(int(s)); net.load_state_dict(torch.load(f'{HERE}/runs/board_{f}_{kind}_s{s}.pt')['state']); return f, BD.params(net, True)
out = []; g = np.random.default_rng(11)
for name, ks in fam.items():
    pool = {k: load(k) for k in ks}; print(name, ks, flush=True)
    for n in (16, 32, 64):
        ex = []
        for i in range(40):
            while True:
                pick = [ks[j] for j in g.integers(0, len(ks), n // 4)]
                if len(set(pick)) > 1: break
            e, _ = BD.exact([P0] + [pool[k][1] for k in pick], [(j + 1, 4) for j in range(len(pick))], sum([[pool[k][0]] * 4 for k in pick], []), True, n, np.random.default_rng(i + n)); ex.append(e)
            out.append(dict(family=name, n=n, pick=pick, exact=e))
        ex = np.array(ex); print(f'{name:8s} {n} bits: >= 0.9 exact in {int((ex >= .9).sum())}/40 boards, median {np.median(ex):.2f}, lowest {ex.min():.2f}', flush=True)
json.dump(dict(families=fam, boards=out), open(f'{HERE}/results/board_family.json', 'w'), indent=1)
