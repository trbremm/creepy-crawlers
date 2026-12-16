"""Swap the support scaffold's hand arithmetic for frozen shelf field adders.

The stand-in's two feedback laws (balance: lateral and sagittal COM error + rate;
levelling: pelvis roll and pitch + rate) are each a sum of two arrows, so one
frozen arrow adder computes each (biped/board.py PartAdders; the shelf field
adder fsum_L1H3_s<seed>, sampled afresh at density m with jitter). Signals and
gains are unchanged: only who does the addition changes.

    python biped/growth_parts.py --gains biped/results/growth_toddler_s1.json --seed 1 --out FILE
"""
import argparse
import json
import os
from pathlib import Path

import numpy as np

os.environ.setdefault('SUMPART', 'fsum_L1H3_s{seed}')
if __package__:
    from . import board
    from .growth_support import episode, params_from
else:
    import board
    from growth_support import episode, params_from

STAGES = (0.0, 0.5, 1.0)
DENSITIES = (0.5, 1.0, 2.0, 3.0)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--gains', required=True)
    ap.add_argument('--seed', type=int, required=True, help='shelf adder seed')
    ap.add_argument('--tests', type=int, default=8)
    ap.add_argument('--kick', type=float, default=3.0)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--scale', type=float, default=0.5, help='adder input scale (Support.scale); 0.5 = PR 229 default')
    a = ap.parse_args()
    if a.out.exists():
        ap.error(f'output exists: {a.out}')
    p = params_from(json.loads(Path(a.gains).read_text())['theta'])
    seeds = [900_000 + i for i in range(a.tests)]
    arms = [('hand', None), ('exact', None)] + [('part', m) for m in DENSITIES]
    report = {'gains': a.gains, 'adder': os.environ['SUMPART'].format(seed=a.seed), 'kick': a.kick, 'scale': a.scale,
              'test_seeds': seeds, 'rows': []}
    for g in STAGES:
        for kind, m in arms:
            runs = []
            for s in seeds:
                for side in ('right', 'left'):
                    if kind == 'hand':
                        make = None
                    else:
                        rng = np.random.default_rng(s * 7 + (side == 'left'))
                        make = (lambda kind=kind, m=m, rng=rng:
                                board.make_adders(kind, 2, seed=a.seed, m=m or 1.0, rng=rng))
                    runs.append(episode(g, p, s, side, kick=a.kick, adders=make, scale=a.scale))
            row = {'g': g, 'backend': kind, 'density': m, 'n': len(runs),
                   'recovered': sum(r['recovered'] for r in runs),
                   'lifted': sum(r['lifted'] for r in runs),
                   'unloaded': sum(r['unloaded'] for r in runs),
                   'median_clearance_L': float(np.median([r['clearance_L'] for r in runs])),
                   'runs': runs}
            report['rows'].append(row)
            print(f'g={g:.1f} {kind:5s} m={m} recovered {row["recovered"]}/{row["n"]} '
                  f'lifted {row["lifted"]}/{row["n"]} clearance {row["median_clearance_L"]:.3f}', flush=True)
    with a.out.open('x') as f:
        json.dump(report, f, indent=1)


if __name__ == '__main__':
    main()
