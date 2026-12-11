"""Spatial body interface and neutral-standing diagnostic; no locomotion claim."""
import json
from pathlib import Path
import numpy as np
import mujoco
from spatial_body import SpatialBody, JOINTS

SEEDS = (11, 29, 47)


def pulse(seed, name):
    body = SpatialBody()
    body.model.opt.gravity[:] = 0
    rng = np.random.default_rng(seed)
    # Perturb only the free root velocity; compare against an unforced matched twin.
    start_velocity = rng.normal(0, .002, body.model.nv)
    trajectories = []
    for force in (0., 20.):
        d = mujoco.MjData(body.model)
        d.qvel[:] = start_velocity
        body.data = d
        mujoco.mj_forward(body.model, d)
        body.drive({name: force})
        for _ in range(50): body.step()
        trajectories.append(body.angles())
    delta = {n: trajectories[1][n] - trajectories[0][n] for n in JOINTS}
    return dict(seed=seed, joint=name, target_delta=delta[name], cross_delta=delta)


def stand(seed, active):
    b = SpatialBody()
    rng = np.random.default_rng(seed)
    b.data.qvel[:] = rng.normal(0, .005, b.model.nv)
    mujoco.mj_forward(b.model, b.data)
    initial = b.contacts()
    trace = []
    for i in range(1500):
        if active:
            q, v = b.angles(), b.velocities()
            b.drive({n: np.clip(-80*q[n]-8*v[n], -80, 80) for n in JOINTS})
        if i % 50 == 0:
            trace.append(dict(t=round(i*.002, 2), z=float(b.data.qpos[2]), contacts=b.contacts(),
                              angles=b.angles()))
        b.step()
        if b.fallen(): break
    return dict(seed=seed, active=active, initial_contacts=initial, fell=b.fallen(),
                duration=round((i+1)*.002, 3), trace=trace)


def main():
    b = SpatialBody()
    assert len(set(b.joints.values())) == len(JOINTS) and min(b.joints.values()) >= 0
    assert len(set(b.actuators.values())) == len(JOINTS) and min(b.actuators.values()) >= 0
    pulses = [pulse(seed, name) for seed in SEEDS for name in JOINTS]
    stands = [stand(seed, active) for seed in SEEDS for active in (False, True)]
    print('mass', float(b.model.body_mass.sum()), 'joints', len(JOINTS),
          'positive pulse', sum(p['target_delta'] > 0 for p in pulses), '/', len(pulses))
    for r in stands: print('seed',r['seed'],'PD',r['active'],'contacts',r['initial_contacts'],'fell',r['fell'],'time',r['duration'])
    out = Path(__file__).parent / 'results/spatial_body_20261211.json'
    with out.open('x', encoding='utf-8') as f:
        json.dump(dict(mass=float(b.model.body_mass.sum()), joints=JOINTS, pulses=pulses, stands=stands), f, indent=2)
    assert all(p['target_delta'] > 0 for p in pulses), 'actuator sign check failed'
    assert all(all(r['initial_contacts'].values()) for r in stands), 'initial foot contact missing'

if __name__ == '__main__': main()
