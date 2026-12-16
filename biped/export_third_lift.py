"""Export four third-lift runs and the first support loss in each attempt."""
import argparse
import json
from pathlib import Path

from export_toddler_pair import sample
from toddler_pair import REFERENCE, Trial, alternating_pair
from toddler_third_lift import assess_sequence


def export():
    trial = Trial(return_advance=REFERENCE['return_advance'], duration=14)
    x, targets = alternating_pair()
    runs, detail, times = [], [], []
    for seed, scale, when in [(6741, .75, .972), (6741, 1., .376),
                              (6743, .75, .296), (6747, .75, .372)]:
        tick = round((8 + when) / trial.dt)
        frames = trial.run(x, seed, False, test=True, extra_frame=tick,
                           intermediate_scales=(scale,), **targets)
        score = assess_sequence(frames, trial.dt, 3)['scores'][2]
        if score['first_loss'] != when:
            raise ValueError(f'Check the first support loss for {seed} at {scale}')
        runs.append([sample(f) for f in frames[::10]])
        detail.append(sample(frames[tick]))
        times.append(frames[tick]['t'])
        print(seed, scale, times[-1], frames[tick]['loads'], score['interval'])
    return dict(runs=runs, detail=detail, times=times)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    data = export()
    with args.out.open('x') as stream:
        stream.write('const {runs, detail, times} = ' + json.dumps(data, separators=(',', ':')) + ';\n')
