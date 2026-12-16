"""Frozen 1x shelf reaction used by the live-body probes."""
import json
import math
import numpy as np
import torch
from another_way_school import ROOT, dn
import port as pt


class Reaction:
    def __init__(self, seed):
        part = torch.load(ROOT / f'library/parts/nangle_avg_s{seed}.pt', weights_only=True)
        self.net = dn.DenseStrip([None, part, part], 1., True, np.random.default_rng(42), sigma=0)
        self.state = self.net.zeros(1)
        self.history = 0.
        self.prev_distance = None
        self.previous_want = 0.

    def step(self, distance, scale, want=1.):
        delta = 0. if self.prev_distance is None else self.prev_distance - distance
        self.prev_distance = distance
        self.history = .9 * self.history + .1 * np.clip(1 - max(delta, 0) / scale, 0, 1)
        with torch.no_grad():
            self.state, arrows = self.net.step(self.state, torch.tensor([[[self.history, 0.]]], dtype=torch.float32))
        x, y = arrows[0, 1].tolist()
        out = self.previous_want * x / max(math.hypot(x, y), 1e-8)
        self.previous_want = want
        return float(out)


def export():
    values = {}
    for seed in (1, 2):
        r = Reaction(seed); a = r.net
        values[seed] = dict(alpha=pt.ALPHA, W=a.W.tolist(), A=a.A.tolist(), base=a.base.tolist(),
            isf=a.isf.tolist(), fw=a.fw[:, 0, 0].tolist(), rd=a.rd.tolist(), sl=a.sl.tolist())
    path = ROOT / 'decide/results/another_way_live_parts_20261211.json'
    with path.open('x', encoding='utf-8') as f: json.dump(values, f)
    print(path)


if __name__ == '__main__':
    export()
