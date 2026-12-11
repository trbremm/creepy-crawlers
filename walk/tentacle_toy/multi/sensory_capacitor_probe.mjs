/** Compare touch and joint effort on matched physical contacts. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import { makeSchooledReflex } from '../../../docs/memory/local-reflex.mjs';
import { jacobian } from '../../../docs/tentacle/spatial.mjs';

const assets = new URL('../../../docs/tentacle/', import.meta.url);
const part = JSON.parse(readFileSync(new URL('contact-reflex.json', assets), 'utf8')).part;
const mj = await loadMujoco();
const model = mj.MjModel.from_xml_string(`<mujoco>
  <option gravity="0 0 0" timestep=".002" integrator="implicitfast"/>
  <worldbody>
    <body name="arm">
      <joint name="bend" type="hinge" axis="1 0 0"/>
      <geom name="skin" type="capsule" fromto="0 0 0 0 0 -.26" size=".018" mass=".18"
        friction="0 0 0" condim="1"/>
    </body>
    <body name="obstacle" mocap="true" pos="0 .1 -.18">
      <geom type="sphere" size=".035" friction="0 0 0" condim="1"/>
    </body>
  </worldbody>
  <actuator><position joint="bend" kp="70" kv="2"/></actuator>
</mujoco>`);
const skin = mj.mj_name2id(model, 5, 'skin');
assert(skin >= 0);
const WINDOWS = {
  quiet: [],
  glance: [[12, 13]],
  intermittent: [[12, 14], [16, 18], [20, 22], [24, 26]],
  sustained: [[12, 26]],
};
const DISTURBANCE_WINDOWS = [[12, 14], [16, 18], [20, 22], [24, 26]];
const TOUCH_DROPOUT = [[12, 14], [20, 22]];
const inWindows = (windows, tick) => windows.some(([from, to]) => tick >= from && tick < to);
const TICKS = 50;
const SUBSTEPS = 10;
const CAPACITORS = ['raw', 'capacitor', 'reset'];
const clamp = (x, bound) => Math.min(bound, Math.max(-bound, x));

function record(scene, side, reach, indentation) {
  const data = new mj.MjData(model);
  const buffer = new mj.DoubleBuffer(6);
  const trace = [];
  try {
    for (let tick = 0; tick < TICKS; tick++) {
      const offered = inWindows(WINDOWS[scene] ?? [], tick);
      const disturbed = scene === 'joint_disturbance' && inWindows(DISTURBANCE_WINDOWS, tick);
      data.mocap_pos.set([0, side * (0.053 + (offered ? -indentation : 0.025)), -reach]);
      data.qfrc_applied[0] = disturbed ? -side * indentation * 300 : 0;
      let touch = 0, effort = 0, touches = 0;
      for (let step = 0; step < SUBSTEPS; step++) {
        mj.mj_step(model, data);
        effort -= data.actuator_force[0] / reach;
        const contacts = data.ncon ? data.contact : null;
        for (let i = 0; i < data.ncon; i++) {
          const contact = contacts.get(i);
          if (contact.efc_address >= 0 && (contact.geom[0] === skin || contact.geom[1] === skin)) {
            mj.mj_contactForce(model, data, i, buffer);
            const force = buffer.GetView()[0];
            const tangent = jacobian(data, 0, Array.from(contact.pos));
            const facing = tangent.reduce((sum, v, k) => sum + v * contact.frame[k], 0);
            const normalSign = contact.geom[0] === skin ? -1 : 1;
            touch += normalSign * force * facing / Math.hypot(...tangent);
            if (force > 0) touches++;
          }
          contact.delete?.();
        }
        contacts?.delete?.();
      }
      trace.push({ touch: touch / SUBSTEPS, effort: effort / SUBSTEPS, contact: touches > 0 });
    }
    return trace;
  } finally {
    buffer.delete();
    data.delete();
  }
}

function replay(trace, source, filter, side, firstContact) {
  const reflex = makeSchooledReflex(part);
  let charge = 0, gap = 0, lastTouch = -Infinity, lastDirection = 0;
  const frames = trace.map(({touch, effort, touchMissing}, tick) => {
    let confirmed = touch;
    if (Math.abs(touch) >= 2) {
      lastTouch = tick;
      lastDirection = Math.sign(touch);
      if (Math.sign(effort) === lastDirection) confirmed = (touch + effort) / 2;
    } else if (touchMissing && tick - lastTouch <= 6 && Math.sign(effort) === lastDirection) {
      confirmed = effort;
    }
    const fused = touchMissing ? effort : (touch + effort) / 2;
    const sensed = { touch, effort, fused, confirmed }[source];
    const input = clamp(sensed / 4, 8);
    gap = Math.abs(input) < 0.5 ? gap + 1 : 0;
    charge = filter === 'raw' ? input : 0.75 * charge + 0.25 * input;
    if (filter === 'reset' && gap >= 2) charge = 0;
    const evidence = Math.abs(charge) < 0.5 ? 0 : charge;
    const {action} = reflex(evidence, 0, false);
    return { input, charge, action };
  });
  const wanted = frames.findIndex(step => step.action === -side);
  return {
    source, filter,
    fired: frames.some(step => step.action !== 0),
    wrong: frames.some(step => step.action === side),
    latency: wanted >= 0 && firstContact >= 0 ? wanted - firstContact : null,
    frames,
  };
}

function main() {
  const [output, replayPath] = process.argv.slice(2);
  if (!output) throw new Error('Provide an output JSON path.');
  const trials = [];
  for (const scene of [...Object.keys(WINDOWS), 'joint_disturbance', 'touch_dropout']) {
    for (const side of [-1, 1]) {
      for (const reach of [0.15, 0.18, 0.21]) {
        for (const indentation of [0.005, 0.009, 0.014]) {
          const trace = record(scene === 'touch_dropout' ? 'intermittent' : scene, side, reach, indentation);
          if (scene === 'touch_dropout') {
            for (const [tick, sample] of trace.entries()) {
              if (!inWindows(TOUCH_DROPOUT, tick)) continue;
              sample.touch = 0;
              sample.touchMissing = true;
            }
          }
          assert(trace.every(row => Number.isFinite(row.touch) && Number.isFinite(row.effort)));
          const firstContact = trace.findIndex(row => row.contact);
          const shouldContact = scene !== 'quiet' && scene !== 'joint_disturbance';
          assert.equal(firstContact, shouldContact ? 12 : -1, `Bad contact fixture for ${scene}`);
          const atContact = trace.filter(row => row.contact);
          const magnitude = key => Math.max(0, ...atContact.map(row => -side * row[key]));
          if (shouldContact) {
            assert(magnitude('touch') > 0, 'Touch and obstacle directions must align.');
            assert(magnitude('effort') > 0, 'Servo effort must resist the obstacle.');
          }
          const reads = ['touch', 'effort', 'fused', 'confirmed'].flatMap(source =>
            CAPACITORS.map(filter => replay(trace, source, filter, side, firstContact)));
          trials.push({ scene, side, reach, indentation, firstContact,
            contactTicks: atContact.length, touchPeak: magnitude('touch'), effortPeak: magnitude('effort'),
            trace, reads });
        }
      }
    }
  }
  writeFileSync(output, JSON.stringify({ tickSeconds: 0.02, windows: WINDOWS,
    disturbanceWindows: DISTURBANCE_WINDOWS, touchDropout: TOUCH_DROPOUT, trials }) + '\n', { flag: 'wx' });
  if (replayPath) {
    const scenes = Object.fromEntries([...new Set(trials.map(row => row.scene))].map(scene => {
      const group = trials.filter(row => row.scene === scene);
      const examples = group.filter(row => row.side === 1 && row.reach === 0.18);
      const scores = group.map(row => row.reads.map(({ source, filter, fired, wrong, latency }) =>
        ({ source, filter, fired, wrong, latency })));
      return [scene, { examples, scores }];
    }));
    writeFileSync(replayPath, JSON.stringify({ tickSeconds: 0.02, scenes }) + '\n', { flag: 'wx' });
  }
  console.log(`Recorded ${trials.length} physical fixtures in ${output}`);
}

try {
  main();
} finally {
  model.delete();
}
