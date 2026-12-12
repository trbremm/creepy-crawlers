const assert = require('node:assert/strict');
const { writeFileSync } = require('node:fs');
const { SensorRig, dt } = require('../docs/bolt/sensors.js');
const { measureArrows, measureSymbols } = require('../energy/probe.js');
const { MotionFieldInput } = require('./school-motion-data.cjs');

const seeds = [11, 23, 47];
const widths = [0.025, 0.05];
const zero = [0, 0];
const probeTicks = [34, 52];
const verror = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

function measure(rows, port) {
  const outputs = rows.map(row => row.ports[port]);
  const maxError = Math.max(...rows.map((row, i) => verror(row.target, outputs[i])));
  return {
    maxError,
    information: widths.map(width => ({ width, ...measureArrows(rows, outputs, width) })),
  };
}

function timing(seed) {
  const pending = new Map();
  const cases = [
    { tick: 14, value: 0, delays: [2, 6] },
    { tick: 16, value: 0, delays: [] },
    { tick: 18, value: 90, delays: [7] },
    { tick: 20, value: 13, delays: [seed % 3 + 2, 8] },
    { tick: 22, value: -17, delays: [6] },
  ];
  for (const { tick, value, delays } of cases) {
    for (const delay of delays) {
      const event = pending.get(tick + delay) ?? [];
      event.unshift({ sensor: 'encoder', tick, values: { x: 0, y: value } });
      pending.set(tick + delay, event);
    }
  }
  const frontEnd = new MotionFieldInput();
  const records = [];
  for (let arrival = 0; arrival <= 32; arrival++) {
    const row = frontEnd.accept(arrival, pending.get(arrival) ?? []);
    if (row && cases.some(item => item.tick === row.tick)) records.push({ arrival, ...row });
  }
  assert.deepEqual(records.map(r => [r.tick, r.arrival, r.values[0], r.values[4]]), [
    [14, 20, 0, 1], [16, 22, 0, 0], [18, 24, 0, 0], [20, 26, 0.13, 1], [22, 28, -0.17, 1],
  ]);
  return { seed, cases, records };
}

function inertialTrial({ seed, mode, target, amplitude, nuisance }) {
  const outputs = {
    calibrated: new MotionFieldInput(),
    noCalibration: new MotionFieldInput({ stationaryCalibration: false }),
    noLeveling: new MotionFieldInput({ gyroLeveling: false }),
  };
  const rig = new SensorRig({ seed, noisy: false });
  const body = { th: 0, yawRate: 0, velocity: zero, rim: zero, pos: [1, 0.6] };
  const rows = new Map(probeTicks.map(tick => [tick, { tick, seed, mode, target, nuisance, ports: {} }]));
  for (let arrival = 0; arrival <= probeTicks.at(-1) + 6; arrival++) {
    const active = Math.max(0, arrival - 12);
    if (active) body.velocity = body.velocity.map((value, i) => value + dt * target[i]);
    const attitude = mode === 'tilt'
      ? { pitch: amplitude * Math.sin(active * 0.075), roll: 0.8 * amplitude * Math.sin(active * 0.06) }
      : { pitch: 0, roll: 0 };
    const packets = rig.capture(body, attitude).map(packet => {
      const inject = mode === 'fixedBias' || (mode === 'lateBias' && packet.tick >= 24);
      if (!inject || packet.sensor !== 'accelerometer') return packet;
      const { x, y, z } = packet.values;
      return { ...packet, values: { x: x + amplitude, y: y - 0.7 * amplitude, z } };
    });
    for (const [name, observer] of Object.entries(outputs)) {
      const result = observer.accept(arrival, packets);
      if (result && rows.has(result.tick)) {
        assert.equal(result.values[5], 1);
        rows.get(result.tick).ports[name] = result.values.slice(2, 4);
      }
    }
  }
  return [...rows.values()];
}

function inertial(seed, fold) {
  const heldOut = fold === 'validation';
  const targets = (heldOut ? [-0.92, -0.46, 0, 0.46, 0.92] : [-0.8, -0.4, 0, 0.4, 0.8])
    .map(x => [x, -0.5 * x]);
  const targetPorts = {
    fixedBias: ['calibrated', 'noCalibration'],
    lateBias: ['calibrated', 'noCalibration'],
    tilt: ['calibrated', 'noLeveling'],
  };
  return Object.entries(targetPorts).map(([mode, ports]) => {
    const spread = mode === 'tilt' ? 0.32 : 0.024;
    const offset = (seed % 7 - 3) * spread * 0.045;
    const amplitudes = [-2, -1, 0, 1, 2].map(n => n * spread * (heldOut ? 1.25 : 1) + offset);
    const rows = targets.flatMap(target => amplitudes.flatMap((amplitude, nuisance) =>
      inertialTrial({ seed, mode, target, amplitude, nuisance })));
    const results = probeTicks.map(tick => {
      const timed = rows.filter(row => row.tick === tick);
      targets.forEach((target, i) => timed.slice(i * 5, (i + 1) * 5)
        .forEach(row => assert.deepEqual(row.target, target)));
      return { tick, ...Object.fromEntries(ports.map(port => [port, measure(timed, port)])) };
    });
    return { seed, fold, mode, amplitudes, rows, results };
  });
}

function shell(seed, fold) {
  const spread = (fold === 'validation' ? 0.145 : 0.12) * (1 + (seed % 7 - 3) * 0.02);
  const ground = [-2, -1, 0, 1, 2].map(n => [n * spread, 0]);
  const shellSpeeds = [-0.48, -0.24, 0, 0.24, 0.48];
  const rows = ground.flatMap(target => shellSpeeds.map(shellSpeed => {
    const suffix = Array.from({ length: 8 }, () => ({ shell: [shellSpeed, 0], accel: zero }));
    // The local port is supplied with an independently validated initial velocity.
    // Its only state is a bounded anchor, age, and accumulated inertial change.
    const validThrough = 6;
    let velocity = target.slice();
    const trace = suffix.map(({ shell, accel }, age) => {
      velocity = velocity.map((value, i) => value + 2 * dt * accel[i]);
      return { age, encoderOnly: shell, anchor: age <= validThrough ? velocity : null };
    });
    assert.deepEqual(trace[6].anchor, target);
    assert.equal(trace[7].anchor, null);
    return { target, shellSpeed, suffix, trace, ports: {
      anchor: trace[6].anchor, currentOnly: trace[6].encoderOnly,
    } };
  }));
  for (let nuisance = 0; nuisance < shellSpeeds.length; nuisance++) {
    const group = rows.filter(row => row.shellSpeed === shellSpeeds[nuisance]);
    assert.equal(new Set(group.map(row => JSON.stringify(row.suffix))).size, 1);
  }
  return { seed, fold, rows, results: {
    anchor: measure(rows, 'anchor'), currentOnly: measure(rows, 'currentOnly'),
    afterExpiry: measureSymbols(rows, rows.map(row => row.trace[7].anchor ?? 'unknown')),
    expired: rows.filter(row => row.trace[7].anchor === null).length,
  } };
}

function run() {
  const timingTrials = seeds.map(timing);
  const timingRows = timingTrials.flatMap(({ records }) => records.slice(0, 2).map(row => ({
    target: [row.values[4]], value: row.values[0],
  })));
  const folds = seeds.flatMap(seed => ['selection', 'validation'].map(fold => ({ seed, fold })));
  return {
    timing: timingTrials,
    timingInformation: {
      presence: measureSymbols(timingRows, timingRows.map(row => row.target[0])),
      paddedZeroOnly: measureSymbols(timingRows, timingRows.map(row => row.value)),
    },
    inertial: folds.flatMap(({ seed, fold }) => inertial(seed, fold)),
    shell: folds.map(({ seed, fold }) => shell(seed, fold)),
  };
}

module.exports = { run };
if (require.main === module) {
  const result = run();
  const path = process.argv[2];
  if (!path) throw new Error('Usage: node sphero/check-motion-mini-exams.cjs NEW_RESULTS.json');
  writeFileSync(path, JSON.stringify(result), { flag: 'wx' });
}
