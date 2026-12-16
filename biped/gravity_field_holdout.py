"""Fresh poses and placements for pre-screened neural gravity fields."""
import json
import sys
from pathlib import Path
import numpy as np
import torch
from gravity_field_school import data, run, fp, ROOT

seeds = [int(x) for x in sys.argv[1:]]
assert seeds, 'provide the passing screen seeds'
x, y = data(186551, 128)
rows = []
with torch.no_grad():
    for seed in seeds:
        checkpoint = torch.load(ROOT / f'biped/results/gravity_field_long_s{seed}_20261211.pt', weights_only=True)
        part = fp.FieldPart(0, checkpoint['sheets'], checkpoint['H'])
        part.load_state_dict(checkpoint['state']); part.requires_grad_(False)
        for density in (.5, 1., 2., 3.):
            for draw in (31, 59, 83):
                pred = run(part, x, density, np.random.default_rng(draw + int(density * 100)))[:, -1]
                err = (pred - y) * 50.
                rows.append(dict(seed=seed, density=density, draw=draw,
                                 rmse_nm=float(torch.sqrt((err**2).mean())), max_nm=float(err.abs().max())))
path = Path(__file__).parent / 'results/gravity_field_fresh_holdout_20261211.json'
with path.open('x', encoding='utf-8') as f: json.dump(rows, f, indent=1)
print(json.dumps(rows, indent=1))
