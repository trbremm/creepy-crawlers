"""Validate head vestibular sensors and screen the relay-volume body-signal map."""
import json
from pathlib import Path
import numpy as np
import mujoco
from spatial_body import SpatialBody, JOINTS
from body_map import BodyMap, CHANNELS, SCALES


def static_fixture(quat):
    xml = f'''<mujoco><worldbody><body name="head" quat="{quat}"><freejoint/>
      <geom type="sphere" size=".1" mass="1"/><site name="ear"/></body></worldbody>
      <equality><weld body1="head" solimp=".9999 .9999 .001"/></equality>
      <sensor><gyro site="ear"/><accelerometer site="ear"/></sensor></mujoco>'''
    m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    return d.sensordata.copy()


def physical():
    level = static_fixture('1 0 0 0')
    roll = static_fixture('0.7071067811865476 0.7071067811865476 0 0')
    b = SpatialBody()
    b.model.geom_contype[:] = 0; b.model.geom_conaffinity[:] = 0
    mujoco.mj_forward(b.model, b.data)
    fall = b.vestibular()
    b.model.opt.gravity[:] = 0
    b.data.qvel[3:6] = [0, 0, 1]
    mujoco.mj_forward(b.model, b.data)
    spin = b.vestibular()
    b.data.qvel[:] = 0
    head_yaw = b.joints['spine_upper_yaw']
    b.data.qvel[b.model.jnt_dofadr[head_yaw]] = 1.
    mujoco.mj_forward(b.model, b.data)
    spine_spin = b.vestibular()
    assert np.allclose(level[:3], 0, atol=1e-8) and np.allclose(level[3:], [0,0,9.81], atol=.002)
    assert np.allclose(roll[3:], [0,9.81,0], atol=.002)
    assert np.linalg.norm(fall['accel']) < 1e-5
    assert np.allclose(spin['gyro'], [0,0,1], atol=1e-6)
    assert np.allclose(spine_spin['gyro'], [0,0,1], atol=1e-6)
    return dict(level=level.tolist(), roll=roll.tolist(), freefall={k:v.tolist() for k,v in fall.items()},
                spin={k:v.tolist() for k,v in spin.items()},
                spine_spin={k:v.tolist() for k,v in spine_spin.items()})


def screen(seed, density, placement):
    m = BodyMap(seed, density, placement)
    rows = []
    for t in range(60):
        sign = 1 if t < 20 or t >= 40 else -1
        norm = np.linspace(-.6,.6,len(CHANNELS),dtype=np.float32) * sign
        raw = norm*SCALES
        joints = dict(zip(JOINTS, raw[:len(JOINTS)]))
        vest = dict(gyro=raw[len(JOINTS):len(JOINTS)+3], accel=raw[-3:])
        y = m.step(joints, vest)
        rows.append(dict(t=t, target=norm.tolist(), output=[y[n] for n in CHANNELS]))
    x=np.array([r['target'] for r in rows]); y=np.array([r['output'] for r in rows])
    mask=np.array([t%20>=12 for t in range(60)])
    err=y[mask]-x[mask]
    return dict(seed=seed,density=density,placement=placement,rmse=float(np.sqrt(np.mean(err**2))),
                max_error=float(np.max(np.abs(err))), trace=rows)


def actual():
    b=SpatialBody(); m=BodyMap(1,1,71); out=[]
    for t in range(30):
        for _ in range(5): b.step()
        v=b.vestibular(); q=b.angles(); mapped=m.step(q,v)
        out.append(dict(t=t, joint_angles=q, vestibular={k:x.tolist() for k,x in v.items()}, map=mapped))
    return out


def main():
    check=physical()
    rows=[screen(seed,m,placement) for seed in (1,2,3) for m in (.5,1.,2.,3.) for placement in (11,29,47)]
    live=actual()
    for density in (.5,1.,2.,3.):
        vals=[x['rmse'] for x in rows if x['density']==density]
        print('density',density,'rmse mean/max',round(float(np.mean(vals)),4),round(max(vals),4))
    print('sensor physical checks passed; live samples',len(live))
    out=Path(__file__).parent/'results/body_map_20261211_spine.json'
    with out.open('x',encoding='utf-8') as f: json.dump(dict(sensor_checks=check,channels=CHANNELS,scales=SCALES.tolist(),rows=rows,live=live),f,indent=2)

if __name__ == '__main__': main()
