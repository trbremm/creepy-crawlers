"""Isolated field school for wanting, motor effort and sensed movement.

Scenario labels are training targets only; no classifier or shortfall
formula is part of the deployed neural update.
"""
import argparse
import json
from pathlib import Path
import sys
import time

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'library'))
import fieldpart as fp

torch.set_num_threads(1)
CASES = ('blocked', 'no_want', 'hold', 'idle', 'free', 'slow')


def examples(rng, per_case=8, ticks=32):
    batch = len(CASES) * per_case
    x = np.zeros((batch, ticks, 3, 2), dtype=np.float32)
    y = np.zeros((batch, ticks), dtype=np.float32)
    kinds = []
    for i in range(batch):
        kind = CASES[i // per_case]; kinds.append(kind)
        direction = 1 if i % 2 else -1
        initial = rng.uniform(-.12, .12)
        distance = rng.uniform(.55, .7)
        command = direction * rng.uniform(.65, .9)
        resistance = -direction * rng.uniform(.55, .85)
        want = 0 if kind == 'no_want' else rng.uniform(.8, 1.)
        position = initial
        for t in range(ticks):
            on = t >= 6
            goal = initial if not on or kind in ('hold', 'idle') else initial + direction * distance
            cmd = command if on and kind != 'idle' else 0.
            velocity = direction * (rng.uniform(.027, .035) if kind == 'free' else rng.uniform(.009, .014) if kind == 'slow' else 0.) if on else 0.
            if on: position += velocity
            load = resistance if on and kind in ('blocked', 'no_want', 'hold') else -.3 * direction if on and kind == 'slow' else 0.
            x[i, t] = [[want, cmd], [goal, position], [velocity, load]]
            if kind == 'blocked' and on:
                # Teacher signal only: scenario is never an input to the part.
                y[i, t] = min(1., (t - 6) / 8) * want
    return torch.from_numpy(x), torch.from_numpy(y), kinds


def run(part, x, density, rng):
    strip = fp.CloudStrip([None, part, None, part, None], density, rng, sigma=.05)
    h = strip.zeros(len(x)); outputs = []
    for t in range(x.shape[1]):
        h, arrows = strip.step(h, x[:, t]); outputs.append(arrows[:, 1, 0])
    return torch.stack(outputs, 1)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--seed', type=int, required=True)
    ap.add_argument('--steps', type=int, default=800); args = ap.parse_args()
    torch.manual_seed(args.seed); rng = np.random.default_rng(5500 + args.seed)
    model = fp.FieldPart(args.seed); opt = torch.optim.Adam(model.parameters(), lr=.01)
    start = time.time()
    for step in range(args.steps):
        x, y, _ = examples(rng, 4)
        target = torch.cat([y[:, :1], y[:, :-1]], 1)
        density = 1. if step < 100 else float(rng.choice([.5, 1., 2., 3.]))
        out = run(model, x, density, rng)
        loss = ((out - target) ** 2).mean()
        opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.)
        opt.step()
        if (step + 1) % 200 == 0:
            print(f'seed {args.seed} step {step+1} loss {loss.item():.4f} s {time.time()-start:.1f}', flush=True)
    scores = {}
    with torch.no_grad():
        for density in (.5, 1., 2., 3.):
            x, _, kinds = examples(np.random.default_rng(10107), 40)
            out = run(model, x, density, np.random.default_rng(820 + int(density * 10)))
            groups = {}
            for kind in CASES:
                ids = [i for i, v in enumerate(kinds) if v == kind]
                groups[kind] = dict(late=float(out[ids, -6:].mean()), prelude=float(out[ids, :6].mean()),
                                    late_negative=float(out[ids[::2], -6:].mean()),
                                    late_positive=float(out[ids[1::2], -6:].mean()))
            scores[str(density)] = groups
    def passes(m):
        g = scores[str(m)]
        return (min(g['blocked']['late_negative'], g['blocked']['late_positive']) >= .65 and
                all(max(abs(g[c]['late_negative']), abs(g[c]['late_positive'])) <= .25 for c in CASES if c != 'blocked') and
                all(abs(g[c]['prelude']) <= .25 for c in CASES))
    ready = all(passes(m) for m in (1., 2., 3.))
    path = ROOT / f'decide/results/struggle_field_s{args.seed}_20261211'
    if path.with_suffix('.json').exists() or path.with_suffix('.pt').exists(): raise FileExistsError(path)
    torch.save(dict(state=model.state_dict(), sheets=model.L, H=model.H), path.with_suffix('.pt'))
    path.with_suffix('.json').write_text(json.dumps(dict(seed=args.seed, steps=args.steps, scores=scores, ready=ready,
        status='synthetic isolated screen; no embodied sensor or action'), indent=2)+'\n')
    print(json.dumps(dict(seed=args.seed, ready=ready, scores=scores)), flush=True)


if __name__ == '__main__':
    main()
