/** Isolated tentacle section, following sensory_capacitor_probe.mjs. */
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import {makeCapsuleShear, readCapsuleLoad, applyCapsuleShear} from '../../../docs/tentacle/spatial.mjs';

const mj = await loadMujoco();
const soft = process.argv.includes("--soft");
function trial(mode, side, reach) {
  // A fresh model per trial because the soft section modifies collision geometry.
  const m = mj.MjModel.from_xml_string(`<mujoco>
    <option gravity="0 0 0" timestep=".002" integrator="implicitfast"/>
    <worldbody>
      <body name="arm"><joint name="bend" type="hinge" axis="1 0 0"/>
        <geom name="skin" ${soft ? 'priority="1" solref="0.04 1" solimp="0.5 0.95 0.015"' : ""} type="capsule" fromto="0 0 0 0 0 -.26" size=".018"
          mass=".18" friction="0 0 0" condim="1"/></body>
      <body name="stop" mocap="true" pos="0 .4 -.18">
        <geom type="sphere" size=".035" friction="0 0 0" condim="1"/></body>
    </worldbody>
    <actuator><position joint="bend" kp="70" kv="2"/></actuator>
  </mujoco>`);
  const d = new mj.MjData(m), buf = new mj.DoubleBuffer(6);
  const skin = mj.mj_name2id(m, 5, 'skin');
  assert(skin >= 0);
  const section = makeCapsuleShear(m, skin), stats = {peak:0, volumeError:0};
  const trace = [];
  try {
    for (let t=0; t<80; t++) {
      const active = t>=16 && mode!=='push';
      const present = t>=16 && t<52 && mode!=='free';
      d.ctrl[0] = active ? side*.20 : 0;
      const offset = mode==='push' ? -.018 : .08*reach;
      d.mocap_pos.set([0, side*(present ? .053+offset : .4), -reach]);
      section.load.fill(0);
      let force=0, torque=0;
      for(let k=0;k<10;k++) {
        mj.mj_step(m,d);
        torque += d.actuator_force[0]/10;
        const contacts = d.ncon ? d.contact : null;
        for(let i=0;i<d.ncon;i++) {
          const c=contacts.get(i);
          if(c.efc_address>=0) {
            mj.mj_contactForce(m,d,i,buf);
            const f=buf.GetView()[0]/10;
            force+=f;
            readCapsuleLoad(section,d,m.geom_bodyid[skin],c.pos,c.frame,c.geom[0]===skin?-f:f);
          }
          c.delete?.();
        }
        contacts?.delete?.();
      }
      applyCapsuleShear(m,section,stats);
      trace.push({command:d.ctrl[0],angle:d.qpos[0],speed:d.qvel[0],torque,
                  shear:section.strain[1],force});
    }
    assert(stats.volumeError<1e-9);
    assert.equal(trace.some(x=>x.force>0),mode!=='free');
    return {mode,side,reach,trace};
  } finally { buf.delete(); d.delete(); m.delete(); }
}
const trials=[];
for(const mode of ['free','blocked','push']) for(const side of [-1,1])
  for(const reach of [.14,.18,.22]) trials.push(trial(mode,side,reach));
writeFileSync(new URL(soft ? '../../results/tentacle_self_sense_soft.json' : '../../results/tentacle_self_sense.json',import.meta.url),
              JSON.stringify({dt:.02,trials})+'\n');
for(const {mode,side,reach,trace} of trials) if(side===1)
  console.log(mode,reach,Object.values(trace[51]).map(v=>v.toFixed(4)));

