"""Record forward-only frozen bug histories for reconsideration replay."""
import json
import os
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'library'))
os.environ.setdefault('BEND', 'leaky')
os.environ.setdefault('FOLLOW', 'follow_chain_avg_s3')
import reverse as rev

rows = []
for k, kind in enumerate(('pocket', 'wedge', 'tight')):
    for j in range(2):
        seed = 62000 + 100 * k + j
        world, target = rev.scene(kind, np.random.default_rng(seed), 12)
        bug = rev.Bug('B', 12, world, seed + 100000)
        trace = []
        for tick in range(round(8 / rev.C.DT)):
            head, eye, feel = bug.senses(target)
            dist = float(np.linalg.norm(head - target))
            trace.append(dict(tick=tick, distance=dist, speed=float(bug.vf),
                              contact=bool(bug.e.touch.any())))
            if dist < 1.5:
                break
            bug.step(eye, 1.0, 1.0)
        rows.append(dict(kind=kind, seed=seed, dt=rev.C.DT, trace=trace))
        print(kind, seed, len(trace), flush=True)
path = ROOT / 'decide' / 'results' / 'another_way_bug_trace_20261211.json'
with path.open('x', encoding='utf-8') as f:
    json.dump(rows, f, indent=1)
