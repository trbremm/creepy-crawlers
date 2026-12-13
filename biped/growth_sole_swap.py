"""Replay the left-foot swap from the growth selection log on fixed starts.

The body moves in MuJoCo. Only the selected rows of the body-sense map
come from seed 1. Seed 2 supplies the gains and all other map rows.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from growth_live import GS, R, episode, params_from


def replay():
    donor, base = [json.loads((R / f'growth_live_keep_s{s}.json').read_text())
                   for s in (1, 2)]
    if donor['test_seeds'] != base['test_seeds']:
        raise ValueError('The two saved comparisons used different starts')
    swaps = [(), ('dy_left',), ('dx_left',), ('dy_left', 'dx_left'),
             ('dy_right', 'dx_right'), GS.OUT]
    for g in (0.5, 1.0):
        a, b = [next(row for row in model['rows'] if row['g'] == g)
                for model in (donor, base)]
        gains = params_from(np.array(b['theta']))
        for fields in swaps:
            weights = np.array(b['map'])
            for field in fields:
                index = GS.OUT.index(field)
                weights[index] = a['map'][index]

            def bind(body):
                sense = GS.BodySense(weights.shape[1], weights)
                sense.vel = 'lipm'
                return sense.bind(body)

            trials = [dict(seed=seed, **episode(g, gains, seed, 'right', kick=3.,
                                                sense=bind, scale=2.))
                      for seed in base['test_seeds']]
            counts = {key: sum(run[key] for run in trials)
                      for key in ('lifted', 'recovered')}
            print(g, fields, counts, flush=True)
            yield dict(g=g, swapped=fields, trials=trials, **counts)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('Choose a fresh output file')
    report = dict(gain_seed=2, donor_seed=1, lifted_foot='right', rows=list(replay()))
    with args.out.open('x') as stream:
        json.dump(report, stream, indent=2)
        stream.write('\n')
