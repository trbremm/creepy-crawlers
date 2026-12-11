/** Measure contact-gap and neighbour-handoff tradeoffs on physical fixtures. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import { makeSchooledReflex } from '../../../docs/memory/local-reflex.mjs';
import { jacobian } from '../../../docs/tentacle/spatial.mjs';
import { contactHandoff, makeContactIntegrator } from './contact_integration.mjs';

const assets = new URL('../../../docs/tentacle/', import.meta.url);
const part = JSON.parse(readFileSync(new URL('contact-reflex.json', assets), 'utf8')).part;
const mj = await loadMujoco();
const joints = [0, 1, 2];
const model = mj.MjModel.from_xml_string(`<mujoco>
  <option gravity="0 0 0" timestep=".002" integrator="implicitfast"/>
  <worldbody>
    ${joints.map(k => `<body pos="0 0 ${-0.12 * k}">
      <joint name="bend${k}" type="hinge" axis="1 0 0"/>
      <geom name="skin${k}" type="capsule" fromto="0 0 -.02 0 0 -.10" size=".018" mass=".08"
        friction="0 0 0" condim="1" contype="1" conaffinity="2"/>
    </body>`).join('')}
    <body mocap="true" pos="0 .1 -.06">
      <geom type="sphere" size=".035" friction="0 0 0" condim="1" contype="2" conaffinity="1"/>
    </body>
  </worldbody>
  <actuator>${joints.map(k => `<position joint="bend${k}" kp="14" kv=".35"/>`).join('')}</actuator>
</mujoco>`);
const skins = new Map(joints.map(k => [mj.mj_name2id(model, 5, `skin${k}`), k]));
const scenes = ['gap_release', 'slide', 'separated_taps', 'adjacent_taps', 'opposite_taps'];
const TICKS = 46;

function fixture(scene, tick, side, indentation) {
  const y = side * (0.053 - indentation);
  if (scene === 'gap_release' && tick >= 8 && tick < 22) return [0, y, -0.18];
  if (scene === 'slide' && tick >= 8 && tick < 26) return [0, y, -0.06 - 0.24 * (tick - 8) / 17];
  if (scene.endsWith('_taps')) {
    const second = scene === 'separated_taps' ? 13 : 10;
    if (tick >= 8 && tick < 10) return [0, y, -0.06];
    if (tick >= second && tick < second + 2) return [0, scene === 'opposite_taps' ? -y : y, -0.18];
  }
  return [0, 0.12, -0.18];
}

function record(scene, side, indentation) {
  const data = new mj.MjData(model);
  const buffer = new mj.DoubleBuffer(6);
  try {
    return Array.from({length: TICKS}, (_, tick) => {
      const sphere = fixture(scene, tick, side, indentation);
      data.mocap_pos.set(sphere);
      const touch = [0, 0, 0], effort = [0, 0, 0];
      for (let step = 0; step < 10; step++) {
        mj.mj_step(model, data);
        for (const k of joints) effort[k] += data.qfrc_constraint[k] / .06;
        const contacts = data.ncon ? data.contact : null;
        for (let i = 0; i < data.ncon; i++) {
          const contact = contacts.get(i);
          const first = skins.get(contact.geom[0]), second = skins.get(contact.geom[1]);
          const joint = first ?? second;
          if (contact.efc_address >= 0 && joint !== undefined) {
            mj.mj_contactForce(model, data, i, buffer);
            const tangent = jacobian(data, joint, Array.from(contact.pos));
            const normalProjection = tangent.reduce((sum, component, axis) =>
              sum + component * contact.frame[axis], 0) / Math.hypot(...tangent);
            touch[joint] += (first === undefined ? 1 : -1) * buffer.GetView()[0] * normalProjection;
          }
          contact.delete?.();
        }
        contacts?.delete?.();
      }
      return {sphere, touch: touch.map(f => f / 10), effort: effort.map(f => f / 10)};
    });
  } finally { buffer.delete(); data.delete(); }
}

function gapRelease(trace, side) {
  const gap = [13, 14];
  assert(gap.every(tick => Math.abs(trace[tick].touch[1]) >= 2), 'Dropout must mask genuine contact.');
  assert(Math.abs(trace[22].touch[1]) < 2, 'The fixture must release.');
  const modes = ['buffered', 'confirmed', 'release'];
  return modes.map(mode => {
    const sensor = makeContactIntegrator(mode);
    const reflex = makeSchooledReflex(part);
    const frames = trace.map(({touch, effort}, tick) => {
      const sample = sensor(gap.includes(tick) ? 0 : touch[1], effort[1], tick);
      const {action} = reflex(sample.signed / 4, 0, false);
      return {...sample, action};
    });
    const clear = frames.findIndex((sample, tick) => tick >= 22 && sample.signed === 0);
    return {mode, gapBridges: gap.filter(tick => frames[tick].bridged).length,
      clearTicks: clear - 22,
      firstAway: frames.findIndex(sample => sample.action === -side),
      latePulseTicks: frames.slice(22).filter(sample => sample.action !== 0).length,
      frames};
  });
}

function moving(trace, handoff) {
  let state = joints.map(() => ({touch: 0, charge: 0, lastTouch: -Infinity}));
  const reflexes = joints.map(() => makeSchooledReflex(part));
  const frames = trace.map(({touch}, tick) => {
    const carry = handoff === 'independent' ? [0, 0, 0] :
      contactHandoff(state, touch, tick, handoff === 'overlap');
    state = state.map((previous, k) => ({
      touch: touch[k],
      charge: Math.max(-32, Math.min(32, .75 * previous.charge +
        .25 * Math.max(-32, Math.min(32, touch[k])) + carry[k])),
      lastTouch: Math.abs(touch[k]) >= 2 ? tick : previous.lastTouch,
    }));
    return {carry, charge: state.map(sample => sample.charge),
      action: state.map(({charge}, k) => reflexes[k](Math.abs(charge) < 2 ? 0 : charge / 4, 0, false).action)};
  });
  return {
    handoff, transfers: frames.reduce((sum, frame) => sum + frame.carry.filter(Boolean).length, 0),
    contacts: joints.map(k => trace.findIndex(sample => Math.abs(sample.touch[k]) >= 2)),
    commands: joints.map(k => frames.findIndex(sample => sample.action[k] !== 0)),
    frames,
  };
}

const output = process.argv[2];
if (!output) throw new Error('Provide an output JSON path.');
const trials = [];
try {
  for (const scene of scenes) {
    for (const side of [-1, 1]) {
      for (const indentation of [0.007, 0.011, 0.015]) {
        const trace = record(scene, side, indentation);
        assert(trace.every(sample => [...sample.touch, ...sample.effort].every(Number.isFinite)));
        const reads = scene === 'gap_release' ? gapRelease(trace, side) :
          ['independent', 'recent', 'overlap'].map(mode => moving(trace, mode));
        trials.push({scene, side, indentation, trace, reads});
      }
    }
  }
  writeFileSync(output, JSON.stringify({tickSeconds:.02, trials}) + '\n', {flag:'wx'});
  console.log(`Recorded ${trials.length} matched contact fixtures`);
} finally { model.delete(); }
