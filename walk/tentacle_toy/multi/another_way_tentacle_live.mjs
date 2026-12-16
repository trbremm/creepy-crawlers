/** Matched single-contact trials using the live spatial feeding world. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';
import * as Spatial from '../../../docs/tentacle/spatial.mjs';
import {makeReaction} from './another_way_live.mjs';

const assets = new URL('../../../docs/tentacle/', import.meta.url);
const read = name => readFileSync(new URL(name, assets), 'utf8');
const page = read('index.html');
function extract(start, end) {
  const a = page.indexOf(start), b = page.indexOf(end, a);
  assert(a >= 0 && b > a, start);
  return page.slice(a, b);
}
const controllerSource = extract('var CELL_NIN', '\nconst $ = id =>')
  .replace(/(spatial\.driveDepth[\s\S]+?)(      A\.act =)/,
    '$1      opts.probeGrip?.(S, A, segBall[A.i]);\n$2');
const { makeHoles, makeFeel, CELL_STRETCH } = new Function(
  `${controllerSource}
  ${extract('const SQUISH_ATTR =', ';')};

  function squishXml(xml) {
    return xml.replace(/<geom name="([A-H]?g\\d+)"/g, '<geom name="$1" ' + SQUISH_ATTR);
  }
  return { makeHoles, makeFeel, CELL_STRETCH };`,
)();
const mj = await loadMujoco();
const body = JSON.parse(read('tent.json'));
const feel = makeFeel(mj, JSON.parse(read('feel.json')));
const N = 16;
const carryOnly = true;
const parts = JSON.parse(readFileSync(new URL('../../../decide/results/another_way_live_parts_20261211.json', import.meta.url)));
const scale = (vector, factor) => vector.map(value => value * factor);
const dot = (a, b) => a.reduce((sum, value, k) => sum + value * b[k], 0);
const column = (data, id, axis) => [0, 1, 2].map(k => data.xmat[9 * id + 3 * k + axis]);

function grip(world, arm, segment, direction) {
  const { d } = world;
  // The initial contact bearing stays attached to the contacted segment's frame.
  const across = column(d, arm.bid[segment], 0);
  const depth = column(d, arm.bid[segment], 1);
  const normal = across.map((value, k) => value * direction[0] + depth[k] * direction[1]);
  for (let k = segment + 1; k < N; k++) {
    // Replace both distal hinge commands with the same curl law in both hand-hook arms.
    const tip = arm.P3[k + 1];
    const drive = (joint, address, dof, positive, negative) => {
      const turn = dot(Spatial.jacobian(d, joint, tip), normal) / 0.1;
      const error = 0.6 * turn - d.qpos[address];
      const difference = Math.max(-1, Math.min(1, 2 * error - 0.2 * d.qvel[dof]));
      const common = Math.max(0.28, Math.abs(difference));
      d.ctrl[positive] = (common + difference) / 2;
      d.ctrl[negative] = (common - difference) / 2;
    };
    drive(arm.jid[k], arm.qa[k], arm.dof[k], arm.R[k], arm.Lm[k]);
    drive(arm.depth.joints[k], arm.depth.qa[k], arm.depth.dof[k], arm.depth.pos[k], arm.depth.neg[k]);
  }
}

function driveCarry(world, arm, point, mouth) {
  const { m, d } = world;
  const hinges = [];
  for (let k = 0; k < Math.min(arm.kc, arm.G.seg); k++) {
    hinges.push([arm.jid[k], arm.qa[k], arm.dof[k], arm.R[k], arm.Lm[k]],
      [arm.depth.joints[k], arm.depth.qa[k], arm.depth.dof[k], arm.depth.pos[k], arm.depth.neg[k]]);
  }
  const columns = hinges.map(([joint]) => Spatial.jacobian(d, joint, point));
  const velocity = point.map((_, axis) => hinges.reduce((sum, hinge, k) =>
    sum + columns[k][axis] * d.qvel[hinge[2]], 0));
  const correction = mouth.map((value, k) => 12 * (value - point[k]) - 3 * velocity[k]);
  for (const [k, [joint, address, dof, positive, negative]] of hinges.entries()) {
    const q = d.qpos[address], v = d.qvel[dof];
    const gain = m.actuator_gainprm[10 * positive];
    const torque = d.qfrc_bias[dof] - d.qfrc_gravcomp[dof] + m.jnt_stiffness[joint] * q +
      gain * (dot(columns[k], correction) - 0.15 * q - 0.15 * v);
    let common = 0.28, difference = 0;
    for (let pass = 0; pass < 2; pass++) {
      const passive = common * (m.actuator_gainprm[10 * positive + 1] * q +
        m.actuator_gainprm[10 * positive + 2] * v);
      difference = Math.max(-1, Math.min(1, (torque - passive) / gain));
      common = Math.max(common, Math.abs(difference));
    }
    d.ctrl[positive] = (common + difference) / 2;
    d.ctrl[negative] = (common - difference) / 2;
  }
}

function trial(segment, degrees, mode, farther, partSeed, active) {
  const angle = degrees * Math.PI / 180;
  const direction = [Math.cos(angle), Math.sin(angle)];
  let first = -1, last = -1, contactTicks = 0, current = 0, longest = 0;
  let firstSegment = -1, firstCatchSegment = -1;
  let tick = 0, prey = -1;
  const mouth = farther ? [0.35, Spatial.MOUTH_DEPTH, 0.924] : [0, Spatial.MOUTH_DEPTH, 1.33];
  const trace = [];
  let minimumMouthDistance = Infinity;
  const reaction = makeReaction(parts[partSeed]);
  let trigger = null, peak = -2;
  const world = makeHoles(mj, body, N, {
    armSpec: [{ x: -0.75, z: 2.2, brain: 'cell' }],
    mouth: [mouth[0], mouth[2]],
    spatial: Spatial, water: true, selfSolid: true, shapes: true,
    cell: { p: Float64Array.from(CELL_STRETCH.p), v: CELL_STRETCH.v },
    feel, touch: 'wrap', skin: 0.025, tipGrip: 40,
    probeGrip(world, arm, contacts) {
      if (prey < 0) return;
      if (carryOnly) {
        const { x, y, z } = world.ball[prey];
        const point = [x, y, z];
        const distance = Math.hypot(...point.map((value, k) => value - mouth[k]));
        assert(Number.isFinite(distance));
        minimumMouthDistance = Math.min(minimumMouthDistance, distance);
        if (tick % 10 === 0) {
          const sample = reaction.step(distance, .01, 1);
          peak = Math.max(peak, sample.urge);
          trace.push({ tick, distance, contact: contacts.includes(prey), ...sample });
          if (active && trigger === null && arm.held === prey && sample.urge >= .5) trigger = tick;
        }
        if (mode === 'coupled' && arm.held === prey && arm.G) driveCarry(world, arm, point, mouth);
        if (active && trigger !== null && arm.held === prey) grip(world, arm, segment, [direction[0], 0]);
      }
      const hit = contacts.lastIndexOf(prey);
      if (hit >= 0) {
        if (first < 0) { first = tick; firstSegment = hit; firstCatchSegment = arm.kc; }
        last = tick;
        contactTicks++;
        longest = Math.max(longest, ++current);
      } else current = 0;
      if (arm.held === prey && (mode === 'full' || mode === 'projected')) {
        grip(world, arm, segment, mode === 'full' ? direction : [direction[0], 0]);
      }
    },
  });
  try {
    const { d } = world;
    const arm = world.arms[0];
    const [start, end] = arm.P3.slice(segment, segment + 2);
    const across = column(d, arm.bid[segment], 0);
    const depth = column(d, arm.bid[segment], 1);
    const geom = body.xml.musc24_16.match(new RegExp('<geom name="g' + segment + '"[^>]* size="([^"]+)"'));
    assert(geom);
    const bearing = across.map((value, k) => value * direction[0] + depth[k] * direction[1]);
    const offset = scale(bearing, Number(geom[1]) + 0.05 - 0.003);
    const [x, y, z] = start.map((value, k) => (value + end[k]) / 2 + offset[k]);
    prey = world.dropBall(x, z, 0, 'ball', 0, y);
    assert(prey >= 0);
    for (; tick < 325; tick++) {
      world.step();
      if (world.eaten || world.slipped || world.dropped || !world.ball[prey].on) break;
    }
    assert.equal(first, 0, 'The fixture must give immediate contact');
    assert.equal(firstSegment, segment, 'The fixture must touch the designated segment');
    assert.equal(firstCatchSegment, segment, 'The controller must acquire the designated contact');
    const measurements = carryOnly ? { minimumMouthDistance, trace } : {};
    return { segment, degrees, mode, farther, partSeed, active, trigger, peak, contactTicks, longest, last, tick, ...measurements,
      delivered: world.eaten, slipped: world.slipped ?? 0, timedOut: world.dropped };
  } finally { world.free(); }
}

const cases = [];
const distances = [true];
const modes = ['learned'];
for (const farther of distances) {
  for (const segment of [8, 9, 10]) {
    for (const degrees of [22.5, 112.5, 202.5, 292.5]) {
      for (const mode of modes) for (const seed of [1, 2]) for (const active of [false, true]) cases.push(trial(segment, degrees, mode, farther, seed, active));
    }
  }
}
const stamp = new Date().toISOString().replace(/[-:.]/g, '');
const prefix = 'tentacle_another_way_live_';
const output = new URL('../../../walk/results/' + prefix + stamp + '.json', import.meta.url);
writeFileSync(output, JSON.stringify(cases, null, 2) + '\n', { flag: 'wx' });
console.table(distances.flatMap(farther => modes.map(mode => {
  const rows = cases.filter(row => row.mode === mode && row.farther === farther);
  return { farther, mode, trials: rows.length, deliveries: rows.reduce((sum, row) => sum + row.delivered, 0),
    contactHalfSecond: rows.filter(row => row.longest >= 25).length,
    contactTicks: rows.reduce((sum, row) => sum + row.contactTicks, 0) };
})));
console.table([false, true].map(active => {
  const rows = cases.filter(row => row.active === active);
  return {active, trials:rows.length, triggered:rows.filter(row => row.trigger !== null).length,
    deliveries:rows.reduce((sum, row) => sum + row.delivered, 0), slips:rows.reduce((sum, row) => sum + row.slipped, 0)};
}));
console.log(output.pathname);

