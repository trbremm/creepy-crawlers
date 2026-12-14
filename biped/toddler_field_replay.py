"""Fixed toddler sole-pressure replays through a frozen shelf field adder."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'library'))
import fieldpart


DT = .02
ONSET = slice(20, 28)
SETTLED = slice(32, 40)
RELEASE = slice(60, 68)
TICKS = 68
SEAMS = (0, 1, 2)
CASES = ('balanced', 'strong_left', 'strong_right', 'low_left', 'low_right',
         'high_left', 'high_right')


def pressure_traces():
    # The low/high pairs have equal signed imbalance and different total load.
    targets = np.array([[.25, .25], [.41, .09], [.09, .41], [.22, .04],
                        [.04, .22], [.41, .23], [.23, .41]])
    ramp = np.interp(np.arange(TICKS), [0, 20, 24, 44, 49], [0, 0, 1, 1, 0])
    return .25 + ramp[None, :, None] * (targets[:, None, :] - .25)


def field_traces(pressure):
    # Input shape is seam count, replay axes, tick, patch, arrow coordinate.
    fields = np.repeat(pressure[..., None], 2, axis=-1)
    fields = np.repeat(fields[None], len(SEAMS), axis=0)
    for seams in SEAMS:
        fields[seams, ..., 1, 0] *= (-1) ** seams
    return fields


def exact_controls(pressure, fields):
    contact = pressure > 0
    assert contact.all(), 'contact-only histories must be identical'
    ideal = fields.sum(axis=-2)
    assert np.array_equal(ideal[0], ideal[2])
    assert np.allclose(ideal[1, ..., 0], pressure[..., 0] - pressure[..., 1])
    assert np.allclose(ideal[1, ..., 1], pressure.sum(axis=-1))
    assert np.allclose(ideal[1, 1::2, :, 0], -ideal[1, 2::2, :, 0])
    assert np.allclose(ideal[1, 1::2, :, 1], ideal[1, 2::2, :, 1])
    assert np.allclose(ideal[1, 3:5, :, 0], ideal[1, 5:7, :, 0])
    return ideal


@torch.no_grad()
def replay(part, density, placement, fields):
    strip = fieldpart.CloudStrip([None, part, None], density, np.random.default_rng(placement))
    ticks = fields.shape[-3]
    values = torch.tensor(fields.reshape(-1, ticks, 2, 2), dtype=torch.float32)
    state = strip.zeros(len(values))
    outputs = []
    for tick in range(ticks):
        state, arrow = strip.step(state, values[:, tick])
        outputs.append(arrow[:, 1].numpy())
    return np.stack(outputs, axis=1).reshape(fields.shape[:-2] + (2,))


def crossings(out):
    left = np.flatnonzero(out[1, 1, ONSET, 0] >= .10)
    right = np.flatnonzero(out[1, 2, ONSET, 0] <= -.10)
    return [int(hits[0]) if hits.size else None for hits in (left, right)]


def score(out, ideal):
    steady = out[:, :, SETTLED].mean(axis=2)
    expected = ideal[:, :, SETTLED].mean(axis=2)
    one = steady[1]
    swapped = one[2::2] * [-1., 1.]
    measurements = dict(
        crossing_ticks=crossings(out),
        max_release=float(np.max(np.abs(out[1, 1:3, RELEASE, 0]))),
        max_estimation_error=float(np.max(np.abs(steady - expected))),
        max_swap_error=float(np.max(np.abs(one[1::2] - swapped))),
        double_equals_straight=bool(np.array_equal(out[0], out[2])),
        balanced_bias=float(abs(one[0, 0])),
        equal_imbalance_error=float(np.max(np.abs(one[3:5, 0] - one[5:7, 0]))),
        min_total_separation=float(np.min(one[5:7, 1] - one[3:5, 1])),
    )
    bars = dict(
        crossing=all(tick is not None for tick in measurements['crossing_ticks']),
        release=measurements['max_release'] < .10,
        estimation=measurements['max_estimation_error'] <= .12,
        swap=measurements['max_swap_error'] <= .12,
        double_equals_straight=measurements['double_equals_straight'],
        balanced_bias=measurements['balanced_bias'] < .10,
        equal_imbalance=measurements['equal_imbalance_error'] <= .12,
        total_separation=measurements['min_total_separation'] >= .20,
    )
    return dict(measurements=measurements, bars=bars, passes=all(bars.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new result JSON path')
    args = parser.parse_args()
    torch.set_num_threads(1)
    pressure = pressure_traces()
    fields = field_traces(pressure)
    ideal = exact_controls(pressure, fields)
    rows = []
    example = None
    for seed in (1, 2, 3):
        part = fieldpart.load(f'fsum_L1H3_s{seed}')
        for density in (.5, 1., 2., 3.):
            for placement in (11, 29, 47):
                out = replay(part, density, placement, fields)
                rows.append(dict(seed=seed, density=density, placement=placement,
                                 **score(out, ideal)))
                if (seed, density, placement) == (1, 1., 11):
                    example = dict(seed=seed, density=density, placement=placement,
                                   arrow=out.tolist())
    for density in (.5, 1., 2., 3.):
        subset = [row for row in rows if row['density'] == density]
        print(f'{density:g}x: {sum(row["passes"] for row in subset)}/{len(subset)} pass')
    with args.output.open('x', encoding='utf-8') as file:
        json.dump(dict(dt=DT, cases=CASES, seams=SEAMS, contact_only_histories_identical=True,
                       pressure=pressure.tolist(), ideal=ideal.tolist(), example=example,
                       rows=rows), file)


if __name__ == '__main__':
    main()
