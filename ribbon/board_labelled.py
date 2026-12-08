"""Labelled-port parts (board.py LABEL=1): which convention do they write at the port (as board_diag.py), and do random boards of them work?
Parts used for boards: those >= 95% exact at 8 bits. 40 random boards of 4-bit segments (>= 2 different parts) per length, through ports.
Also boards mixing labelled parts with the normal family of the unlabelled run (add ported s1, sub ported s2).
  python board_labelled.py -> results/board_labelled.json"""
import os, sys, json, numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import board as BD, wave2 as W2, board_diag as DG
P0 = BD.port(); r0, r1, _, _ = DG.port_states([P0, P0], 'add'); sep = float(np.linalg.norm(r1 - r0)); out = dict(port={}, boards=[])
def load(f, kind, s):
    net = W2.Vol(s); net.load_state_dict(torch.load(f'{HERE}/runs/board_{f}_{kind}_s{s}.pt')['state']); return f, BD.params(net, True)
lab = {}
for f in ('add', 'sub'):
    for s in (1, 2, 3):
        k = f'{f}_labelled_{s}'; t = json.load(open(f'{HERE}/results/board_{f}_labelled_s{s}.json'))['test']; fn, p = load(f, 'labelled', s)
        m0, m1, _, _ = DG.port_states([P0, p], f); out['port'][k] = dict(alone8=t['alone_8'], sep=float(np.linalg.norm(m1 - m0)) / sep, d0=float(np.linalg.norm(m0 - r0)) / sep, d1=float(np.linalg.norm(m1 - r1)) / sep)
        print(k, {a: round(b, 2) for a, b in out['port'][k].items()}, flush=True)
        if t['alone_8'] >= .95: lab[k] = (fn, p)
normal = {'add_ported_1': load('add', 'ported', 1), 'sub_ported_2': load('sub', 'ported', 2)}
g = np.random.default_rng(21)
for setname, pool in (('labelled', lab), ('labelled + normal family', {**lab, **normal})):
    ks = list(pool)
    for n in (16, 32, 64):
        ex = []
        for i in range(40):
            while True:
                pick = [ks[j] for j in g.integers(0, len(ks), n // 4)]
                if len(set(pick)) > 1: break
            e, _ = BD.exact([P0] + [pool[k][1] for k in pick], [(j + 1, 4) for j in range(len(pick))], sum([[pool[k][0]] * 4 for k in pick], []), True, n, np.random.default_rng(i + n)); ex.append(e)
            out['boards'].append(dict(set=setname, n=n, pick=pick, exact=e))
        ex = np.array(ex); print(f'{setname:26s} {n} bits: >= 0.9 exact in {int((ex >= .9).sum())}/40 boards, median {np.median(ex):.2f}, lowest {ex.min():.2f}', flush=True)
json.dump(out, open(f'{HERE}/results/board_labelled.json', 'w'), indent=1)
