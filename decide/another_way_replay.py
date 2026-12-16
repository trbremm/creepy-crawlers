"""Replay held school checkpoints on recorded bug and tentacle histories."""
import json
from pathlib import Path

import numpy as np
import torch

from another_way_school import ROOT, rollout


def history(trace, dt, scale):
    step = round(.2 / dt)
    samples = trace[::step]
    evidence = 0.
    values = []
    for i, sample in enumerate(samples):
        delta = 0 if i == 0 else samples[i - 1]['distance'] - sample['distance']
        shortfall = np.clip(1 - max(delta, 0) / scale, 0, 1)
        evidence = .9 * evidence + .1 * shortfall
        values.append(float(evidence))
    return values


def main():
    bugpath = ROOT / 'decide/results/another_way_bug_trace_20261211.json'
    tentpath = ROOT / 'walk/results/tentacle_effort_observation_20261211T210718071Z.json'
    cases = []
    for row in json.loads(bugpath.read_text()):
        cases.append(dict(body='bug', case=row['kind'], id=row['seed'],
                          history=history(row['trace'], row['dt'], .1)))
    for index, row in enumerate(json.loads(tentpath.read_text())):
        cases.append(dict(body='tentacle', case='far' if row['farther'] else 'near', id=index,
                          history=history(row['trace'], .02, .01)))
    output = []
    for seed in (1, 2, 3):
        path = ROOT / f'decide/results/another_way_screen_s{seed}_20261211.pt'
        part = torch.load(path, map_location='cpu', weights_only=True)
        for case in cases:
            v = np.array(case['history'], dtype='float32')
            x = np.zeros((2, len(v), 2), dtype='float32')
            x[:, :, 1] = v
            x[1, :, 0] = 1
            with torch.no_grad():
                y = rollout(part, torch.from_numpy(x), 1., np.random.default_rng(600))
            n = min(6, len(v))
            output.append(dict(seed=seed, body=case['body'], case=case['case'], id=case['id'], ticks=len(v),
                               evidence=float(np.mean(v[-n:])), want_zero=float(y[0, -n:].mean()),
                               want_one=float(y[1, -n:].mean()), difference=float((y[1, -n:] - y[0, -n:]).mean())))
    path = ROOT / 'decide/results/another_way_body_replay_20261211.json'
    with path.open('x', encoding='utf-8') as f:
        json.dump(output, f, indent=1)
    for body, kind in sorted(set((r['body'], r['case']) for r in output)):
        rows = [r for r in output if r['body'] == body and r['case'] == kind]
        print(body, kind, 'cases', len(rows) // 3, 'per seed; evidence', round(np.mean([r['evidence'] for r in rows]), 3),
              'want difference', [round(np.mean([r['difference'] for r in rows if r['seed'] == s]), 3) for s in (1, 2, 3)], flush=True)


if __name__ == '__main__':
    main()
