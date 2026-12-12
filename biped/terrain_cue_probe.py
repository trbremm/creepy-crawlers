"""Isolated human terrain fixtures and fixed-input effort replay."""
import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

from effort import HandEffort
from human_terrain import TerrainFixture
from spatial_body import SpatialBody


SEEDS = (123, 527, 941)
SPEED = 0.6


def forward(body):
    mujoco.mj_forward(body.model, body.data)


def sole_bottom(body, geom):
    """Four bottom corners of a box sole in world metres."""
    dx, dy, dz = body.model.geom_size[geom]
    corners = np.array([(x, y, -dz) for x in (-dx, dx) for y in (-dy, dy)])
    return corners @ body.data.geom_xmat[geom].reshape(3, 3).T + body.data.geom_xpos[geom]


def diagnostic_patches(body):
    """Ground reaction normal in sole axes, normal load in N and geom name."""
    by_foot = {geom: [] for geom in body.feet.values()}
    force = np.zeros(6)
    for i, contact in enumerate(body.data.contact):
        if contact.efc_address < 0:
            continue
        ground, sole = contact.geom1, contact.geom2
        sign = 1
        if sole in body.ground_geoms:
            ground, sole = sole, ground
            sign = -1
        if ground not in body.ground_geoms or sole not in by_foot:
            continue
        mujoco.mj_contactForce(body.model, body.data, i, force)
        if force[0] <= 1.0:
            continue
        normal = sign * contact.frame[:3]
        sole_normal = body.data.geom_xmat[sole].reshape(3, 3).T @ normal
        by_foot[sole].append((sole_normal, float(force[0]), body.model.geom(ground).name))
    return {side: by_foot[geom] for side, geom in body.feet.items()}


def support_sample(kind, x, y, direction, expected_pitch_deg, expected_geom):
    """Prescribed stance geometry with a shallow overlap for a loaded sample."""
    fixture = TerrainFixture(kind)
    body = SpatialBody(morphology='human', terrain=fixture)
    yaw = 0 if direction == 1 else np.pi
    yaw_quat, pitch_quat = np.zeros(4), np.zeros(4)
    mujoco.mju_axisAngle2Quat(yaw_quat, np.array([0., 0., 1.]), yaw)
    mujoco.mju_axisAngle2Quat(pitch_quat, np.array([0., 1., 0.]), -np.deg2rad(expected_pitch_deg))
    mujoco.mju_mulQuat(body.data.qpos[3:7], yaw_quat, pitch_quat)
    body.data.qpos[:2] = (x, y)
    forward(body)
    clearance = min(z - fixture.diagnostic_height(px, py)
                    for geom in body.feet.values() for px, py, z in sole_bottom(body, geom))
    body.data.qpos[2] -= clearance + 0.0003
    forward(body)

    heading = np.array([float(direction), 0., 0.])
    detected = {}
    for side, patches in diagnostic_patches(body).items():
        # Ideal attitude reference for this fixture. A local estimate would
        # combine vestibular and joint measurements through the body chain.
        sole_to_world = body.data.geom_xmat[body.feet[side]].reshape(3, 3)
        loaded = [(sole_to_world @ normal, force, name) for normal, force, name in patches]
        support = [(normal, force, name) for normal, force, name in loaded if normal[2] > 0.5]
        total_normal = sum((normal * force for normal, force, _ in support), np.zeros(3))
        pitch_deg = (float(np.rad2deg(np.arctan2(-total_normal @ heading, total_normal[2])))
                     if support else None)
        detected[side] = dict(pitch_deg=pitch_deg, load_n=sum(force for _, force, _ in support),
                              geoms=sorted({name for _, _, name in support}))
    contacted = body.contacts()
    passed = all(contacted[side] and row['geoms'] == [expected_geom]
                 and row['pitch_deg'] is not None and abs(row['pitch_deg'] - expected_pitch_deg) <= .25
                 for side, row in detected.items())
    return dict(passed=passed, expected_pitch_deg=expected_pitch_deg,
                expected_geom=expected_geom, feet=detected, contact=contacted)


def initial_edge_state(body, gap, y, edge_x):
    body.data.qpos[1] = y
    corners = np.concatenate([sole_bottom(body, geom) for geom in body.feet.values()])
    body.data.qpos[0] += edge_x - gap - corners[:, 0].max()
    body.data.qpos[2] += .02 - corners[:, 2].min()
    body.data.qvel[0] = SPEED
    body.data.qvel[2] = -.02
    forward(body)


def edge_trace(kind, gap, y):
    fixture = TerrainFixture(kind)
    body = SpatialBody(morphology='human', terrain=fixture)
    initial_edge_state(body, gap, y, fixture.edge_x)
    samples = []
    for _ in range(50):
        forward(body)
        corners = np.concatenate([sole_bottom(body, geom) for geom in body.feet.values()])
        contacts = body.contacts()
        vest = body.vestibular()
        patches = diagnostic_patches(body)
        ankle_names = [name for name in body.joints if 'ankle' in name]
        angles, velocities = body.angles(), body.velocities()
        patch_list = [patch for patches_on_foot in patches.values() for patch in patches_on_foot]
        front_force = sum(force for normal, force, _ in patch_list if normal[0] < -.5)
        support_force = sum(force * normal[2] for normal, force, _ in patch_list if normal[2] > .5)
        samples.append(dict(
            time_s=float(body.data.time), contact=contacts, front_n=front_force,
            sole_up_support_n=float(support_force),
            patch_geoms=sorted({name for _, _, name in patch_list}),
            sensed=[*contacts.values(), *vest['gyro'].tolist(), *vest['accel'].tolist(),
                    *(angles[name] for name in ankle_names), *(velocities[name] for name in ankle_names)],
            translated_clearance_m=min(float(z) - fixture.diagnostic_height(x + .04, y0)
                                       for x, y0, z in corners),
            speed_mps=float(body.data.qvel[0]),
            front_x_m=float(corners[:, 0].max()),
        ))
        body.step()
    return samples


def effort_replay(trace, phase=0):
    """Run the planar reference filter on fixed speed with no slope input.

    Phase shifts the filter tick through one cycle with matched neutral history.
    """
    effort = HandEffort(etick=25)
    for _ in range(phase):
        effort({'comv': SPEED}, SPEED)
    return [effort({'comv': row['speed_mps']}, SPEED) for row in trace]


def edge_pair(gap, y):
    flat = edge_trace('flat', gap, y)
    step = edge_trace('step', gap, y)
    first_touch = next((i for i, row in enumerate(step) if any(row['contact'].values())), None)
    first_front = next((i for i, row in enumerate(step) if row['front_n'] > 1.), None)
    first_flat = next((i for i, row in enumerate(flat) if any(row['contact'].values())), None)
    end = min(i if i is not None else len(flat) for i in (first_touch, first_flat))
    pre = [np.max(np.abs(np.subtract(a['sensed'], b['sensed']))) for a, b in zip(flat[:end], step[:end])]
    effort_deltas = []
    for phase in range(25):
        a = effort_replay(flat, phase)
        b = effort_replay(step, phase)
        effort_deltas.extend(abs(x - y) for x, y in zip(a[:end], b[:end]))
    effort_difference = max(effort_deltas, default=None)
    clearance = [flat[0]['translated_clearance_m'], step[0]['translated_clearance_m']]
    passed = (bool(pre) and max(pre) <= 1e-8 and effort_difference == 0.
              and clearance[0] > 0 > clearance[1] and first_touch is not None
              and first_front == first_touch and first_flat is not None and first_touch < first_flat
              and 'terrain_tread_0' in step[first_touch]['patch_geoms']
              and step[first_touch]['sole_up_support_n'] == 0.
              and flat[first_flat]['front_n'] == 0. and flat[first_flat]['sole_up_support_n'] > 1.)
    return dict(passed=passed, flat_first_touch=flat[first_flat] if first_flat is not None else None,
                step_first_touch=step[first_touch] if first_touch is not None else None,
                step_first_front=step[first_front] if first_front is not None else None,
                compared_precontact_samples=end, max_precontact_signal_delta=float(max(pre)) if pre else None,
                max_precontact_effort_delta=effort_difference, initial_translated_clearance_m=clearance,
                final_effort=[effort_replay(flat)[-1], effort_replay(step)[-1]])


def flat_parity(y):
    reference = SpatialBody(morphology='human')
    fixture = SpatialBody(morphology='human', terrain=TerrainFixture())
    for body in (reference, fixture):
        initial_edge_state(body, .02, y, .8)
    max_state_delta = 0.0
    contacts_match = True
    for _ in range(50):
        reference.step()
        fixture.step()
        contacts_match &= reference.contacts() == fixture.contacts()
        for field in ('qpos', 'qvel', 'sensordata'):
            max_state_delta = max(max_state_delta,
                                  float(np.max(np.abs(getattr(reference.data, field) - getattr(fixture.data, field)))))
    return dict(passed=max_state_delta == 0. and contacts_match, max_state_delta=max_state_delta,
                contacts_match=contacts_match)


def run():
    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        y, gap = float(rng.uniform(-.08, .08)), float(rng.uniform(.018, .022))
        rows.append(dict(
            seed=seed, lateral_m=y, initial_toe_gap_m=gap,
            flat_parity=flat_parity(y),
            flat=support_sample('flat', 2., y, 1, 0., 'floor'),
            uphill=support_sample('ramp', 2., y, 1, 3., 'terrain_ramp'),
            downhill=support_sample('ramp', 2., y, -1, -3., 'terrain_ramp'),
            step_top=support_sample('step', 1.6, y, 1, 0., 'terrain_tread_0'),
            stairs=[support_sample('stairs', (start + end)/2 - direction * .07, y,
                                    direction, 0., f'terrain_tread_{i}')
                    for direction in (1, -1)
                    for i, (start, end, _) in enumerate(TerrainFixture('stairs').treads)],
            edge=edge_pair(gap, y)))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    rows = run()
    output = json.dumps(rows, indent=2, allow_nan=False)
    if args.out:
        with args.out.open('x', encoding='utf-8') as file:
            file.write(output + '\n')
    else:
        print(output)
    for row in rows:
        passed = all(row[key]['passed'] for key in ('flat_parity', 'flat', 'uphill', 'downhill', 'step_top', 'edge'))
        if not (passed and all(stair['passed'] for stair in row['stairs'])):
            raise SystemExit(1)


if __name__ == '__main__':
    main()
