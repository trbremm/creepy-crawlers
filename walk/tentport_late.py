"""Post-hoc check (2026-12-08, not predicted): in the port boards, a port that comes on 0.4 s late is held far more often than one on
from the start (16 segments: 91-95% against 70-75%). Is that the arm (curling while the hand still holds the object) or the parts?
  python tentport_late.py   -> results/feel/tport_late.json
Arms, 300 test touches (as the boards), 16 and 24 segments: the exact rule with the true touch, starting at 0 / 0.2 / 0.4 / 0.6 s;
the tracking receivers (TAG _trk) fed each sender seed's port from 0.4 s (the full ported board, late)."""
import os, sys, json
os.environ.setdefault('TAG', '_trk')
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tentport as T, tentcomb as C, tentfeel as F, torch


class LateRule:
    def __init__(self, I, on): self.r, self.on = C.ScaleRule(I), on

    def __call__(self, W, own, P, t): return self.r(W, own, P, t) if t >= self.on else F.acts_for(np.zeros(F.N), W)


def job(args):
    n, what = args; C.set_n(n); torch.set_num_threads(1); ps = C.touches(n, 300, 77_700 + n); out = {}
    if what == 'rule':
        for s in (0.0, 0.2, 0.4, 0.6): out[f'rule_on_{s}s'] = T._held(ps, lambda i: LateRule(ps[i], int(round(s / F.DTT))))
    else:
        b = what; net = T.Net(); net.load_state_dict(torch.load(f'{HERE}/runs/tport_bend_{b}_trk.pt'))
        for g in (1, 2, 3):
            Q = T.sender_port(n, g, ps); out[f'b{b}_school_{g}_late'] = T._held(ps, lambda i: T.PortCell(net, T.Schedule(n, Q[i], on=int(0.4 / F.DTT))))
    return f'n{n}_{what}', out


if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(4) as pool: res = dict(pool.map(job, [(n, w) for n in (16, 24) for w in ('rule', 1, 2, 3)]))
    for k, v in res.items(): print(k, json.dumps({a: round(b['held'], 3) for a, b in v.items()}), flush=True)
    json.dump(res, open(f'{T.OUT}/tport_late.json', 'w'), indent=1)
