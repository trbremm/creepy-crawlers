"""Screen the toddler body ports, actuator direction and sagittal symmetry."""

import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

from spatial_body import JOINTS, SpatialBody


SEEDS = (11, 29, 47)
POLAR_REFLECTION = np.array([1., -1., 1.])
AXIAL_REFLECTION = -POLAR_REFLECTION
PULSE_STEPS = 50
MIRROR_TOLERANCE = 1e-8


def names(body, kind, count):
    return [mujoco.mj_id2name(body.model, kind, index) for index in range(count)]


def port_contract(body):
    model = body.model
    return {
        'joints': list(body.joints),
        'actuators': names(body, mujoco.mjtObj.mjOBJ_ACTUATOR, model.nu),
        'sites': names(body, mujoco.mjtObj.mjOBJ_SITE, model.nsite),
        'sensors': names(body, mujoco.mjtObj.mjOBJ_SENSOR, model.nsensor),
        'feet': list(body.feet),
        'hands': list(body.hands),
    }


def geometry(body):
    model = body.model
    head = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, 'head')
    return {
        'height_m': float(body.data.xpos[head, 2] + model.geom_size[model.body_geomadr[head], 2]),
        'mass_kg': float(model.body_mass.sum()),
        'head_mass_fraction': float(model.body_mass[head] / model.body_mass.sum()),
        'neutral_pelvis_height_m': float(body.data.qpos[2]),
        'fall_height_m': float(body.fall_height),
    }


def neutral_smoke(body):
    before = body.contacts()
    initial_fallen = body.fallen()
    body.step()
    mujoco.mj_forward(body.model, body.data)
    return {
        'initial_contact': before,
        'stepped_contact': body.contacts(),
        'initial_fallen': initial_fallen,
        'stepped_fallen': body.fallen(),
    }


def palm_contact_fixture(body, side):
    mujoco.mj_resetData(body.model, body.data)
    roll = np.pi / 2 if side == 'right' else -np.pi / 2
    body.data.qpos[3:7] = (np.cos(roll / 2), np.sin(roll / 2), 0, 0)
    shoulder = body.joints[side + '_shoulder_roll']
    body.data.qpos[body.model.jnt_qposadr[shoulder]] = np.pi / 3
    body.data.qpos[2] += 3
    mujoco.mj_forward(body.model, body.data)
    palm = body.hands[side]
    vertical_axis = body.data.geom_xmat[palm].reshape(3, 3)[2]
    vertical_radius = np.linalg.norm(vertical_axis * body.model.geom_size[palm])
    palm_bottom = body.data.geom_xpos[palm, 2] - vertical_radius
    clear = body.hand_contacts()
    body.data.qpos[2] -= palm_bottom + .0005
    mujoco.mj_forward(body.model, body.data)
    return {'clear': clear, 'planted': body.hand_contacts()}


def reflected_joint(name):
    if name.startswith('left_'):
        return 'right_' + name.removeprefix('left_'), 1
    if name.startswith('right_'):
        return 'left_' + name.removeprefix('right_'), 1
    return name, -1 if name.endswith(('_roll', '_yaw')) else 1


def reflected_velocity(body, velocity):
    reflected = np.empty_like(velocity)
    reflected[:3] = POLAR_REFLECTION * velocity[:3]
    reflected[3:6] = AXIAL_REFLECTION * velocity[3:6]
    for name, joint in body.joints.items():
        other, sign = reflected_joint(name)
        reflected[body.model.jnt_dofadr[body.joints[other]]] = sign * velocity[body.model.jnt_dofadr[joint]]
    return reflected


def reset_free_space(body, velocity):
    mujoco.mj_resetData(body.model, body.data)
    body.model.opt.gravity[:] = 0
    body.data.qpos[2] += 3
    body.data.qvel[:] = velocity
    mujoco.mj_forward(body.model, body.data)


def rollout(body, velocity, motor=None):
    reset_free_space(body, velocity)
    if motor is not None:
        _, maximum = body.model.actuator_ctrlrange[body.actuators[motor]]
        body.drive({motor: .15 * maximum})
    for _ in range(PULSE_STEPS):
        body.step()
    mujoco.mj_forward(body.model, body.data)
    return {
        'angles': body.angles(),
        'qpos': body.data.qpos.copy(),
        'qvel': body.data.qvel.copy(),
        'vestibular': body.vestibular(),
        'time': body.data.time,
        'contact_count': body.data.ncon,
    }


def reflect_sample(body, sample):
    angles = {}
    qpos = sample['qpos'].copy()
    qpos[:3] *= POLAR_REFLECTION
    qpos[4:7] *= AXIAL_REFLECTION
    for name, value in sample['angles'].items():
        other, sign = reflected_joint(name)
        angles[other] = sign * value
        qpos[body.model.jnt_qposadr[body.joints[other]]] = angles[other]
    return {
        'angles': angles,
        'qpos': qpos,
        'qvel': reflected_velocity(body, sample['qvel']),
        'vestibular': {
            'gyro': AXIAL_REFLECTION * sample['vestibular']['gyro'],
            'accel': POLAR_REFLECTION * sample['vestibular']['accel'],
        },
        'time': sample['time'],
        'contact_count': sample['contact_count'],
    }


def compare_samples(left, right):
    return {
        'qpos': float(np.max(np.abs(left['qpos'] - right['qpos']))),
        'qvel': float(np.max(np.abs(left['qvel'] - right['qvel']))),
        'gyro': float(np.max(np.abs(left['vestibular']['gyro'] - right['vestibular']['gyro']))),
        'accel': float(np.max(np.abs(left['vestibular']['accel'] - right['vestibular']['accel']))),
        'time': abs(left['time'] - right['time']),
        'contacts': abs(left['contact_count'] - right['contact_count']),
    }


def pulse_checks(body):
    pulses, mirrors = [], []
    for seed in SEEDS:
        velocity = np.random.default_rng(seed).normal(0, .002, body.model.nv)
        baseline = rollout(body, velocity)
        for name in body.joints:
            sample = rollout(body, velocity, name)
            delta = sample['angles'][name] - baseline['angles'][name]
            pulses.append({'seed': seed, 'joint': name, 'delta_rad': delta})
        for joint in ('elbow', 'hip_roll', 'ankle_roll'):
            for side in ('left', 'right'):
                name = side + '_' + joint
                other, _ = reflected_joint(name)
                straight = rollout(body, velocity, name)
                straight_repeat = rollout(body, velocity, name)
                one_seam = reflect_sample(body, straight)
                physical_swap = rollout(body, reflected_velocity(body, velocity), other)
                two_seams = reflect_sample(body, one_seam)
                mirrors.append({
                    'seed': seed,
                    'source': name,
                    'straight': compare_samples(straight, straight_repeat),
                    'one_seam_and_physical_swap': compare_samples(one_seam, physical_swap),
                    'two_seams': compare_samples(two_seams, straight),
                })
    return pulses, mirrors


def probe(morphology):
    body = SpatialBody(morphology=morphology)
    result = {
        'geometry': geometry(body),
        'ports': port_contract(body),
        'neutral_smoke': neutral_smoke(body),
        'palms': {side: palm_contact_fixture(body, side) for side in body.hands},
    }
    result['pulses'], result['mirror'] = pulse_checks(body)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        parser.error(f'result already exists: {args.out}')
    legacy = SpatialBody()
    assert list(legacy.joints) == list(JOINTS)
    assert legacy.fall_height == .55 and all(legacy.contacts().values())
    profiles = {name: probe(name) for name in ('human', 'toddler')}
    with args.out.open('x', encoding='utf-8') as target:
        json.dump({'seeds': SEEDS, 'profiles': profiles}, target, indent=2, allow_nan=False)

    adult, toddler = profiles['human'], profiles['toddler']
    assert adult['ports'] == toddler['ports']
    assert adult['geometry']['fall_height_m'] == .55
    assert np.isclose(toddler['geometry']['mass_kg'], 13)
    for name, result in profiles.items():
        smoke = result['neutral_smoke']
        positive = sum(pulse['delta_rad'] > 0 for pulse in result['pulses'])
        worst_mirror = max(error for trial in result['mirror'] for step, errors in trial.items()
                           if step not in {'seed', 'source'} for error in errors.values())
        print(name, result['geometry'], 'contacts', smoke, 'positive pulses',
              f"{positive}/{len(result['pulses'])}", 'worst mirror error', worst_mirror)
        assert positive == len(result['pulses'])
        assert all(smoke['initial_contact'].values()) and all(smoke['stepped_contact'].values())
        assert not smoke['initial_fallen'] and not smoke['stepped_fallen']
        assert worst_mirror < MIRROR_TOLERANCE
        for side, fixture in result['palms'].items():
            assert not any(fixture['clear'].values())
            assert fixture['planted'] == {palm: palm == side for palm in result['palms']}


if __name__ == '__main__':
    main()
