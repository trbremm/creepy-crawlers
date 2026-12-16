import assert from 'node:assert/strict';
import { MotorEnergy } from '../docs/bolt/recall/motor-energy.js';
import { arenaDriveBudget, makePace, ghostPace } from '../docs/bolt/recall/energy-pace.js';
import checkpoint from '../docs/bolt/recall/energy-pace-weights.js';
import { heldOut, run } from './energy-pace-fixtures.mjs';

const fresh = [
  { course: [[0.59, 0.96]], seed: 163 },
  { course: [[0.70, 0.75]], seed: 179 },
  { course: [[0.40, 1.31]], seed: 223 },
  { course: [[0.73, 1.01], [0.92, 0.78]], seed: 163 },
  { course: [[0.45, 0.89], [0.72, 0.77], [0.92, 0.56]], seed: 179 },
  { course: [[0.35, 0.96], [0.72, 0.94]], seed: 223 },
  { course: [[0.61, 0.88], [0.68, 0.68]], seed: 163, body: [0.65, 1] },
  { course: [[0.60, 0.92], [0.79, 0.75]], seed: 179, body: [1, 0.65] },
  { course: [[1.14, 0.83]], seed: 223 },
];

const learned = makePace(checkpoint.trials.find(record => record.seed === checkpoint.selected).weights);
const tests = (rows, controller) => rows.map(fixture => ({
  fixture, baseline: run(fixture, controller.learned),
  paced: run(fixture, controller.learned, controller.pace),
}));
const summarize = rows => Object.fromEntries(['baseline', 'paced'].map(key =>
  [key, Object.fromEntries(['targets', 'total', 'seconds', 'hits', 'drive', 'supply'].map(field =>
    [field, rows.reduce((sum, row) => sum + row[key][field], 0)]))]));
const memory = { learned: true, pace: learned };
const ghost = { learned: false, pace: ghostPace };
const selection = checkpoint.trials.map(trial => ({
  seed: trial.seed, results: summarize(tests(heldOut, { learned: true, pace: makePace(trial.weights) })),
}));
const comparison = Object.fromEntries([['memory', memory], ['ghost', ghost]].map(([name, controller]) => {
  const rows = tests(fresh, controller);
  return [name, { summary: summarize(rows), rows }];
}));
const quietPower = summarize(tests(fresh, { learned: true, pace: (raw, pose, goal) => learned(raw, pose, goal, 0) }));

for (const pace of [learned, ghostPace]) {
  const pose = { pos: [0.2, 0.3] }, goal = [0.7, 0.6];
  assert.deepEqual(pace([100, 140], pose, goal, 0.5), pace([140, 100], pose, goal, 0.5).reverse());
  const common = pair => pair[0] + pair[1];
  assert.ok(common(pace([100, 140], pose, goal, 2)) < common(pace([100, 140], pose, goal, 0)));
}
const meter = new MotorEnergy();
const ball = { rim: [0, 0], th: 0, yawRate: 0 };
const budget = 0.0004, command = [120, -70], dt = 0.02;
const scale = meter.affordableScale(command, ball, dt, budget);
assert.ok(scale > 0 && scale < 1);
meter.step(command.map(value => value * scale), ball, dt);
assert.ok(meter.driveJoules <= budget && budget - meter.driveJoules < 1e-8);
assert.equal(meter.affordableScale(command, ball, dt, 0), 0);
for (const controller of [memory, ghost]) {
  const limited = run(fresh[0], controller.learned, controller.pace, 0.02);
  assert.ok(limited.exhausted && limited.reserve < 1e-8 && limited.drive <= 0.02);
}
for (const result of Object.values(comparison)) {
  const { baseline, paced } = result.summary;
  assert.ok(result.rows.every(row => row.paced.drive <= arenaDriveBudget && row.baseline.drive <= arenaDriveBudget));
  if (!process.argv.includes('--report')) {
    assert.ok(paced.targets >= baseline.targets);
    assert.ok(paced.drive < baseline.drive && paced.supply < baseline.supply);
    assert.ok(paced.hits <= baseline.hits);
  }
}
console.log(JSON.stringify({ budget: arenaDriveBudget, selection, comparison, quietPower }, null, 2));
