'use strict';

const { writeFileSync } = require('node:fs');
const { scenarios, angleParts, instruments, initialSeed } = require('./frozen-anticipation.cjs');

const SWITCH = 32;
const AMPLITUDE = 0.25;
const BOUNDARY = 0.10;
const arms = ['immediate', 'fixedTwo', 'paired', 'split', 'silent'];

function measure(inputs, angleName, adderSeed, inputLag) {
  const { angle, makeAdder, turn } = instruments(angleName, adderSeed);
  const plain = makeAdder();
  const phaseRails = { paired: [makeAdder(), makeAdder()], split: [makeAdder(), makeAdder()] };
  const acknowledged = { paired: false, split: false };
  const fresh = inputs[1];
  const target = fresh.p.map((p, i) => p + fresh.v[i] * fresh.horizon);
  const first = Object.fromEntries(arms.map(name => [name, null]));
  const trace = [];
  let previous = inputs[0];
  let previousTransportedPhase = -1;
  for (let tick = 0; tick < SWITCH + 24; tick++) {
    const transportedPhase = tick >= SWITCH + inputLag ? 1 : -1;
    const sample = inputs[Number(transportedPhase > 0)];
    const direction = angle.step(sample.horizon);
    const displacement = previous.v.map(v => turn([v, 0], direction)[0]);
    const raw = plain.step(previous.p, displacement);
    const values = {};
    for (const [mode, [upper, lower]] of Object.entries(phaseRails)) {
      // The paired rail has the same transport and splice as the payload.
      // The split control sends its marker straight to the same adder.
      const markerPhase = mode === 'paired' ? previousTransportedPhase : tick >= SWITCH ? 1 : -1;
      const mark = markerPhase * AMPLITUDE;
      const hi = upper.step([previous.p[0] + mark, previous.p[1]], displacement);
      const lo = lower.step([previous.p[0] - mark, previous.p[1]], displacement);
      const marker = (hi[0] - lo[0]) / 2;
      const projected = hi.map((value, i) => (value + lo[i]) / 2);
      if (tick >= SWITCH && marker > BOUNDARY) acknowledged[mode] = true;
      values[mode] = { marker, projected };
    }
    if (tick >= SWITCH) {
      const age = tick - SWITCH;
      const releases = { immediate: true, fixedTwo: age >= 2, ...acknowledged, silent: false };
      const byArm = {};
      for (const mode of arms) {
        const released = releases[mode];
        const out = released ? values[mode]?.projected ?? raw : fresh.p;
        const correction = out.map((value, i) => value - fresh.p[i]);
        const pointsBackward = released && correction[0] * fresh.v[0] + correction[1] * fresh.v[1] < 0;
        byArm[mode] = { released, pointsBackward, error: Math.hypot(out[0] - target[0], out[1] - target[1]) };
        if (released && first[mode] === null) first[mode] = { age, pointsBackward };
      }
      trace.push({ age, markers: { paired: values.paired.marker, split: values.split.marker }, byArm });
    }
    previousTransportedPhase = transportedPhase;
    previous = sample;
  }
  // The new inputs need the twist port and the subsequent adder write.
  return { first, firstFreshAge: inputLag + 2, trace };
}

function bench() {
  return scenarios().flatMap((inputs, caseIndex) => angleParts.flatMap(angle =>
    [1, 2, 3].flatMap(adder => [0, 2, 4].map(inputLag => ({
      caseIndex, inputs, angle, adder, inputLag, ...measure(inputs, angle, adder, inputLag),
    })))));
}

function summarize(rows) {
  return [0, 2, 4].flatMap(lag => arms.map(arm => {
    const trials = rows.filter(r => r.inputLag === lag);
    const released = trials.filter(r => r.first[arm]);
    const rmse = (from, to) => {
      const errors = trials.flatMap(r => r.trace.slice(from, to).map(t => t.byArm[arm].error));
      return Math.sqrt(errors.reduce((sum, error) => sum + error ** 2, 0) / errors.length);
    };
    return {
      lag, arm, n: trials.length, released: released.length,
      early: released.filter(r => r.first[arm].age < r.firstFreshAge).length,
      backward: released.filter(r => r.first[arm].pointsBackward).length,
      firstAge: released.length ? released.reduce((sum, r) => sum + r.first[arm].age, 0) / released.length : null,
      firstEightRmse: rmse(0, 8), settledRmse: rmse(16, 24),
    };
  }));
}

if (require.main === module) {
  const rows = bench();
  console.table(summarize(rows));
  if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify({ initialSeed, rows }) + '\n', { flag: 'wx' });
}

module.exports = { bench, summarize, initialSeed };
