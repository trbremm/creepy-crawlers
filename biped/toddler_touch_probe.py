"""Live calibration of local toddler touch zones against floor-load diagnostics."""

import argparse
from itertools import product
import json
from pathlib import Path

import mujoco
import numpy as np

from spatial_body import SpatialBody
from toddler_kneel_probe import SIDE_GROUPS, floor_contacts, kneel_pose, register
from toddler_stance_probe import (DURATION, SAMPLE_INTERVAL, SEEDS, SHOVE_END, SHOVE_START,
                                  initial_velocity, posture_servo)
from toddler_touch import PLATFORM_HEIGHT_M, SIDES, SupportTouch, support_groups, touch_xml


CONDITIONS = ('quiet', 'roll', 'shove')


def build_body(*, touch, platform=False):
    body = SpatialBody(morphology='toddler')
    if touch:
        model = mujoco.MjModel.from_xml_string(touch_xml(platform=platform))
        for attr in ('qpos0', 'body_mass', 'jnt_pos', 'actuator_ctrlrange'):
            if not np.array_equal(getattr(model, attr), getattr(body.model, attr)):
                raise RuntimeError(f'the sensor copy changed physical parameter {attr}')
        body.model, body.data = model, mujoco.MjData(model)
        body.floor = model.geom('floor').id
        body.hands = {side: model.geom(f'{side}_palm').id for side in SIDES}
        body.feet = {side: model.geom(f'{side}_sole').id for side in SIDES}
    return body


def floor_reference(body, mapping):
    groups, extras = floor_contacts(body, mapping)
    force = np.zeros(6)
    pressure = {}
    for group, contacts in groups.items():
        pressure[group] = 0.
        for index, _, _, _ in contacts:
            mujoco.mj_contactForce(body.model, body.data, index, force)
            pressure[group] += float(force[0])
    return pressure, extras


def run(body, parameters, preload, seed, reflected, condition, *, touch, platform=False):
    model, data = body.model, body.data
    if not kneel_pose(body, parameters):
        raise RuntimeError('margin posture does not fit the body')
    targets = body.angles()
    direction = -1 if reflected else 1
    if condition == 'roll':
        twist = np.zeros(4)
        rolled = np.zeros(4)
        mujoco.mju_axisAngle2Quat(twist, np.array([1., 0., 0.]), .03 * direction)
        mujoco.mju_mulQuat(rolled, twist, data.qpos[3:7])
        data.qpos[3:7] = rolled
    if platform:
        data.qpos[2] += PLATFORM_HEIGHT_M
        # Clear warm-start history from the setup pass while below the platform.
        data.qacc_warmstart[:] = 0.
    data.qvel[:] = initial_velocity(body, seed, reflected)
    duration_scale = np.sqrt(model.qpos0[2] / abs(model.opt.gravity[2]))
    weight = float(model.body_mass.sum() * abs(model.opt.gravity[2]))
    mapping = register(body)
    reader = SupportTouch(model) if touch else None
    pelvis = data.body('pelvis').id
    timestep = model.opt.timestep
    frames, states = [], []
    steps = round(DURATION / timestep)
    for tick in range(steps + 1):
        now = tick * timestep
        data.xfrc_applied[pelvis, 1] = (.15 * weight * direction
                                        if condition == 'shove' and SHOVE_START <= now < SHOVE_END else 0.)
        posture_servo(body, duration_scale, targets, preload)
        if tick % round(SAMPLE_INTERVAL / timestep) == 0:
            mujoco.mj_forward(model, data)
            states.append(np.concatenate((data.qpos, data.qvel)))
            if reader is not None:
                zones = reader.read(data)
                pressure, extras = floor_reference(body, mapping)
                frames.append(dict(t=round(now, 3), touch_n=zones, reference_n=pressure,
                                   extra_floor_contacts=extras))
        if tick < steps:
            body.step()
    return dict(seed=seed, reflected=reflected, condition=condition, weight_n=weight, frames=frames), np.array(states)


def values(runs, mode):
    def frame_pressures(frame):
        group = frame['reference_n'] if mode == 'reference' else support_groups(frame['touch_n'], mode)
        return [group[name] for name in SIDE_GROUPS]

    return np.array([[frame_pressures(frame) for frame in run['frames']] for run in runs])


def sensor_metrics(pressures, reference):
    required = reference >= .05
    missed = (pressures < .025) & required
    spurious = (pressures >= .025) & (reference < .005)
    return dict(p95_abs_error=np.percentile(np.abs(pressures - reference), 95, axis=(0, 1)).tolist(),
                max_abs_error=np.max(np.abs(pressures - reference), axis=(0, 1)).tolist(),
                supported_samples=required.sum(axis=(0, 1)).tolist(),
                missed_samples=missed.sum(axis=(0, 1)).tolist(),
                spurious_samples=spurious.sum(axis=(0, 1)).tolist())


def mirror_p95(pressures):
    reflected = pressures[1::2][..., [1, 0, 3, 2]]
    return np.percentile(np.abs(pressures[::2] - reflected), 95, axis=(0, 1)).tolist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('margin_capture', type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f'result already exists: {args.out}')
    parameters, loads = json.loads(args.margin_capture.read_text(encoding='utf-8'))['selected']
    preload = loads['vertical']['torque_nm']
    sensed_body = build_body(touch=True)
    plain_body = build_body(touch=False)
    runs = []
    for seed, condition, reflected in product(SEEDS, CONDITIONS, (False, True)):
        sample, state = run(sensed_body, parameters, preload, seed, reflected, condition, touch=True)
        _, plain_state = run(plain_body, parameters, preload, seed, reflected, condition, touch=False)
        sample['max_witness_state_change'] = float(np.max(np.abs(state - plain_state)))
        runs.append(sample)
    weights = np.array([run['weight_n'] for run in runs])[:, None, None]
    reference = values(runs, 'reference') / weights
    wide = values(runs, 'wide') / weights
    narrow = values(runs, 'narrow') / weights
    stats = dict(wide=sensor_metrics(wide, reference), narrow=sensor_metrics(narrow, reference),
                 mirror_p95_reference=mirror_p95(reference), mirror_p95_wide=mirror_p95(wide))
    alias, _ = run(build_body(touch=True, platform=True), parameters, preload,
                   SEEDS[0], False, 'quiet', touch=True, platform=True)
    alias_pressure = values([alias], 'wide')[0] / alias['weight_n']
    alias_floor = values([alias], 'reference')[0] / alias['weight_n']
    stats['platform_alias'] = dict(max_abs_pressure_difference=float(np.max(np.abs(alias_pressure - wide[0]))),
                                   max_original_floor_reference=float(np.max(alias_floor)))
    print(json.dumps(stats, indent=2))
    with args.out.open('x', encoding='utf-8') as file:
        json.dump(dict(sample_interval=SAMPLE_INTERVAL, order=SIDE_GROUPS, results=stats,
                       runs=runs, platform_run=alias), file, separators=(',', ':'), allow_nan=False)


if __name__ == '__main__':
    main()
