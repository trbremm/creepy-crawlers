"""Export the three two-lift trajectories, including the instant between replay frames."""
import argparse
import json
from pathlib import Path

from toddler_pair import REFERENCE, Trial, alternating_pair


def sample(frame):
    loads = frame['loads']
    patches = ('right_palm', 'left_palm', 'right_rear', 'left_rear')
    return [frame['points'], round(1000 * frame['gap'], 1),
            [round(100 * loads[key], 1) for key in patches], frame['extra']]


def export():
    trial = Trial(return_advance=REFERENCE['return_advance'], duration=14)
    tick = round(4.348 / trial.dt)
    runs, detail = [], []
    for flip, scale in [(False, .75), (True, .75), (False, 1.)]:
        x, targets = alternating_pair()
        targets['first_bias_scale'] = scale
        frames = trial.run(x, 6711, flip, test=True, extra_frame=tick, **targets)
        runs.append([sample(f) for f in frames[::10]])
        detail.append(sample(frames[tick]))
        print(flip, scale, frames[tick]['t'], frames[tick]['loads'])
    return dict(runs=runs, detail=detail)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    data = export()
    with args.out.open('x') as stream:
        stream.write('const {runs, detail} = ' + json.dumps(data, separators=(',', ':')) + ';\n')
