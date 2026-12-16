"""Gain school for the support stand-in on a growing body (BACKLOG 2.1 / 2.2).

Only the nine dimensionless wiring gains of growth_support.Support are schooled
(antithetic ES on log multipliers, common random worlds per generation), like
the planar biped's gain school. Arms:

  toddler  school at g=0                      python biped/growth_school.py toddler --seed 1
  adult    school at g=1 (fresh adult start)  python biped/growth_school.py adult --seed 1
  grow     start from a toddler result and grow g 0 -> 1 in steps while
           schooling continues ("live tuning")  ... grow --seed 1 --init FILE
  jump     start from a toddler result at g=1 with the same budget ... jump --init FILE
  eval     freeze and test on fresh worlds at stages 0..1
           python biped/growth_school.py eval --init FILE [FILE ...] --out FILE

Worlds: the 06:27 velocity perturbation scaled by KICK, mirrored sides.
Training seeds come from 10_000 + generation; test seeds are 900_000+.
"""
import argparse
import json
import time
from pathlib import Path

import numpy as np

if __package__:
    from .growth_support import NAMES, episode, params_from, score
else:
    from growth_support import NAMES, episode, params_from, score

KICK = 3.0
STAGES = (0.0, 0.25, 0.5, 0.75, 1.0)


class JitterAdders:
    """Stand-in for shelf adders while schooling: the sum one tick late, with each
    input path (a and b) of each output component scaled by its own fixed gain
    error (|err| <= JIT, drawn per episode), as measured on the field adders."""

    def __init__(self, rng, jit):
        self.Ga = 1 + rng.uniform(-jit, jit, (2, 2))
        self.Gb = 1 + rng.uniform(-jit, jit, (2, 2))
        self.out = np.zeros((2, 2))

    def step(self, a, b):
        o, self.out = self.out, np.asarray(a) * self.Ga + np.asarray(b) * self.Gb
        return o


JIT = 0.0
SENSE = None  # (map file, velocity source): the support reads the learned body sense instead of ideal COM
SCALE = 0.5  # adder input scale (Support.scale); 2 puts the arrows in the adders' schooled range (LOG 2026-12-13 03:39)
PARTS = 0   # adder seed: school with frozen shelf field adders in the loop (density drawn per world)


def run_world(theta, g, seed, side, kick=KICK):
    make = None
    if PARTS:
        import os
        os.environ.setdefault('SUMPART', 'fsum_L1H3_s{seed}')
        try:
            from . import board
        except ImportError:
            import board
        rng = np.random.default_rng(seed + 29)
        m = float(rng.choice([0.5, 1.0, 2.0, 3.0]))
        make = lambda: board.make_adders('part', 2, seed=PARTS, m=m, rng=rng)  # noqa: E731
    elif JIT:
        rng = np.random.default_rng(seed + 17)
        make = lambda: JitterAdders(rng, JIT)  # noqa: E731
    sense = None
    if SENSE:
        try:
            from . import growth_sense as GS
        except ImportError:
            import growth_sense as GS
        Wmap = SENSE[2]

        def sense(body):
            S = GS.BodySense(len(Wmap[0]), Wmap)
            S.vel = SENSE[1]
            S.mix_T = 2.0
            return S.bind(body)
    return episode(g, params_from(theta), seed, side, kick=kick, adders=make, sense=sense, scale=SCALE)


def evaluate(theta, g, seeds, kick=KICK):
    return [run_world(theta, g, s, side, kick) for s in seeds for side in ('right', 'left')]


def es(theta, stage_of_gen, gens, seed, sigma, lr, pairs, worlds, log):
    rng = np.random.default_rng(seed)
    theta = np.array(theta, float)
    hist = []
    for gen in range(gens):
        g = stage_of_gen(gen)
        wseeds = [10_000 * seed + 100 * gen + i for i in range(worlds)]
        eps = rng.standard_normal((pairs, len(theta)))
        fit = []
        for e in eps:
            for sgn in (1, -1):
                rs = [run_world(theta + sgn * sigma * e, g[i % len(g)] if isinstance(g, tuple) else g,
                                s, ('right', 'left')[i % 2])
                      for i, s in enumerate(wseeds)]
                fit.append(np.mean([score(r) for r in rs]))
        fit = np.array(fit).reshape(pairs, 2)
        ranks = np.argsort(np.argsort(fit.ravel())).reshape(pairs, 2) / (2 * pairs - 1) - .5
        grad = ((ranks[:, 0] - ranks[:, 1])[:, None] * eps).sum(0) / (pairs * sigma)
        theta = theta + lr * grad
        row = {'gen': gen, 'g': list(g) if isinstance(g, tuple) else g, 'mean_fit': float(fit.mean()), 'best_fit': float(fit.max()),
               'theta': theta.tolist()}
        hist.append(row)
        print(json.dumps(row), file=log, flush=True)
        print(f'gen {gen:3d} g={g} mean {fit.mean():.3f} best {fit.max():.3f}', flush=True)
    return theta, hist


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('arm', choices=('toddler', 'adult', 'grow', 'jump', 'mixed', 'eval'))
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--init', nargs='*')
    ap.add_argument('--gens', type=int, default=30)
    ap.add_argument('--sigma', type=float, default=0.15)
    ap.add_argument('--lr', type=float, default=0.10)
    ap.add_argument('--pairs', type=int, default=6)
    ap.add_argument('--worlds', type=int, default=4)
    ap.add_argument('--out', type=Path)
    ap.add_argument('--tests', type=int, default=8)
    ap.add_argument('--kick', type=float, default=KICK)
    ap.add_argument('--jitter', type=float, default=0.0, help='school against adder-like gain errors')
    ap.add_argument('--parts', type=int, default=0, help='school with shelf field adder seed N in the loop')
    ap.add_argument('--sense', help='body-sense map file (growth_sense.py): school with the learned sense in the loop')
    ap.add_argument('--vel', default='lipm', help='velocity source for --sense: lipm | ideal | washout')
    a = ap.parse_args()
    global JIT, PARTS, SENSE
    JIT, PARTS = a.jitter, a.parts
    if a.sense:
        SENSE = (a.sense, a.vel, json.loads(Path(a.sense).read_text())['map'])
    out = a.out or Path(__file__).with_name('results') / (f'growth_{a.arm}_s{a.seed}' + (f'_jit{a.jitter:g}' if a.jitter else '') + (f'_parts{a.parts}' if a.parts else '') + (f'_sense{a.vel}' if a.sense else '') + '.json')
    if out.exists():
        ap.error(f'output exists: {out}')

    if a.arm == 'eval':
        report = {'kick': a.kick, 'test_seeds': [900_000 + i for i in range(a.tests)], 'models': []}
        for f in a.init:
            src = json.loads(Path(f).read_text()) if f != 'base' else {'theta': [0.0] * len(NAMES)}
            row = {'file': f, 'theta': src['theta'], 'stages': {}}
            for g in STAGES:
                rs = evaluate(src['theta'], g, report['test_seeds'], a.kick)
                n = len(rs)
                row['stages'][str(g)] = {
                    'n': n, 'score': float(np.mean([score(r) for r in rs])),
                    'unloaded': sum(r['unloaded'] for r in rs), 'lifted': sum(r['lifted'] for r in rs),
                    'recovered': sum(r['recovered'] for r in rs),
                    'median_clearance_L': float(np.median([r['clearance_L'] for r in rs])),
                    'runs': rs}
                st = row['stages'][str(g)]
                print(f'{f} g={g:.2f} score {st["score"]:.3f} unloaded {st["unloaded"]}/{n} '
                      f'lifted {st["lifted"]}/{n} recovered {st["recovered"]}/{n}', flush=True)
            report['models'].append(row)
        with out.open('x') as fh:
            json.dump(report, fh, indent=1)
        return

    theta0 = np.zeros(len(NAMES))
    if a.init:
        theta0 = np.array(json.loads(Path(a.init[0]).read_text())['theta'])
    if a.arm == 'toddler':
        stage = lambda gen: 0.0  # noqa: E731
    elif a.arm == 'mixed':  # toddler-weighted: worlds cycle through g = 0, 0, .5, 1 every generation
        stage = lambda gen: (0.0, 0.0, 0.5, 1.0)  # noqa: E731
    elif a.arm in ('adult', 'jump'):
        stage = lambda gen: 1.0  # noqa: E731
    else:  # grow: eight equal growth ratios, schooling continues at each size
        steps = 8
        stage = lambda gen: min(1.0, (1 + gen * steps // a.gens) / steps)  # noqa: E731
    t0 = time.time()
    log_path = out.with_suffix('.jsonl')
    with log_path.open('x') as log:
        theta, hist = es(theta0, stage, a.gens, a.seed, a.sigma, a.lr, a.pairs, a.worlds, log)
    with out.open('x') as fh:
        json.dump({'arm': a.arm, 'seed': a.seed, 'init': a.init, 'names': NAMES, 'theta': theta.tolist(),
                   'params': params_from(theta), 'gens': a.gens, 'sigma': a.sigma, 'lr': a.lr,
                   'pairs': a.pairs, 'worlds': a.worlds, 'kick': KICK, 'jitter': a.jitter, 'parts': a.parts, 'sense': a.sense, 'vel': a.vel if a.sense else None,
                   'minutes': (time.time() - t0) / 60, 'final_mean_fit': hist[-1]['mean_fit']}, fh, indent=1)


if __name__ == '__main__':
    main()
