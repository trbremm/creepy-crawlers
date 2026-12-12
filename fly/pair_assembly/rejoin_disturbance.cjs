const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const makeShelf = require('./rejoin.cjs');
const {angleBetween, makeBearingLead} = require('./rejoin_bearing.cjs');

const [runtime, fixture, output, phase] = process.argv.slice(2);
assert.ok(['development', 'held-out'].includes(phase));
const {run, DT} = require(path.join(runtime, 'arena.cjs'));
const worlds = JSON.parse(fs.readFileSync(fixture, 'utf8'));
const steps = seconds => Math.round(seconds / DT);
const impulse = steps(1);
const hold = steps(0.10);
const start = tick => (tick + 1) * DT;
const classify = gap => gap < 0.065 ? 'inward' : gap > 0.13 ? 'outward' : 'band';

function measure(samples) {
  assert.equal(samples.length, steps(2.5));
  const primed = samples.slice(impulse - hold, impulse).every(([gap]) => classify(gap) === 'band');
  const before = samples[impulse - 1][1];
  let bearingChange = 0;
  let previous = classify(samples[impulse - 1][0]);
  let firstExit = null, recoveredAt = null, streak = 0, inBand = 0, overshoot = 0;
  const excursions = {inward: 0, outward: 0};
  for (let tick = impulse; tick < samples.length; tick++) {
    const [gap, bearing] = samples[tick];
    const state = classify(gap);
    overshoot = Math.max(overshoot, 0.065 - gap);
    if (tick < impulse + hold) bearingChange = Math.max(bearingChange, Math.abs(angleBetween(before, bearing)));
    if (state !== 'band' && state !== previous) {
      excursions[state]++;
      firstExit ??= {direction: state, tick, time: start(tick)};
    }
    previous = state;
    if (state === 'band') {
      inBand++;
      if (firstExit && ++streak === hold) recoveredAt ??= tick - hold + 1;
    } else {
      streak = 0;
    }
  }
  const recovered = recoveredAt !== null;
  const timeout = firstExit !== null && !recovered;
  const rejoinTime = firstExit ? (recovered ? recoveredAt - firstExit.tick : samples.length - 1 - firstExit.tick) * DT : null;
  return {primed, excursions, firstExit, recovered, recoveryStart: recovered ? start(recoveredAt) : null,
    rejoinTime, timeout, timeInBand: inBand * DT, overshoot, bearingChange: bearingChange * 180 / Math.PI};
}

function fly(scene, makePilot) {
  process.env.FLY_REJOIN_ARM = String(scene.seed);
  const samples = [];
  const row = run(makePilot, scene, (gap, bearing) => samples.push([gap, bearing]));
  assert.equal(Math.min(...samples.map(([gap]) => gap)), row.metrics.minimum);
  Object.assign(row.metrics, measure(samples));
  return row;
}

const result = {method: worlds.map(scene => fly(scene, makeShelf))};
if (phase === 'held-out') {
  result.anticipated = worlds.map(scene => fly(scene, () => makeShelf(makeBearingLead(2 * DT))));
}
fs.writeFileSync(output, JSON.stringify(result), {flag: 'wx'});
