"""Matched histories for seven slices. Run python cog/doppler_history.py."""
from itertools import product
import json
from pathlib import Path

import numpy as np
from doppler_roll import replay

suffix = np.array(list(product((-1, 1), repeat=7))).T
prefix = np.ones_like(suffix)
votes = np.block([[prefix, -prefix], [suffix, suffix], [suffix, suffix]])
results = {}
for seed in (1, 2, 3):
    part = f"twoway_s{seed}"
    left, right = np.hsplit(replay(part, 7, votes)[7:], 2)
    changes = np.sign(left) != np.sign(right)
    flips = changes.sum(axis=1).tolist()
    examples = np.flatnonzero(changes[6])
    example = None
    if len(examples):
        j = int(examples[0])
        example = dict(suffix=suffix[:, j].tolist(), after_up=float(left[6, j]),
                       after_down=float(right[6, j]))
    results[part] = dict(flips=flips, example=example)
    print(part, results[part])
Path(__file__).with_suffix(".json").write_text(json.dumps(results, indent=2) + "\n")
