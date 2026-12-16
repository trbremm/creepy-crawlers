"""Replay support histories and test their first-lift readouts in free physics."""
import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

if __package__:
    from .human_walk import HumanWalkPolicy, LiftUrge, diagnostic_sole_loads, other
    from .spatial_body import SpatialBody
else:
    from human_walk import HumanWalkPolicy, LiftUrge, diagnostic_sole_loads, other
    from spatial_body import SpatialBody


MODES = ('touch', 'instant', 'sustained', 'neutral')
SEEDS = (101, 202, 303)
ADVANCE_MPS = 0.30


def isolated_replay():
    dt = 0.002
    balanced, transferred = (0.50, 0.50), (0.90, 0.10)
    sustained = [balanced] * 30 + [transferred] * 30
    brief = [balanced] * 50 + [transferred] * 10
    result = {}
    for mode in MODES:
        gate = LiftUrge(mode)
        terminals = {}
        for label, loads in [('sustained', sustained), ('brief', brief)]:
            gate.reset()
            for support, swing in loads:
                urge = gate.update(ADVANCE_MPS, True, support, swing, dt)
            terminals[label] = urge
        result[mode] = terminals
    assert result == {
        'touch': {'sustained': 1.0, 'brief': 1.0},
        'instant': {'sustained': 1.0, 'brief': 1.0},
        'sustained': {'sustained': 1.0, 'brief': 0.0},
        'neutral': {'sustained': 0.0, 'brief': 0.0},
    }

    controls = {}
    gate = LiftUrge()
    for label, sample in [('reload', (ADVANCE_MPS, True, *balanced)),
                          ('missing', (ADVANCE_MPS, True, None, None)),
                          ('zero_desire', (0.0, True, *transferred)),
                          ('reset', (ADVANCE_MPS, True, *transferred))]:
        gate.reset()
        for support, swing in sustained:
            urge = gate.update(ADVANCE_MPS, True, support, swing, dt)
        assert urge == 1.0
        if label == 'reset':
            gate.reset()
        controls[label] = gate.update(*sample, dt)
        assert controls[label] == 0.0
    return {'dt_s': dt, 'terminal_urge': result, 'release_urge': controls}


def lowest_sole_point(body, side):
    """Signed distance of the lowest corner of the entire sole to the floor."""
    geom = body.feet[side]
    vertical = body.data.geom_xmat[geom].reshape(3, 3)[2]
    return float(body.data.geom_xpos[geom, 2] -
                 np.abs(vertical) @ body.model.geom_size[geom])


def live_trial(seed, side, mode):
    body = SpatialBody(morphology='human')
    policy = HumanWalkPolicy(lift_side=side, reaction=mode)
    rng = np.random.default_rng(seed)
    sign = 1 if side == 'right' else -1
    initial = rng.uniform((-0.035, -0.035, -0.07, -0.07),
                          (0.035, 0.035, 0.07, 0.07))
    initial *= [1, sign, sign, 1]
    body.data.qvel[[0, 1, 3, 4]] = initial
    mujoco.mj_forward(body.model, body.data)

    opposite = other(side)
    dt = body.model.opt.timestep
    weight = body.model.body_mass.sum() * np.linalg.norm(body.model.opt.gravity)
    pelvis = body.model.body('pelvis').id
    samples, pulse = [], []
    contact_sequence = []
    fallen = False
    standing = False
    peak_clearance = max(0.0, lowest_sole_point(body, side))
    minimum_sole_m = 0.0
    for tick in range(round(0.90 / dt) + 1):
        time_s = round(tick * dt, 6)
        speed = ADVANCE_MPS if time_s >= 0.20 else 0.0
        contacts = body.contacts()
        loads = diagnostic_sole_loads(body)
        support_bw, swing_bw = loads[opposite] / weight, loads[side] / weight
        clearance = lowest_sole_point(body, side)
        low_sole = min(clearance, lowest_sole_point(body, opposite))
        minimum_sole_m = min(minimum_sole_m, low_sole)
        peak_clearance = max(peak_clearance, clearance)
        fallen |= body.fallen()
        if time_s == 0.20:
            standing = all(contacts.values()) and not fallen
        if not contact_sequence or contact_sequence[-1][1] != contacts:
            contact_sequence.append([time_s, contacts])
        samples.append([time_s, speed, contacts[opposite], support_bw, swing_bw])
        if policy.lift_started_s is not None:
            pulse_age = time_s - policy.lift_started_s
            if pulse_age <= 0.100 + 1e-12:
                pulse.append((clearance, support_bw, low_sole, fallen))
        if tick == round(0.90 / dt):
            break
        torque = policy(body, speed, 0.0)
        body.drive(torque)
        body.step()
        mujoco.mj_forward(body.model, body.data)

    supported_clearance = max((clearance for clearance, load, _, _ in pulse
                               if load >= 0.65), default=None)
    supported_lift = (supported_clearance is not None and supported_clearance >= 0.010
                      and min(row[2] for row in pulse) >= -0.004
                      and not pulse[-1][3])
    heading = float(np.arctan2(body.data.xmat[pelvis, 3], body.data.xmat[pelvis, 0]))
    result = {
        'seed': seed,
        'lift_side': side,
        'mode': mode,
        'initial_velocity_vx_vy_wx_wy': initial.tolist(),
        'standing_at_200ms': standing,
        'lift_start_s': (round(policy.lift_started_s, 6)
                         if policy.lift_started_s is not None else None),
        'supported_lift': supported_lift,
        'supported_pulse_clearance_m': supported_clearance,
        'peak_sole_clearance_m': peak_clearance,
        'minimum_sole_height_m': minimum_sole_m,
        'fallen_by_900ms': fallen,
        'contact_sequence': contact_sequence,
        'net_forward_m': float(body.data.xpos[pelvis, 0]),
        'heading_error_rad': heading,
    }
    if mode == 'neutral':
        result['support_history'] = samples
    return result


def fixed_replay(history, dt):
    result = {}
    for mode in MODES:
        gate = LiftUrge(mode)
        first = None
        for time_s, speed, touching, support, swing in history[:-1]:
            urge = gate.update(speed, touching, support, swing, dt)
            if urge and first is None:
                first = time_s
        result[mode] = first
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    if args.out is not None and args.out.exists():
        parser.error(f'output exists: {args.out}')
    report = {
        'mujoco': mujoco.__version__,
        'numpy': np.__version__,
        'dt_s': 0.002,
        'support_history_columns': [
            'time_s', 'desired_forward_speed_mps', 'support_touch', 'support_bw', 'swing_bw',
        ],
        'isolated': isolated_replay(),
        'live': [],
    }
    for seed in SEEDS:
        for side in ('right', 'left'):
            for mode in MODES:
                trial = live_trial(seed, side, mode)
                if mode == 'neutral':
                    trial['fixed_replay_lift_start_s'] = fixed_replay(
                        trial['support_history'], report['dt_s'])
                report['live'].append(trial)
                print(f'{seed} {side:5s} {mode:9s} '
                      f'stand={trial["standing_at_200ms"]} lift_s={trial["lift_start_s"]} '
                      f'supported={trial["supported_lift"]} '
                      f'fall={trial["fallen_by_900ms"]}')
    if args.out is not None:
        with args.out.open('x', encoding='utf-8') as out:
            json.dump(report, out, indent=2, allow_nan=False)
            out.write('\n')


if __name__ == '__main__':
    main()
