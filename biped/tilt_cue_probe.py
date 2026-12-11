"""Matched physical sensor replays: can the current relay map retain tilt evidence?

Isolated frozen volumes, no action and no hidden simulator truth at the port.
Pitch case rotates; translation case stays level with matching specific force.
"""
import json
from pathlib import Path
import numpy as np
from body_map import BodyMap, CHANNELS
from spatial_body import JOINTS

DT, N, START, STOP = .02, 90, 20, 40


def cases(condition):
    # Smooth bounded rotation: no discontinuity in angular velocity at either end.
    t = np.arange(N) * DT
    x = np.clip((t - START * DT) / ((STOP - START) * DT), 0, 1)
    angle = .35 * (3*x*x - 2*x*x*x)
    omega = np.where((x > 0) & (x < 1), .35 * (6*x - 6*x*x) / ((STOP-START)*DT), 0)
    accel = np.stack([-9.81*np.sin(angle), np.zeros(N), 9.81*np.cos(angle)], axis=1)
    # With level head, this world acceleration plus gravity gives the same specific force.
    translation_world_accel = accel - np.array([0., 0., 9.81])
    gyro_tilt = np.stack([np.zeros(N),omega,np.zeros(N)],axis=1)
    gyro_move = np.zeros_like(gyro_tilt)
    if condition == 'missing': gyro_tilt[START:STOP+1] = 0
    elif condition == 'bias': gyro_move = gyro_tilt.copy()
    elif condition != 'clean': raise ValueError(condition)
    return angle, translation_world_accel, accel, gyro_tilt, gyro_move


def trial(seed, density, placement, condition):
    angle, world_accel, accelerometer, gyro_a, gyro_b = cases(condition)
    a, b = BodyMap(seed,density,placement), BodyMap(seed,density,placement)
    q = {name: 0. for name in JOINTS}
    out = []
    for t in range(N):
        ra = a.step(q, dict(gyro=gyro_a[t], accel=accelerometer[t]))
        rb = b.step(q, dict(gyro=gyro_b[t], accel=accelerometer[t]))
        va=np.array([ra[n] for n in CHANNELS]); vb=np.array([rb[n] for n in CHANNELS])
        out.append(dict(tick=t, theta=float(angle[t]), move_world_accel=world_accel[t].tolist(),
                        accelerometer=accelerometer[t].tolist(), gyro_tilt=gyro_a[t].tolist(),
                        gyro_translation=gyro_b[t].tolist(), tilt_map=va.tolist(), translation_map=vb.tolist(),
                        separation=float(np.max(np.abs(va-vb)))))
    return dict(seed=seed,density=density,placement=placement,condition=condition,trace=out)


def main():
    rows=[]
    for seed in (1,2,3):
        for density in (.5,1.,2.,3.):
            for placement in (11,29,47):
                for condition in ('clean','missing','bias'):
                    rows.append(trial(seed,density,placement,condition))
                print('seed',seed,'density',density,'placement',placement,flush=True)
    for c in ('clean','missing','bias'):
        q=[r for r in rows if r['condition']==c]
        print(c, 'median separation at ticks 30/40/70/89',
              *[round(float(np.median([r['trace'][t]['separation'] for r in q])),6) for t in (30,40,70,89)],flush=True)
    path=Path(__file__).parent/'results/tilt_cue_20261211.json'
    with path.open('x',encoding='utf-8') as f: json.dump(dict(dt=DT,channels=CHANNELS,rows=rows),f,indent=2)

if __name__ == '__main__': main()
