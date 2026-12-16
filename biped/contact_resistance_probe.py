"""Physical contact, gravity and damping controls for the resistance scaffold."""
import json
from pathlib import Path
import mujoco
import numpy as np


def episode(sign, wall, gravity=0., damping=.05):
    wall_geom = (f'<geom name="wall" type="box" pos="{-sign*.16} 0 -.28" size=".02 .1 .25"/>' if wall else '')
    xml = f'''<mujoco><option timestep=".002" gravity="0 0 {gravity}"/>
      <default><geom friction="0 0 0" condim="1"/></default><worldbody>{wall_geom}
      <body><joint name="j" type="hinge" axis="0 1 0" damping="{damping}" armature=".01"/>
      <geom name="link" type="capsule" fromto="0 0 0 0 0 -.4" size=".025" mass="1"/>
      </body></worldbody><actuator><motor joint="j"/></actuator></mujoco>'''
    m = mujoco.MjModel.from_xml_string(xml); d = mujoco.MjData(m)
    rows = []
    for tick in range(600):
        d.ctrl[0] = sign * (1.5 if tick < 300 else -1.5)
        mujoco.mj_forward(m, d)
        if tick % 5 == 0:
            load = float(d.qfrc_constraint[0] + d.qfrc_applied[0])
            direction = np.sign(d.ctrl[0]); force = np.zeros(6)
            total = 0.
            for i in range(d.ncon):
                mujoco.mj_contactForce(m, d, i, force); total += float(force[0])
            rows.append(dict(tick=tick, angle=float(d.qpos[0]), velocity=float(d.qvel[0]),
                             command=float(d.ctrl[0]), constraint=load, opposing=max(0., -direction * load),
                             passive=float(d.qfrc_passive[0]), bias=float(d.qfrc_bias[0]), contact=total))
        mujoco.mj_step(m, d)
    return dict(sign=sign, wall=wall, gravity=gravity, damping=damping, trace=rows)


def main():
    rows = [episode(sign, wall) for sign in (-1, 1) for wall in (False, True)]
    rows += [episode(1, False, gravity=g, damping=d) for g, d in ((-9.81, .05), (0., 2.))]
    for r in rows:
        first = [x for x in r['trace'] if x['tick'] < 300]
        last = [x for x in r['trace'] if x['tick'] >= 550]
        r['peak_contact'] = max(x['contact'] for x in first)
        r['peak_opposition'] = max(x['opposing'] for x in first)
        r['late_opposition'] = max(x['opposing'] for x in last)
        r['peak_passive'] = max(abs(x['passive']) for x in first)
        r['peak_bias'] = max(abs(x['bias']) for x in first)
        print(r['sign'], r['wall'], r['gravity'], r['damping'], 'contact', round(r['peak_contact'], 3),
              'opposition', round(r['peak_opposition'], 3), 'late', round(r['late_opposition'], 3), flush=True)
    path = Path(__file__).parent / 'results/contact_resistance_20261211.json'
    with path.open('x', encoding='utf-8') as f: json.dump(rows, f, indent=1)


if __name__ == '__main__':
    main()
