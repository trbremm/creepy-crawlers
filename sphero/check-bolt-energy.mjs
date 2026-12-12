import assert from 'node:assert/strict';
import twin from '../docs/bolt/twin.js';
import { compareEnergy } from '../docs/bolt/recall/energy-comparison.js';
import { electricSample, motorModel } from '../docs/bolt/recall/motor-energy.js';

const { rows, distance, duration } = compareEnergy(twin);
const [idle, continuous, repeated] = rows;
assert.equal(idle.distance, 0);
assert.equal(idle.driveJoules, 0);
for (const row of rows) {
  assert.ok(Math.abs(row.supplyJoules - row.driveJoules - duration * motorModel.idleWatts) < 1e-9);
  assert.equal(row.frames.length, idle.frames.length);
}
for (const row of [continuous, repeated]) assert.ok(Math.abs(row.distance - distance) < 0.001);
assert.ok(repeated.driveJoules > continuous.driveJoules);
const still = { rim: [0, 0], th: 0, yawRate: 0 };
const moving = { ...still, rim: [0.40, 0] };
assert.ok(electricSample([120, 120], still).driveWatts > electricSample([120, 120], moving).driveWatts);
assert.equal(electricSample([0, 0], moving).driveWatts, 0);
const left = electricSample([100, 140], { ...moving, yawRate: 2 });
const right = electricSample([140, 100], { ...moving, yawRate: -2 });
assert.deepEqual(left.motorWatts, [...right.motorWatts].reverse());
console.log(JSON.stringify({ duration, rows: rows.map(({ frames, ...row }) => row) }, null, 2));
