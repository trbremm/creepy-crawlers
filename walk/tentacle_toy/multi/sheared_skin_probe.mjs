/** Test skin coordinates and neighbour rules on matched sheared-capsule contacts. */
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import {makeSchooledReflex} from '../../../docs/memory/local-reflex.mjs';
import {capsuleCollisionShape, shearPoint} from '../../../docs/tentacle/capsule-shear.mjs';

const assets = new URL('../../../docs/tentacle/', import.meta.url);
const part = JSON.parse(readFileSync(new URL('contact-reflex.json', assets), 'utf8')).part;
const mj = await loadMujoco();
const RADIUS = .018, LENGTH = .10, PITCH = .13, SPHERE = .035, FOLD = .044;
const PICKUP = .021, REACH = .048, TICKS = 46, STEPS = 10, DEAD = 2;
const joints = [0, 1, 2];
const modes = ['rigid', 'positions', 'material', 'spatial'];
const scenes = ['slide', 'adjacent_taps', 'opposite_taps', 'folded_taps'];
const strains = [[0, 0], [.12, .21], [-.08, -.28]];
const dot = (a, b) => a.reduce((sum, value, k) => sum + value * b[k], 0);
const unit = vector => {
  const magnitude = Math.hypot(...vector);
  return magnitude ? vector.map(value => value / magnitude) : vector;
};
const distance = (a, b) => Math.hypot(...a.map((value, k) => value - b[k]));
const clamp = (x, bound) => Math.max(-bound, Math.min(bound, x));

const profile = [
  [-RADIUS, 0, -1], [-RADIUS / Math.SQRT2, 1 / Math.SQRT2, -1 / Math.SQRT2],
  ...Array.from({length: 6}, (_, i) => [LENGTH * i / 5, 1, 0]),
  [LENGTH + RADIUS / Math.SQRT2, 1 / Math.SQRT2, 1 / Math.SQRT2],
  [LENGTH + RADIUS, 0, 1],
];
const patches = profile.flatMap(([z, radius, axis]) =>
  Array.from({length: radius ? 16 : 1}, (_, k) => {
    const angle = k * Math.PI / 8;
    const normal = [radius * Math.cos(angle), radius * Math.sin(angle), -axis];
    return { point: [RADIUS * normal[0], RADIUS * normal[1], -z], normal };
  }));
const tissue = joints.map(joint => patches.map(({point}) => [point[0], point[1], point[2] - PITCH * joint]));

function roots(scene, strain) {
  return joints.map(k => scene === 'folded_taps' && k === 2 ? [FOLD, 0, 0] :
    [-PITCH * k * strain[0], -PITCH * k * strain[1], -PITCH * k]);
}

function geometry(scene, strain) {
  const shape = capsuleCollisionShape({radius:RADIUS, length:LENGTH}, strain);
  const centers = roots(scene, strain);
  const model = mj.MjModel.from_xml_string(`<mujoco>
    <option gravity="0 0 0" timestep=".002" integrator="implicitfast"/>
    <worldbody>
      ${centers.map((center, k) => `<body pos="${center.join(' ')}">
        <joint name="bend${k}" type="hinge" axis="1 0 0"/>
        <geom name="skin${k}" type="capsule" mass=".08" size="${shape.radius} ${shape.length / 2}"
          quat="${shape.quat.join(' ')}" pos="${-LENGTH * strain[0] / 2} ${-LENGTH * strain[1] / 2} ${-LENGTH / 2}"
          friction="0 0 0" condim="1" contype="1" conaffinity="2"/>
      </body>`).join('')}
      ${[0, 1].map(k => `<body mocap="true" pos="${2 + k} .2 0">
        <geom name="sphere${k}" type="sphere" size="${SPHERE}" friction="0 0 0"
          condim="1" contype="2" conaffinity="1"/>
      </body>`).join('')}
    </worldbody>
    <actuator>${joints.map(k => `<position joint="bend${k}" kp="14" kv=".35"/>`).join('')}</actuator>
  </mujoco>`);
  const id = name => mj.mj_name2id(model, 5, name);
  return {model, centers, skins:new Map(joints.map(k => [id(`skin${k}`), k])),
    spheres:new Map([0, 1].map(k => [id(`sphere${k}`), k]))};
}

function obstacles(scene, tick, side, indentation, centers, strain) {
  const position = (joint, z, direction) => {
    const [x, y, rootZ] = centers[joint];
    const across = RADIUS + SPHERE - indentation;
    return [x - strain[0] * z, y - strain[1] * z + direction * across, rootZ - z];
  };
  const off = [[2, .2, 0], [3, .2, 0]];
  if (scene === 'slide' && tick >= 8 && tick < 30) {
    off[0] = position(0, .04 + .28 * (tick - 8) / 21, side);
  }
  if (scene.endsWith('_taps')) {
    if (tick >= 8 && tick < 12) off[0] = position(0, .05, side);
    const begin = scene === 'folded_taps' ? 11 : 12;
    if (tick >= begin && tick < begin + 4)
      off[1] = position(scene === 'folded_taps' ? 2 : 1, .05, scene === 'opposite_taps' ? -side : side);
  }
  return off;
}

function record(scene, side, indentation, strain) {
  const {model, centers, skins, spheres} = geometry(scene, strain);
  const data = new mj.MjData(model);
  const forceBuffer = new mj.DoubleBuffer(6);
  try {
    const trace = [];
    for (let tick = 0; tick < TICKS; tick++) {
      const sphere = obstacles(scene, tick, side, indentation, centers, strain);
      data.mocap_pos.set(sphere.flat());
      const contacts = [];
      for (let step = 0; step < STEPS; step++) {
        mj.mj_step(model, data);
        const active = data.ncon ? data.contact : null;
        for (let i = 0; i < data.ncon; i++) {
          const hit = active.get(i);
          const first = skins.get(hit.geom[0]), second = skins.get(hit.geom[1]);
          const joint = first ?? second;
          if (hit.efc_address >= 0 && joint !== undefined) {
            mj.mj_contactForce(model, data, i, forceBuffer);
            const force = forceBuffer.GetView()[0] / STEPS;
            if (force > 0) {
              const sign = first === undefined ? -1 : 1;
              const outward = [0, 1, 2].map(k => sign * hit.frame[k]);
              const origin = data.xpos.subarray(3 * (joint + 1), 3 * (joint + 2));
              const basis = data.xmat.subarray(9 * (joint + 1), 9 * (joint + 2));
              const axes = joints.map(k => [basis[k], basis[k + 3], basis[k + 6]]);
              const surface = outward.map((value, k) => hit.pos[k] - .5 * hit.dist * value - origin[k]);
              contacts.push({joint, source:spheres.get(hit.geom[first === undefined ? 0 : 1]),
                force, point:axes.map(axis => dot(surface, axis)), local:axes.map(axis => dot(outward, axis))});
            }
          }
          hit.delete?.();
        }
        active?.delete?.();
      }
      const positions = joints.map(k => Array.from(data.xpos.subarray(3 * (k + 1), 3 * (k + 2))));
      trace.push({sphere, contacts, positions, hinges:Array.from(data.qpos)});
    }
    return trace;
  } finally { forceBuffer.delete(); data.delete(); model.delete(); }
}

function sensors(strain, rotateNormals) {
  return patches.map(({point, normal:[x, y, z]}) => ({
    point: shearPoint(point, strain),
    normal: rotateNormals ? unit([x, y, z - strain[0] * x - strain[1] * y]) : [x, y, z],
  }));
}

function collect(contacts, points) {
  const force = [0, 0, 0], picked = [0, 0, 0], direction = [0, 0, 0];
  const angle = [0, 0, 0], strongest = [null, null, null], observed = [null, null, null];
  for (const {joint, source, force:load, point, local} of contacts) {
    force[joint] += load;
    if (!observed[joint] || observed[joint].load < load) observed[joint] = {source, local, load};
    let best = -1, reach = PICKUP;
    for (const [k, patch] of points.entries()) {
      const dist = distance(point, patch.point);
      if (dist >= reach) continue;
      reach = dist;
      best = k;
    }
    if (best < 0) continue;
    const gain = (1 - (reach / PICKUP) ** 2) ** 2;
    const value = load * gain;
    const normal = points[best].normal;
    picked[joint] += value;
    direction[joint] -= normal[1] * value;
    angle[joint] += value * Math.acos(clamp(dot(normal, local), 1)) * 180 / Math.PI;
    if (!strongest[joint] || strongest[joint].value < value) strongest[joint] = {patch:best, source, value};
  }
  return {force, picked, direction, angle, strongest, observed};
}

function distanceNow(frame, points, joint, patch) {
  const [x, y, z] = points[patch].point, q = frame.hinges[joint];
  const [a, b, c] = frame.positions[joint];
  return [a + x, b + Math.cos(q) * y - Math.sin(q) * z, c + Math.sin(q) * y + Math.cos(q) * z];
}

function replay(trace, mode, strain) {
  const points = sensors(mode === 'rigid' ? [0, 0] : strain, mode !== 'positions');
  const reflexes = joints.map(() => makeSchooledReflex(part));
  const firstContact = [-1, -1, -1], firstAction = [-1, -1, -1];
  let state = joints.map(() => ({direction:0, charge:0}));
  const totals = {force:0, picked:0, angularError:0, angleWeight:0, misses:0, contacts:0,
    wrongDirections:0, wrongCommands:0, transfers:0, falseTransfers:0};
  const frames = trace.map((frame, tick) => {
    const result = collect(frame.contacts, points);
    const next = joints.map(joint => {
      const {force, picked, angle, direction, strongest, observed} = result;
      const sensed = direction[joint], read = strongest[joint];
      let carry = 0, donor = null;
      if (Math.abs(sensed) >= DEAD && Math.abs(state[joint].direction) < DEAD && read) {
        for (const other of joints) {
          const help = strongest[other], old = state[other];
          if (other === joint || !help || old.patch === undefined ||
              Math.sign(sensed) * old.direction < DEAD || Math.sign(sensed) * direction[other] < DEAD) continue;
          const a = mode === 'spatial' ? distanceNow(frame, points, joint, read.patch) : tissue[joint][read.patch];
          const b = mode === 'spatial' ? distanceNow(frame, points, other, help.patch) : tissue[other][help.patch];
          if (distance(a, b) > REACH || Math.abs(carry) >= .5 * Math.abs(old.charge)) continue;
          carry = .5 * old.charge;
          donor = other;
        }
      }
      if (donor !== null) {
        totals.transfers++;
        if (read.source !== strongest[donor].source) totals.falseTransfers++;
      }
      const charge = clamp(.75 * state[joint].charge + .25 * clamp(sensed, 32) + carry, 32);
      const {action} = reflexes[joint](Math.abs(charge) < DEAD ? 0 : charge / 4, 0, false);
      totals.force += force[joint];
      totals.picked += picked[joint];
      totals.angularError += angle[joint];
      totals.angleWeight += picked[joint];
      if (force[joint] >= DEAD) {
        totals.contacts++;
        if (firstContact[joint] < 0) firstContact[joint] = tick;
        if (Math.abs(sensed) < DEAD) totals.misses++;
        else if (sensed * observed[joint].local[1] > 0) totals.wrongDirections++;
        if (action * observed[joint].local[1] > 0) totals.wrongCommands++;
      }
      if (action && firstAction[joint] < 0) firstAction[joint] = tick;
      return {direction:sensed, charge, action, patch:read?.patch, donor};
    });
    state = next;
    return next;
  });
  return {mode, ...totals, firstContact, firstAction, frames};
}

const [output, replayPath] = process.argv.slice(2);
if (!output) throw new Error('Provide an output JSON path.');
const trials = [];
for (const scene of scenes) {
  for (const strain of strains) {
    for (const side of [-1, 1]) {
      for (const indentation of [.007, .012]) {
        const trace = record(scene, side, indentation, strain);
        assert(trace.flatMap(row => row.contacts).every(hit => hit.source !== undefined && Number.isFinite(hit.force)));
        const reads = modes.map(mode => replay(trace, mode, strain));
        if (!strain.some(Boolean)) {
          assert.deepEqual(reads[0].frames, reads[1].frames);
          assert.deepEqual(reads[0].frames, reads[2].frames);
        }
        trials.push({scene, strain, side, indentation, trace, reads});
      }
    }
  }
}
writeFileSync(output, JSON.stringify({tickSeconds:.02, trials}) + '\n', {flag:'wx'});
if (replayPath) {
  const examples = trials.filter(row => row.side === 1 && row.indentation === .012);
  const compressed = examples.map(({scene, strain, trace, reads}) => ({
    scene, strain, trace:trace.map(({sphere, positions, hinges}) => ({sphere, positions, hinges})), reads,
  }));
  writeFileSync(replayPath, JSON.stringify({patches, length:LENGTH, examples:compressed}) + '\n', {flag:'wx'});
}
console.log(`Recorded ${trials.length} matched sheared-skin fixtures`);
