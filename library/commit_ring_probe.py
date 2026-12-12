"""Compare a close ring read and delayed mean at the antenna turn port."""
import argparse
import itertools
import json
from pathlib import Path
import sys

import numpy as np
import torch

import antscan as A
import density as DN

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'memory'))
import bitschool

PART = 'bit_ring_b4_s2'
N = 4
SETTLE = 5
HANDOFF = 7
THRESHOLD = 0.25
ON = 0.04
HISTORY_SEED = 93451
POSES = ('straight', 'one_seam', 'two_seams', 'physical_swap')
ARMS = ('handoff', 'ring', 'immediate', 'delayed')


def build_ring(density, placement):
    part = A.lib.load(PART)
    return DN.DenseStrip([None] + [part] * N, density, True,
                         np.random.default_rng(81400 + placement), loop=True)


def histories():
    """Asymmetric feeler arrows plus held-strength traces at the commit field."""
    rng = np.random.default_rng(HISTORY_SEED)
    arrows = np.zeros((32, 320, 2, 2))
    held = rng.uniform(0.0, 0.039, arrows.shape[:2]).astype(np.float32)
    episodes = []
    for case, (feelers, strength) in enumerate(zip(arrows, held)):
        onset = int(rng.integers(8, 24))
        end = onset + int(rng.integers(18, 221))
        gap = (case % 4) + 1 if case % 4 < 2 else int(rng.integers(3, 13))
        second = end + gap
        finish = second + int(rng.integers(18, 51))
        episodes.append((onset, end, second, finish))
        side = rng.choice([-1, 1], size=len(strength)) * rng.uniform(.03, .48, len(strength))
        first_sign = (-1) ** case
        for start, stop, sign in ((onset, end, first_sign), (second, finish, -first_sign)):
            strength[start:stop] = rng.uniform(0.05, 0.70, stop - start)
            # Alternate quickly after onset, with both signs present in each bout.
            side[start:stop] = sign * (-1) ** np.arange(stop - start) * abs(side[start:stop])
        offset = rng.uniform(.01, .10, len(strength))
        feelers[:, 0, 0] = -side + offset
        feelers[:, 1, 0] = -side - offset
        feelers[:, :, 1] = rng.uniform(.1, .6, feelers.shape[:2])
    return arrows, held, episodes


def port_fields(arrows):
    """Apply the transforms before reading the board's oriented feeler join."""
    seam = np.array([-1, 1])
    reflected = arrows * seam
    transformed = (arrows, reflected, reflected * seam, reflected[:, :, ::-1])
    fields = np.array([[A.board_in(pair) for pair in pose.reshape(-1, 2, 2)]
                       for pose in transformed]).reshape(len(POSES), *arrows.shape[:2], 2)
    np.testing.assert_array_equal(fields[0], fields[2])
    np.testing.assert_array_equal(fields[1], fields[3])
    np.testing.assert_array_equal(fields[1], fields[0] * seam)
    return fields


def contact_inputs(sides, held):
    """Encode onset and one buffered write; gate the buffer on release."""
    active = np.broadcast_to(held >= ON, sides.shape)
    sign = np.where(sides >= 0, 1, -1)
    ages = np.zeros_like(sign)
    writes = np.zeros_like(sides, dtype=np.float32)
    target = np.zeros_like(sign)
    for tick in range(1, sides.shape[-1]):
        age = ages[..., tick] = np.where(active[..., tick], ages[..., tick - 1] + 1, 0)
        direction = np.where(age == 1, sign[..., tick], target[..., tick - 1])
        target[..., tick] = np.where(active[..., tick], direction, 0)
        writes[..., tick] = np.where((age == 1) | (age == 2), direction, 0)
    return active, sign, ages, writes, target


def signed_read(signal):
    return np.where(abs(signal) > THRESHOLD, np.sign(signal), 0)


def ring_signals(slices, ages):
    """Slice indices 0 and 3 are the neighbours on either side of the write field."""
    mean = slices.mean(axis=-1)
    close = slices[..., [0, N - 1]].mean(axis=-1)
    return np.where(ages <= HANDOFF, close, mean), mean


def score_bout(command, raw, start, stop, sign):
    trace = command[start:stop] * sign
    wrong = np.flatnonzero(trace < 0)
    failures = np.flatnonzero(trace <= 0)
    stable = int(failures[-1]) + 1 if len(failures) else 0
    return dict(
        start=start, stop=stop, sign=int(sign),
        stable_tick=stable if stable < len(trace) else None,
        deadline_miss=bool(trace[SETTLE] <= 0),
        late_error_ticks=int(np.count_nonzero(trace[SETTLE:] <= 0)),
        handoff_tick_error=bool(trace[HANDOFF] <= 0),
        old_sign_ticks=wrong.tolist(),
        raw_old_sign_ticks=np.flatnonzero(raw[start:stop] * sign < -THRESHOLD).tolist(),
    )


def compare(slices, sides, held, episodes):
    active, current, ages, _, target = contact_inputs(sides, held)
    handoff, mean = ring_signals(slices, ages)
    blanked = ages > SETTLE
    magnitude = np.minimum(1, .3 + 1.4 * held)
    signals = {
        'handoff': (signed_read(handoff) * blanked, handoff),
        'ring': (signed_read(mean) * blanked, mean),
        'immediate': (current * active, current),
        'delayed': (target * blanked, target),
    }
    rows = {}
    for arm, (sign, raw) in signals.items():
        command = sign * magnitude
        mirror_error = float(max(np.max(abs(command[0] + command[1])),
                                 np.max(abs(command[0] - command[2])),
                                 np.max(abs(command[1] - command[3]))))
        pose_rows = {}
        for pose_id, pose in enumerate(POSES):
            bouts = []
            for case, (onset, end, second, finish) in enumerate(episodes):
                measured = command[pose_id, case]
                ungated = raw[pose_id, case]
                want = target[pose_id, case]
                bouts.append([
                    score_bout(measured, ungated, onset, end, want[onset]),
                    score_bout(measured, ungated, second, finish, want[second]),
                ])
            pose_rows[pose] = dict(
                release_ticks=int(np.count_nonzero(command[pose_id][~active[pose_id]])),
                bouts=bouts,
            )
        rows[arm] = dict(mirror_error=mirror_error, poses=pose_rows)
    return rows


def port_passes(rows):
    for row in rows:
        if row['density'] < 1:
            continue
        arm = row['arms']['handoff']
        if arm['mirror_error'] >= 1e-6:
            return False
        for pose in arm['poses'].values():
            first, replace = zip(*pose['bouts'])
            if pose['release_ticks'] or any(bout['old_sign_ticks'] for bout in replace):
                return False
            if any(sum(bout['late_error_ticks'] == 0 for bout in group) < .95 * len(group)
                   for group in (first, replace)):
                return False
    return True


@torch.no_grad()
def replay():
    arrows, held, episodes = histories()
    fields = port_fields(arrows)
    sides = fields[..., 0]
    _, _, _, writes, _ = contact_inputs(sides, held)
    cue = torch.from_numpy(writes.reshape(-1, writes.shape[-1]))
    rows = []
    for density, placement in itertools.product((.5, 1, 2, 3), (11, 12, 13)):
        trace = bitschool.run(build_ring(density, placement), cue, N)
        slices = trace.numpy().reshape(*writes.shape, N)
        arms = compare(slices, sides, held, episodes)
        onset, end, second, finish = episodes[0]
        rows.append(dict(density=density, placement=placement, arms=arms,
                         sample=dict(onset=onset, end=end, recontact=second, finish=finish,
                                     slices=slices[0, 0].tolist())))
        print(f'{density}x placement {placement}:', {
            arm: [sum(pair[i]['late_error_ticks'] == 0
                      for pair in data['poses']['straight']['bouts'])
                  for i in (0, 1)]
            for arm, data in arms.items()
        }, flush=True)
    return dict(checkpoint=PART, seed=HISTORY_SEED, episodes=episodes,
                deadline=SETTLE, handoff=HANDOFF, port_passed=port_passes(rows), rows=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error('provide a new output path')
    result = replay()
    with args.output.open('x', encoding='utf-8') as file:
        json.dump(result, file, separators=(',', ':'), allow_nan=False)
    print(f"Live gate passed: {result['port_passed']}")


if __name__ == '__main__':
    main()
