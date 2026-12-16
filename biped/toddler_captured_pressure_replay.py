"""Frozen pressure joins on fixed traces collected from the live toddler rig."""

import argparse
import json
from pathlib import Path

import numpy as np
import torch

from toddler_support_replay import DT, field_traces, fieldpart, replay


PATCHES = (('left_palm', 'right_palm'), ('left_sole', 'right_sole'))
GAINS = (1., .5)
START = round(.20 / DT)
SUPPORTED = .10
UNLOADED = .05
MIRROR = np.array([-1., 1.])


def pair_pressures(frames, patches=PATCHES):
    """Recorded loads as [pair, tick, (left, right)] in body weights."""
    return np.array([[[frame['support'][name] for name in pair] for frame in frames]
                     for pair in patches])


def replay_support_pairs(loads, seed, density, placement, gain=1., seam=1):
    """Replay loads [..., tick, foot] with output [..., tick, (imbalance, total)].

    Pass seam=None to retain the separate pressure arrows for 0/1/2 seams.
    """
    part = fieldpart.load(f'fsum_L1H3_s{seed}')
    fields = field_traces(np.clip(loads * gain, 0., .5))
    if seam is None:
        return replay(part, density, placement, fields) / gain
    return replay(part, density, placement, fields[seam:seam + 1])[0] / gain


def load_runs(paths, patches):
    identifiers = []
    loads = []
    pairs = []
    for path in paths:
        runs = json.loads(path.read_text(encoding='utf-8'))['runs']
        matched = {}
        for run in runs:
            frames = run['frames']
            times = np.array([frame['t'] for frame in frames])
            if not np.allclose(times, DT * np.arange(len(times))):
                raise ValueError(f'expected regularly sampled {DT:g}-second ticks in {path}')
            identifiers.append(dict(source=path.name, **{key: run[key] for key in
                                                         ('control', 'seed', 'shove', 'reflected')}))
            loads.append(pair_pressures(frames, patches))
            key = run['control'], run['seed'], abs(run['shove'])
            sides = matched.setdefault(key, {})
            if run['reflected'] in sides:
                raise ValueError(f'duplicate physical reflection flag for {path.name} {key}')
            sides[run['reflected']] = len(loads) - 1
        pairs.extend((sides[False], sides[True]) for sides in matched.values())
    return identifiers, np.stack(loads), np.array(pairs)


def loss_events(totals):
    events = []
    for run, pair, support in ((i, j, totals[i, j])
                               for i, j in np.ndindex(totals.shape[:-1])):
        armed = False
        for tick in range(START, len(support) - 3):
            if min(support[tick - 2:tick]) >= SUPPORTED:
                armed = True
            if armed and max(support[tick:tick + 2]) <= UNLOADED:
                events.append((run, pair, tick))
                armed = False
    return events


def mirror_error(arrows, pairs):
    differences = arrows[pairs[:, 0], :, START:] - arrows[pairs[:, 1], :, START:] * MIRROR
    return np.percentile(np.abs(differences).reshape(-1, 2), 90, axis=0).tolist()


def compare(arrows, exact, pairs, events):
    actual = arrows[:, :, START + 1:]
    delayed = exact[:, :, START:-1]
    delta = actual - delayed
    commanded_side = np.abs(delayed[..., 0]) >= SUPPORTED
    side_agreement = np.sign(actual[..., 0][commanded_side]) == np.sign(delayed[..., 0][commanded_side])
    false_unload = actual[..., 1][delayed[..., 1] >= SUPPORTED] <= UNLOADED
    detected = sum(np.any(arrows[run, pair, tick:tick + 4, 1] <= UNLOADED)
                   for run, pair, tick in events)
    return dict(rmse=np.sqrt(np.mean(delta ** 2, axis=(0, 1, 2))).tolist(),
                p90_mirror_error=mirror_error(arrows, pairs),
                sign_accuracy=float(side_agreement.mean()) if side_agreement.size else None,
                false_unload_rate=float(false_unload.mean()) if false_unload.size else None,
                timely_loss_count=int(detected), loss_events=len(events))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('captures', nargs='+', type=Path)
    parser.add_argument('--out', required=True, type=Path, help='new result JSON path')
    parser.add_argument('--front-patch', default='palm', help='suffix for left/right channels')
    parser.add_argument('--rear-patch', default='sole', help='suffix for left/right channels')
    args = parser.parse_args()
    torch.set_num_threads(1)
    patches = tuple((f'left_{name}', f'right_{name}') for name in (args.front_patch, args.rear_patch))
    captures, loads, pairs = load_runs(args.captures, patches)
    exact = field_traces(loads)[1].sum(axis=-2)
    events = loss_events(exact[..., 1])
    rows = []
    range_controls = []
    examples = []
    for gain in GAINS:
        clipped = loads * gain > .5
        clipped_reference = field_traces(np.clip(loads * gain, 0., .5))[1].sum(axis=-2) / gain
        range_controls.append(dict(gain=gain, clipped_count=int(clipped.sum()), sample_count=int(loads.size),
                                   maximum_input_by_pair=loads.max(axis=(0, 2, 3)).tolist(),
                                   max_reference_error=float(np.max(np.abs(clipped_reference - exact)))))
        for seed in (1, 2, 3):
            for density in (.5, 1., 2., 3.):
                for placement in (11, 29, 47):
                    arrows = replay_support_pairs(loads, seed, density, placement, gain, seam=None)
                    if not np.array_equal(arrows[0], arrows[2]):
                        raise RuntimeError('double seam differs from straight')
                    straight_error = arrows[0, :, :, START + 1:] - exact[:, :, START:-1, 1, None]
                    rows.append(dict(seed=seed, density=density, placement=placement, gain=gain,
                                     straight_rmse=np.sqrt(np.mean(straight_error ** 2, axis=(0, 1, 2))).tolist(),
                                     **compare(arrows[1], exact, pairs, events)))
                    if (seed, density, placement) == (1, 1., 11):
                        examples.append(dict(gain=gain, seed=seed, density=density, placement=placement,
                                             pair_arrows=arrows[1].tolist()))
    result = dict(dt=DT, patches=patches, capture_order=captures, mirror_pairs=pairs.tolist(),
                  physical_p90_mirror_error=mirror_error(exact, pairs), range_controls=range_controls,
                  exact_loss_events=events, double_seam_matches_straight=True, rows=rows, examples=examples)
    with args.out.open('x', encoding='utf-8') as file:
        json.dump(result, file, separators=(',', ':'), allow_nan=False)
    print(f'{len(captures)} fixed captures, {len(pairs)} physical mirror pairs, {len(events)} support-loss events')
    for gain in GAINS:
        group = [row for row in rows if row['density'] >= 1. and row['gain'] == gain]
        errors = np.median([row['rmse'] for row in group], axis=0)
        signs = [row['sign_accuracy'] for row in group if row['sign_accuracy'] is not None]
        loss_share = np.median([row['timely_loss_count'] / len(events) for row in group]) if events else None
        print(f'gain {gain:g}, 1x–3x median: RMSE {errors}, sign '
              f'{np.median(signs) if signs else None}, timely loss {loss_share}')


if __name__ == '__main__':
    main()
