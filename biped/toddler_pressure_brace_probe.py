"""Matched causal check of a local pressure-driven lower spine roll target."""

import argparse
from itertools import product
import json
from pathlib import Path

import mujoco
import numpy as np

from toddler_kneel_probe import floor_contacts, kneel_pose, register
from toddler_stance_probe import (SAMPLE_INTERVAL, SEEDS, SHOVE_END, SHOVE_START,
                                  initial_velocity, posture_servo)
from toddler_touch import SupportTouch, support_groups
from toddler_touch_probe import build_body


MODES = {'off': 0, 'direct': 1, 'reversed': -1}
SHOVES = (0., .02, .05)
GAIN = .006
CAP = .08
DURATION = 1.5


def oriented_pair(left, right, seams):
    return left + (-1) ** seams * right


def pressure_join(groups):
    return [oriented_pair(groups[f'left_{region}'], groups[f'right_{region}'], 1)
            for region in ('palm', 'rear')]


def trial(body, parameters, preload, seed, reflected, shove, mode, pressure_cue=None):
    model, data = body.model, body.data
    assert kneel_pose(body, parameters)
    targets = body.angles()
    steady_roll = targets['spine_lower_roll']
    data.qvel[:] = initial_velocity(body, seed, reflected)
    reader = SupportTouch(model)
    geometry = register(body)
    weight = float(model.body_mass.sum() * abs(model.opt.gravity[2]))
    leg_time = np.sqrt(model.qpos0[2] / abs(model.opt.gravity[2]))
    step = model.opt.timestep
    sample_ticks = round(SAMPLE_INTERVAL / step)
    limit = round(DURATION / step)
    pelvis = data.body('pelvis')
    direction = -1 if reflected else 1
    frames = []
    for tick in range(limit + 1):
        time = tick * step
        data.xfrc_applied[pelvis.id, 1] = (direction * shove * weight
                                           if SHOVE_START <= time < SHOVE_END else 0.)
        if tick % sample_ticks == 0:
            mujoco.mj_forward(model, data)
            groups = support_groups(reader.read(data))
            front, rear = pressure_join(groups)
            cue = front + rear if pressure_cue is None else pressure_cue(groups)
            roll = float(np.clip(MODES[mode] * GAIN * cue, -CAP, CAP))
            targets['spine_lower_roll'] = steady_roll + roll
            diagnostics, extra = floor_contacts(body, geometry)
            frames.append(dict(t=round(time, 3), pelvis_y=float(pelvis.xpos[1]),
                               front_n=front, rear_n=rear, used_cue_n=cue, roll_target=roll,
                               pressure_n=groups, extra_floor_contact=bool(extra),
                               contacts=sum(bool(contacts) for contacts in diagnostics.values())))
        if tick < limit:
            posture_servo(body, leg_time, targets, preload)
            body.step()
    return dict(seed=seed, reflected=reflected, shove=shove, mode=mode, weight_n=weight, frames=frames)


def series(trial_result, key):
    return np.array([frame[key] for frame in trial_result['frames']])


def metrics(result, quiet):
    times = series(result, 't')
    displacement = series(result, 'pelvis_y') - series(quiet, 'pelvis_y')
    sign = -1 if result['reflected'] else 1
    pressure = (series(result, 'front_n') + series(result, 'rear_n')
                - series(quiet, 'front_n') - series(quiet, 'rear_n')) / result['weight_n']
    onsets = times[(times >= SHOVE_START) & (times < SHOVE_END) & (sign * pressure >= .01)]
    drifts = times[(times >= SHOVE_START) & (sign * displacement >= .015)]
    after_shove = times >= SHOVE_START
    return dict(peak_displacement_m=float(np.max(np.abs(displacement[after_shove]))),
                cue_onset=float(onsets[0]) if len(onsets) else None,
                displacement_onset=float(drifts[0]) if len(drifts) else None,
                four_contact_fraction=float(np.mean(series(result, 'contacts')[after_shove] == 4)),
                extra_floor_contact=bool(np.any(series(result, 'extra_floor_contact')[after_shove])))


def mirror_error(traces):
    worst = dict(signed_pressure_bw=0., total_pressure_bw=0., target_rad=0.)
    for index in range(0, len(traces), 2):
        original, reflected = traces[index:index + 2]
        for key in ('front_n', 'rear_n'):
            delta = series(original, key) + series(reflected, key)
            worst['signed_pressure_bw'] = max(worst['signed_pressure_bw'],
                                             float(np.max(np.abs(delta))) / original['weight_n'])
        total_difference = np.array([sum(a['pressure_n'].values()) - sum(b['pressure_n'].values())
                                     for a, b in zip(original['frames'], reflected['frames'])])
        worst['total_pressure_bw'] = max(worst['total_pressure_bw'],
                                        float(np.max(np.abs(total_difference))) / original['weight_n'])
        delta = series(original, 'roll_target') + series(reflected, 'roll_target')
        worst['target_rad'] = max(worst['target_rad'], float(np.max(np.abs(delta))))
    return worst


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('margin_capture', type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f'result already exists: {args.out}')
    # Check the three join orientations with equal and unequal pressures.
    for left, right in ((.25, .25), (.15, .35), (.35, .15)):
        assert oriented_pair(left, right, 0) == oriented_pair(left, right, 2)
        assert oriented_pair(left, right, 1) == -oriented_pair(right, left, 1)
    parameters, forces = json.loads(args.margin_capture.read_text(encoding='utf-8'))['selected']
    body = build_body(touch=True)
    preload = forces['vertical']['torque_nm']
    traces = [trial(body, parameters, preload, seed, reflected, shove, mode)
              for seed, mode, shove, reflected in product(SEEDS, MODES, SHOVES, (False, True))]
    quiet = {(run['seed'], run['mode'], run['reflected']): run for run in traces if not run['shove']}
    for result in traces:
        match = quiet[result['seed'], result['mode'], result['reflected']]
        result['metrics'] = metrics(result, match)
    for shove, mode in product(SHOVES[1:], MODES):
        scores = [run['metrics'] for run in traces if run['mode'] == mode and run['shove'] == shove]
        peak_mm = 1000 * np.median([score['peak_displacement_m'] for score in scores])
        print(f'{shove:g} BW {mode}: peak {peak_mm:.2f} mm, '
              f'extra contact {sum(score["extra_floor_contact"] for score in scores)}/{len(scores)}, '
              f'cue onset {[score["cue_onset"] for score in scores]}, '
              f'drift onset {[score["displacement_onset"] for score in scores]}')
    error = mirror_error(traces)
    print('mirror error', error)
    with args.out.open('x', encoding='utf-8') as file:
        json.dump(dict(gain_rad_per_n=GAIN, cap_rad=CAP, sample_interval=SAMPLE_INTERVAL,
                       mirror_error=error, runs=traces), file, separators=(',', ':'), allow_nan=False)


if __name__ == '__main__':
    main()
