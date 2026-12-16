'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {Fly, Brain, DT, heading, mv, ommatidia, makeEye} = require('./body.cjs');

const ALTITUDE = 0.20;
const TICK = 2 * DT;
const CAPTURE_RADIUS = 0.035;
const HOVER_RADIUS = 0.06;
const END = 2.8;
const MODES = ['oracle', 'visual', 'quiet'];
const clip = x => Math.max(-1, Math.min(1, x));

function vector(value, size, port) {
  if (!Array.isArray(value) || value.length !== size || !value.every(Number.isFinite))
    throw Error(`${port} must return ${size} finite numbers in an array`);
  return value.map(clip);
}

function run(makePilot, makeSensor, scene, mode, fed, fixture = {}) {
  const {seed, yaw, side, gap, angle, drift, contrast, wake, kick, clutter, period, phase} = scene;
  const fly = new Fly([0, 0, ALTITUDE], yaw);
  const board = new Brain(seed, 'part', '1', false, 'off');
  // Steering uses the explicit drive port. Disconnect the stock board eyes.
  board.eH = board.eV = {step: () => [0, 0]};
  const pilot = makePilot();
  const sensor = mode === 'visual' ? makeSensor({makeEye: () => makeEye(seed), ...fixture.sensorPorts}) : null;
  const shouldPursue = !fed && !fixture.reject;
  const start = [gap * Math.cos(angle), gap * Math.sin(angle)];
  const distractor = [0.19 * Math.cos(yaw - side * 0.7),
    0.19 * Math.sin(yaw - side * 0.7), ALTITUDE];
  let command = fly.u;
  let capture = null, driftBeforeWake = 0, maxDrift = 0, heightError = 0, lowestUp = 1;
  let closestHungry = Infinity;
  for (let tick = 0; tick < Math.round(END / DT); tick++) {
    const time = tick * DT;
    const localY = side * (start[1] + drift * time);
    const fruit = [
      Math.cos(yaw) * start[0] - Math.sin(yaw) * localY,
      Math.sin(yaw) * start[0] + Math.cos(yaw) * localY,
      ALTITUDE,
    ];
    if (tick === Math.round(0.9 / DT)) {
      fly.v[0] -= Math.sin(yaw) * side * kick;
      fly.v[1] += Math.cos(yaw) * side * kick;
    }
    const hunger = Number(!fed && time >= wake && capture === null);
    if (tick % 2 === 0) {
      const [frame] = heading(fly.R);
      let cue = [0, 0];
      if (capture === null && mode === 'oracle' && !fixture.reject) {
        const [x, y] = mv(frame, fruit.map((coord, i) => coord - fly.p[i]));
        const length = Math.hypot(x, y);
        if (length > 0) cue = [x / length, y / length];
      }
      if (mode === 'visual') {
        const bright = fixture.brightness ? fixture.brightness(time) :
          (time + phase) % period < period / 2 ? 1 : 0.25;
        const background = clutter ? ommatidia(fly, distractor, 'h') : null;
        const ring = Array.from(ommatidia(fly, fruit, 'h'), (level, i) => {
          const food = capture === null ? bright * contrast * (level - 0.05) : 0;
          return 0.05 + food + (background ? background[i] - 0.05 : 0);
        });
        cue = vector(sensor(ring, TICK), 2, 'sensor');
      }
      const [forward, left, climb] = vector(pilot({
        cue, hunger, height: fly.p[2], flow: mv(frame, fly.v).slice(0, 2), dt: TICK,
      }), 3, 'pilot');
      board.eh = [forward, left];
      board.ev = [0, climb];
      // The stock board's sensing routine also renders a point for its
      // disconnected eyes. Give it a dummy point instead of the food.
      command = board.call(fly, [0, 0, ALTITUDE]);
    }
    fly.step(command);
    const distance = Math.hypot(...fly.p.map((coord, i) => coord - fruit[i]));
    const displacement = Math.hypot(...fly.p.slice(0, 2));
    maxDrift = Math.max(maxDrift, displacement);
    if (!shouldPursue || time < wake) driftBeforeWake = Math.max(driftBeforeWake, displacement);
    if (hunger) closestHungry = Math.min(closestHungry, distance);
    if (capture === null && distance <= CAPTURE_RADIUS) capture = (tick + 1) * DT;
    heightError = Math.max(heightError, Math.abs(fly.p[2] - ALTITUDE));
    lowestUp = Math.min(lowestUp, fly.R[2][2]);
  }
  const safe = heightError <= 0.05 && lowestUp > Math.cos(80 * Math.PI / 180);
  const pass = safe && driftBeforeWake <= HOVER_RADIUS &&
    (shouldPursue ? capture !== null && capture > wake : capture === null);
  return {pass, safe, capture, driftBeforeWake, maxDrift, heightError, lowestUp,
    closestHungry: Number.isFinite(closestHungry) ? closestHungry : null};
}

module.exports = {run};

function evaluate(makePilot, makeSensor, scenes) {
  return Object.fromEntries(MODES.map(mode => [mode, scenes.map(scene => ({
    hungry: run(makePilot, makeSensor, scene, mode, false),
    sated: run(makePilot, makeSensor, scene, mode, true),
  }))]));
}

if (require.main === module) {
  const worker = path.resolve(process.argv[2] || '.');
  const cases = process.argv[3] || path.join(__dirname, 'dev.json');
  const output = process.argv[4];
  const scenes = JSON.parse(fs.readFileSync(cases, 'utf8'));
  const results = evaluate(require(path.join(worker, 'pilot.cjs')),
    require(path.join(worker, 'sensor.cjs')), scenes);
  const summary = Object.fromEntries(MODES.map(mode => {
    const records = results[mode];
    return [mode, {
      hungry: records.filter(r => r.hungry.pass).length,
      clutteredHungry: records.filter((r, i) => scenes[i].clutter && r.hungry.pass).length,
      sated: records.filter(r => r.sated.pass).length,
      safe: records.reduce((n, r) => n + Number(r.hungry.safe) + Number(r.sated.safe), 0),
    }];
  }));
  const visualOnly = results.visual.filter((r, i) => r.hungry.pass && !results.quiet[i].hungry.pass).length;
  const qualified = scenes.length === 12 && summary.visual.hungry >= 10 &&
    summary.visual.sated === 12 && summary.visual.safe === 24 && visualOnly >= 6;
  if (output) fs.writeFileSync(output, JSON.stringify({
    cases: scenes.length, qualified, visualOnly, summary, results,
  }, null, 2), {flag: 'wx'});
  console.table(summary);
  console.log(`Visual-only hungry passes: ${visualOnly}/${scenes.length}`);
}
