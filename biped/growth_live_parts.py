"""The live-grown toddler (growth_live.py) with its support sums on shelf field adders at input scale 2.

For each growth step's gains and body sense: fresh worlds 900000-900007 x 2 sides, kick x3, the shelf adder
fsum_L1H3_s<seed> resampled at 1/2x, 1x, 2x, 3x (SUMPART), plus the hand sums for comparison.

    python biped/growth_live_parts.py --seed 1 --out biped/results/growth_live_parts_s1.json
"""
import argparse
import json
import os
from pathlib import Path

import numpy as np

os.environ.setdefault('SUMPART', 'fsum_L1H3_s{seed}')
if __package__:
    from . import board
    from . import growth_sense as GS
    from .growth_support import episode, params_from
else:
    import board
    import growth_sense as GS
    from growth_support import episode, params_from


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seed', type=int, required=True)
    ap.add_argument('--scale', type=float, default=2.0)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = Path(a.out)
    live = json.loads(Path(__file__).with_name('results').joinpath(f'growth_live_s{a.seed}.json').read_text())
    seeds = [900000 + i for i in range(8)]
    rows = []
    for st in live['rows']:
        g, p, Wmap = st['g'], params_from(np.array(st['theta'])), st['map']

        def mk(body, W=Wmap):
            S = GS.BodySense(len(W[0]), W)
            S.vel = 'lipm'
            return S.bind(body)
        for m in (None, .5, 1.0, 2.0, 3.0):
            res = []
            for s in seeds:
                for side in GS.SIDES:
                    rng = np.random.default_rng(s + 29)
                    make = None if m is None else (lambda m=m, rng=rng: board.make_adders('part', 2, seed=a.seed, m=m, rng=rng))
                    res.append(episode(g, p, s, side, kick=3.0, sense=mk, adders=make, scale=a.scale))
            row = {'g': g, 'density': m, 'recovered': sum(r['recovered'] for r in res), 'n': len(res)}
            rows.append(row)
            print(json.dumps(row), flush=True)
    with out.open('x') as fh:
        json.dump({'seed': a.seed, 'adder': os.environ['SUMPART'].format(seed=a.seed), 'scale': a.scale,
                   'live': f'growth_live_s{a.seed}.json', 'vel': 'lipm', 'test_seeds': seeds, 'rows': rows}, fh, indent=1)


if __name__ == '__main__':
    main()
