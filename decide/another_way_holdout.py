"""Fresh post-selection test of passing longer reconsideration checkpoints."""
import json
import sys

import numpy as np
import torch
from another_way_school import ROOT, examples, rollout, target

seeds = [int(s) for s in sys.argv[1:]]
assert seeds, 'Provide only checkpoints selected by the predeclared screen'
rows = []
for seed in seeds:
    part = torch.load(ROOT / f'decide/results/another_way_long_s{seed}_20261211.pt', weights_only=True)
    x = examples(np.random.default_rng(952113), 256, 64)
    paired = torch.zeros(4, 64, 2)
    paired[0, :, :] = torch.tensor([1., 1.])
    paired[1, :, :] = torch.tensor([0., 1.])
    paired[2, :, :] = torch.tensor([1., 0.])
    paired[3, :32, :] = torch.tensor([1., 1.])
    paired[3, 32:, :] = torch.tensor([1., 0.])
    for m in (.5, 1., 2., 3.):
        with torch.no_grad():
            y = rollout(part, x, m, np.random.default_rng(919 + int(m * 10)))
            p = rollout(part, paired, m, np.random.default_rng(1919 + int(m * 10)))
        rows.append(dict(seed=seed, density=m,
                         rmse=float(torch.sqrt(((y[:, 4:] - target(x)[:, 4:]) ** 2).mean())),
                         high=float(p[0, -8:].mean()), no_want=float(p[1, -8:].mean()),
                         no_evidence=float(p[2, -8:].mean()), released=float(p[3, -8:].mean())))
path = ROOT / 'decide/results/another_way_holdout_20261211.json'
with path.open('x', encoding='utf-8') as f:
    json.dump(rows, f, indent=1)
print(json.dumps(rows, indent=1))
