"""Does a standing servo carry across growth? (BACKLOG 2.1, standing part)

Three handwritten joint servos at every growth stage, gains fixed in body units
(W weight, L hip height, T = sqrt(L/g)):
  neutral  the 12-11 adult servo (220/16 and 65/6) converted to body units
  stiff    one stiffness for all leg joints and one for the trunk (W L units)
  load     each joint's stiffness = 5 x the gravity load it carries (growth.load_stiffness)

    python biped/growth_probe.py --out biped/results/growth_stand_<tag>.json
"""
import argparse
import json
from pathlib import Path

import mujoco
import numpy as np

if __package__:
    from .growth import body_units
    from .growth_support import BASE, Support
    from .spatial_body import SpatialBody
else:
    from growth import body_units
    from growth_support import BASE, Support
    from spatial_body import SpatialBody

ADULT_L, ADULT_T = 0.9275, np.sqrt(0.9275 / 9.81)
W_A = 686.7
NEUTRAL = {'leg': (220 / (W_A * ADULT_L), 16 / (W_A * ADULT_L * ADULT_T)),
           'body': (65 / (W_A * ADULT_L), 6 / (W_A * ADULT_L * ADULT_T))}
STIFF = {'leg': (1.5, 0.12), 'body': (0.4, 0.04)}
LEG = ('_ankle_', '_hip_', '_knee')


class Units:
    def __init__(self, body):
        u = body_units(body.model)
        self.W, self.L, self.T = u['weight_n'], u['hip_m'], u['time_s']
        self.dt = body.model.opt.timestep
        self.axis_x = {n: float(body.model.jnt_axis[j][0]) for n, j in body.joints.items()}


def servo(body, units, gains, targets):
    angles, rates = body.angles(), body.velocities()
    torque = {}
    for joint in body.joints:
        k, d = gains['leg' if any(p in joint for p in LEG) else 'body']
        k, d = k * units.W * units.L, d * units.W * units.L * units.T
        torque[joint] = k * (targets.get(joint, 0.0) - angles[joint]) - d * rates[joint]
    return torque


def perturb(body, units, seed, side):
    rng = np.random.default_rng(seed)
    sign = 1 if side == 'right' else -1
    v = rng.uniform((-0.035, -0.035, -0.07, -0.07), (0.035, 0.035, 0.07, 0.07))
    v *= [1, sign, sign, 1]
    lin = np.sqrt(units.L / ADULT_L)          # body-unit speed
    body.data.qvel[[0, 1]] = v[:2] * lin
    body.data.qvel[[3, 4]] = v[2:] / lin
    mujoco.mj_forward(body.model, body.data)
    return v.tolist()


def stand_trial(g, mode, seed, side, horizon_T=30.0, kick=3.0):
    """Stand still under a kicked start. mode: neutral | stiff (body units) | load (load-referenced)."""
    body = SpatialBody(morphology='human', growth=g)
    u = Units(body)
    perturb(body, u, seed, side)
    body.data.qvel[[0, 1, 3, 4]] *= kick
    mujoco.mj_forward(body.model, body.data)
    if mode == 'load':
        p = dict(BASE, Kp=0.0, Kd=0.0, Kx=0.0, Kxd=0.0, Kr=0.0, Krp=0.0, tf=0.0)
        ctl = Support(body, p, loadgain=False)
    steps = int(round(horizon_T * u.T / u.dt))
    for i in range(steps):
        if body.fallen():
            return i * u.dt / u.T
        if mode == 'load':
            tq = ctl(0.0, 'left')
        else:
            tq = servo(body, u, NEUTRAL if mode == 'neutral' else STIFF, {})
        body.drive(tq)
        body.step()
    return horizon_T


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path)
    ap.add_argument('--seeds', type=int, default=8)
    a = ap.parse_args()
    if a.out and a.out.exists():
        ap.error(f'output exists: {a.out}')
    seeds = [500_000 + i for i in range(a.seeds)]
    report = {'mujoco': mujoco.__version__, 'seeds': seeds, 'horizon_T': 30.0, 'kick': 3.0, 'rows': []}
    for g in (0.0, 0.25, 0.5, 0.75, 1.0):
        for mode in ('neutral', 'stiff', 'load'):
            stood = [stand_trial(g, mode, s, side) for s in seeds for side in ('right', 'left')]
            report['rows'].append({'g': g, 'mode': mode, 'stood_T': stood})
            print(f'g={g:.2f} {mode:8s} stood 30 T in {sum(t >= 30 for t in stood)}/{len(stood)}, '
                  f'median {np.median(stood):.1f} T', flush=True)
    if a.out:
        with a.out.open('x') as f:
            json.dump(report, f, indent=1)


if __name__ == '__main__':
    main()
