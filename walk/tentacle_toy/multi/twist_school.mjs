/** Axial muscle school using the frozen fly shelf adder and a held-out MuJoCo bench. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import loadMujoco from '../../../docs/tentacle/mujoco.js';

const fly = new URL('../../../docs/fly/', import.meta.url);
const read = name => readFileSync(new URL(name, fly), 'utf8');
const parts = new Function('window', read('fly_parts.js') + '\nreturn window.FLY_PARTS;')({});
const page = read('index.html');
function extract(start, end) {
  const a = page.indexOf(start), b = page.indexOf(end, a);
  assert(a >= 0 && b > a, start);
  return page.slice(a, b);
}
const Adder = new Function('AL', extract('class Sparse', 'class Eye') +
  extract('class Adder', 'class NormEye') + 'return Adder;')(parts.consts.ALPHA);

const mj = await loadMujoco();
const model = mj.MjModel.from_xml_string(`<mujoco>
  <option gravity="0 0 0" timestep="0.002" integrator="implicitfast"/>
  <worldbody>
    <body name="carrier">
      <joint name="bend-x" axis="1 0 0" damping="0.2"/>
      <joint name="bend-y" axis="0 1 0" damping="0.2"/>
      <inertial pos="0 0 0" mass="0.3" diaginertia="0.004 0.004 0.004"/>
      <body name="twisting-section" pos="0 0 -0.1">
        <joint name="roll" axis="0 0 1" damping="0.025" armature="0.002"/>
        <inertial pos="0 0 -0.05" mass="0.15" diaginertia="0.002 0.002 0.001"/>
        <geom type="capsule" fromto="0 0 0 0 0 -0.1" size="0.03"/>
        <site name="grip-marker" pos="0.03 0 -0.05" size="0.004"/>
      </body>
    </body>
  </worldbody>
  <actuator>
    <position joint="bend-x" kp="20" kv="1"/>
    <position joint="bend-y" kp="20" kv="1"/>
    <general joint="roll" gear="1" gaintype="affine" gainprm="0.5 0 -0.025"
             biastype="none" ctrlrange="0 1" ctrllimited="true"/>
    <general joint="roll" gear="-1" gaintype="affine" gainprm="0.5 0 -0.025"
             biastype="none" ctrlrange="0 1" ctrllimited="true"/>
  </actuator>
</mujoco>`);
const data = new mj.MjData(model);
const clip = (x, bound) => Math.max(-bound, Math.min(bound, x));
const dot = (a, b) => a.reduce((total, x, k) => total + x * b[k], 0);
const column = (body, axis) => [0, 1, 2].map(k => data.xmat[9 * body + 3 * k + axis]);
const deg = 180 / Math.PI;
const commandTicks = 5;
const durationTicks = 200;

function rng(seed) {
  return () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return seed / 2 ** 32;
  };
}

function worlds(seed, count, held) {
  const draw = rng(seed);
  const symmetric = max => (2 * draw() - 1) * max;
  return Array.from({ length: count }, (_, k) => ({
    bend: [symmetric(held ? 1 : 0.6), symmetric(held ? 1 : 0.6)],
    roll: symmetric(Math.PI), target: symmetric(Math.PI),
    speed: symmetric(held ? 2 : 1), load: k % 3 === 0 ? 0 : symmetric(held ? 0.035 : 0.02),
  }));
}

function trial(world, part, gains, mode, trace = null) {
  mj.mj_resetData(model, data);
  data.qpos.set([...world.bend, world.roll]);
  data.qvel[2] = world.speed;
  data.ctrl.set([...world.bend, 0, 0]);
  mj.mj_forward(model, data);
  const x = column(1, 0), y = column(1, 1);
  const target = x.map((value, k) => value * Math.cos(world.target) + y[k] * Math.sin(world.target));
  const adder = (mode === 'shelf' || mode === 'unsigned') ? new Adder(part) : null;
  let errorArea = 0, tailMax = 0;
  for (let tick = 0; tick <= durationTicks; tick++) {
    const forward = dot(target, column(2, 0)), side = dot(target, column(2, 1));
    const error = Math.atan2(side, forward);
    const degrees = Math.abs(error) * deg;
    assert(Number.isFinite(degrees) && Number.isFinite(data.qvel[2]));
    if (tick >= durationTicks - 30) tailMax = Math.max(tailMax, degrees);
    errorArea += degrees;
    if (trace && tick % 5 === 0) trace.push({ t: tick * 0.01, errorDegrees: error * deg, roll: data.qpos[2] });
    if (tick === durationTicks) break;
    const direction = mode === 'unsigned' ? Math.acos(clip(forward / Math.hypot(forward, side), 1)) : error;
    const p = gains[0] * direction / Math.PI;
    const derivative = -gains[1] * clip(data.qvel[2] / 8, 1);
    const signal = adder ? adder.step([p, 0], [derivative, 0])[0] : p + derivative;
    const differential = mode === 'zero' ? 0 : clip(signal, 1);
    const tension = Math.max(0.25, Math.abs(differential));
    data.ctrl[2] = (tension + differential) / 2;
    data.ctrl[3] = (tension - differential) / 2;
    data.qfrc_applied[2] = tick >= 50 ? world.load : 0;
    for (let sub = 0; sub < commandTicks; sub++) mj.mj_step(model, data);
    // Refresh body frames at the integrated pose before the next sensor sample.
    mj.mj_forward(model, data);
  }
  return { pass: tailMax <= 15, tailMax, meanError: errorArea / (durationTicks + 1) };
}

function school(seed, part) {
  const draw = rng(100 + seed);
  const training = worlds(200 + seed, 12, false);
  let best = { loss: Infinity };
  for (let k = 0; k < 18; k++) {
    const gains = [0.35 + 0.9 * draw(), 0.02 + 0.44 * draw()];
    const scores = training.map(world => trial(world, part, gains, 'shelf'));
    const loss = scores.reduce((sum, row) => sum + row.meanError + 2 * row.tailMax, 0) / scores.length;
    if (loss < best.loss) best = { gains, loss };
  }
  return best;
}

try {
  assert.equal(model.nq, 3);
  assert.equal(model.nu, 4);
  const held = worlds(7319, 48, true);
  const results = [1, 2, 3].map(seed => {
    const part = parts.seeds[seed].adder['1'];
    const fitted = school(seed, part);
    const modes = ['shelf', 'exact', 'unsigned', 'zero'].map(mode => {
      const trace = [];
      const rows = held.map((world, k) => trial(world, part, fitted.gains, mode, k === 0 ? trace : null));
      const passing = rows.filter(row => row.pass).length;
      const medianTailMax = (rows.map(row => row.tailMax).sort((a, b) => a - b).slice(23, 25).reduce((a, b) => a + b)) / 2;
      return { mode, passing, total: held.length, medianTailMax, rows, trace };
    });
    console.table(modes.map(({ mode, passing, total, medianTailMax }) => ({ seed, mode, passing, total, medianTailMax })));
    return { seed, fitted, modes };
  });
  const stamp = new Date().toISOString().replace(/[-:.]/g, '');
  const output = new URL('../../../walk/results/tentacle_twist_' + stamp + '.json', import.meta.url);
  writeFileSync(output, JSON.stringify({ held, results }) + '\n', { flag: 'wx' });
  console.log(output.pathname);
} finally {
  data.delete();
  model.delete();
}
