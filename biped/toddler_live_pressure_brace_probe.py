"""Compare a frozen pressure join with exact and delayed live brace controls."""

import argparse
from itertools import product
import json
from pathlib import Path

import numpy as np
import torch

from toddler_pressure_brace_probe import metrics, mirror_error, pressure_join, trial
from toddler_support_replay import field_traces, fieldpart
from toddler_touch_probe import build_body


ARMS = ('off', 'exact', 'lagged', 'shelf')
CHECKPOINTS = ((101, 1, 19), (103, 2, 31), (107, 3, 53))
NEWTONS_PER_UNIT = 140.
SHOVE = .05


class OneTick:
    def __init__(self):
        self.previous = 0.

    def __call__(self, groups):
        previous = self.previous
        self.previous = sum(pressure_join(groups))
        return previous


class ShelfPressure:
    def __init__(self, part, placement):
        self.strip = fieldpart.CloudStrip([None, part, None], 1., np.random.default_rng(placement))
        # Front and rear each have one state in each physical orientation.
        self.state = self.strip.zeros(4)
        self.clipped_samples = 0

    @torch.no_grad()
    def _advance(self, groups):
        pressures = np.array([[groups[f'{side}_{region}'] for side in ('left', 'right')]
                              for region in ('palm', 'rear')]) / NEWTONS_PER_UNIT
        self.clipped_samples += int(np.sum(pressures > .5))
        pressures = np.clip(pressures, 0., .5)
        orientations = np.concatenate((pressures, pressures[:, ::-1]))
        arrows = torch.tensor(field_traces(orientations)[1], dtype=torch.float32)
        self.state, readout = self.strip.step(self.state, arrows)
        signed = readout[:, 1, 0].numpy()
        return signed[:2] - signed[2:]

    def pairs(self, groups):
        """Advance once and return palm and knee left-minus-right loads in newtons."""
        return .5 * NEWTONS_PER_UNIT * self._advance(groups).astype(float)

    def __call__(self, groups):
        return float(.5 * NEWTONS_PER_UNIT * np.sum(self._advance(groups)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('margin_capture', type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f'result already exists: {args.out}')
    torch.set_num_threads(1)
    parameters, loads = json.loads(args.margin_capture.read_text(encoding='utf-8'))['selected']
    body = build_body(touch=True)
    preload = loads['vertical']['torque_nm']
    runs = []
    for seed, checkpoint, placement in CHECKPOINTS:
        part = fieldpart.load(f'fsum_L1H3_s{checkpoint}')
        for arm, shove, reflected in product(ARMS, (0., SHOVE), (False, True)):
            cue = None
            if arm == 'lagged':
                cue = OneTick()
            elif arm == 'shelf':
                cue = ShelfPressure(part, placement)
            mode = 'off' if arm == 'off' else 'reversed'
            result = trial(body, parameters, preload, seed, reflected, shove, mode, pressure_cue=cue)
            result['mode'] = arm
            if arm == 'shelf':
                result.update(checkpoint=checkpoint, placement=placement, clipped_samples=cue.clipped_samples)
            runs.append(result)
    quiet = {(run['seed'], run['mode'], run['reflected']): run for run in runs if not run['shove']}
    for run in runs:
        run['metrics'] = metrics(run, quiet[run['seed'], run['mode'], run['reflected']])
    for arm in ARMS:
        subset = [run['metrics'] for run in runs if run['mode'] == arm and run['shove']]
        peak_mm = 1000 * np.median([score['peak_displacement_m'] for score in subset])
        contact_fraction = min(score['four_contact_fraction'] for score in subset)
        extra_count = sum(score['extra_floor_contact'] for score in subset)
        print(f'{arm}: median {peak_mm:.3f} mm, minimum four-contact fraction {contact_fraction:.3f}, '
              f'extra contact runs {extra_count}')
    error = mirror_error(runs)
    print('mirror error', error)
    with args.out.open('x', encoding='utf-8') as file:
        json.dump(dict(newtons_per_unit=NEWTONS_PER_UNIT, mirror_error=error, runs=runs),
                  file, separators=(',', ':'), allow_nan=False)


if __name__ == '__main__':
    main()
