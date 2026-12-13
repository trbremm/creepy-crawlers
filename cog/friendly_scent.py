"""Replay central scent through frozen strips, alongside equal-endpoint controls."""
import json
import subprocess
from pathlib import Path

import numpy as np
from change_pair import ChangePair, torch

torch.set_num_threads(1)
root = Path(__file__).resolve().parents[1]
runs = json.loads(subprocess.check_output(
    ["node", "pillbug/friendly-shelter.mjs", "--json"], cwd=root))
samples = np.array([r["scent"] for r in runs if r["history"]]).T
controls = np.full((146, 3), .5)
controls[:136] = [.3, .7, .5]
inputs = np.column_stack((samples[:146], controls))
for seed in (1, 2, 3):
    observer = ChangePair(inputs.shape[1], f"twoway_s{seed}")
    diff = np.stack([observer.step(x)[:, 2] for x in inputs])
    print("strip", seed, "pairs by body seed (closer, farther), then rise, fall, flat")
    for tick in (135, 138, 140, 141, 145):
        print(tick, *[f"{v:+.4f}" for v in diff[tick]])
