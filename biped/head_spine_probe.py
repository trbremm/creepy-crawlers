"""Matched physical states: head gyro from root versus upper-spine rotation."""
import json
from pathlib import Path
import numpy as np
import mujoco
from spatial_body import SpatialBody, JOINTS
from body_map import BodyMap, CHANNELS


def state(axis, rate, source):
    body=SpatialBody()
    body.model.opt.gravity[:]=0
    body.model.geom_contype[:]=0; body.model.geom_conaffinity[:]=0
    body.data.qvel[:]=0
    xyz={'roll':0,'pitch':1,'yaw':2}
    if source=='root': body.data.qvel[3+xyz[axis]]=rate
    else: body.data.qvel[body.model.jnt_dofadr[body.joints['spine_upper_'+axis]]]=rate
    mujoco.mj_forward(body.model,body.data)
    sensor=body.vestibular(); q=body.angles(); vel=body.velocities()
    assert np.isclose(sensor['gyro'][xyz[axis]],rate,atol=1e-8)
    return sensor,q,vel


def main():
    rows=[]
    for axis in ('roll','pitch','yaw'):
        for rate in (-1.1,-.7,-.3,.3,.7,1.1):
            a,qa,va=state(axis,rate,'root'); b,qb,vb=state(axis,rate,'spine')
            diffs={k:float(np.max(np.abs(a[k]-b[k]))) for k in ('gyro','accel')}
            assert all(qa[n]==qb[n] for n in JOINTS)
            maps=[]
            for k,(sensor,q) in enumerate(((a,qa),(b,qb))):
                bm=BodyMap(seed=1,density=1.,placement=11)
                for _ in range(20): result=bm.step(q,sensor)
                maps.append(np.array([result[n] for n in CHANNELS]))
            row=dict(axis=axis,rate=rate,gyro_difference=diffs['gyro'],accel_difference=diffs['accel'],
                     volume_max_difference=float(np.max(np.abs(maps[0]-maps[1]))),
                     local_spine_velocity_root=va['spine_upper_'+axis],
                     local_spine_velocity_spine=vb['spine_upper_'+axis],
                     root_sensor={k:v.tolist() for k,v in a.items()},spine_sensor={k:v.tolist() for k,v in b.items()})
            rows.append(row)
            print(axis,rate,'gyro',f"{diffs['gyro']:.6g}",'accel',f"{diffs['accel']:.6g}",
                  'map',f"{row['volume_max_difference']:.6g}",'local joint rate',f"{va['spine_upper_'+axis]:.2f}/{vb['spine_upper_'+axis]:.2f}",flush=True)
    out=Path(__file__).parent/'results/head_spine_20261211.json'
    with out.open('x',encoding='utf-8') as f: json.dump(dict(rows=rows),f,indent=2)

if __name__=='__main__': main()
