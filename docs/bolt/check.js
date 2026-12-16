'use strict';

const assert = require('node:assert/strict');
const { RollingBall, Twin, arena, dt, reach, start } = require('./twin.js');
const { MotorVolume } = require('./motor-volume.js');

function run(options, goal = null) {
  const trial = new Twin(options);
  for (let tick = 0; tick < 650 && trial.status === 'running'; tick++) trial.step(goal);
  assert.notEqual(trial.status, 'running');
  return trial;
}

const delayed = new Twin({ delayMs: 80 });
for (let tick = 0; tick < 4; tick++) delayed.step(null);
assert.deepEqual(delayed.ball.pos, start);
delayed.step(null);
assert.ok(delayed.ball.speed > 0);
assert.ok(delayed.ball.motors[0] < delayed.applied[0] / 255);

const pulse = run({});
assert.equal(pulse.status, 'pulseComplete');
assert.ok(pulse.ball.distance - pulse.releaseDistance > 0.05);
assert.ok(pulse.ball.velocity[1] <= 0);
const reverse = run({ left: -64, right: -64 });
assert.equal(reverse.status, 'pulseComplete');
assert.ok(Math.abs(reverse.ball.distance - pulse.ball.distance) < 1e-8);
assert.ok(reverse.ball.pos[1] > start[1]);

const spin = run({ left: 64, right: -64 });
assert.equal(spin.status, 'pulseComplete');
assert.ok(spin.ball.heading > 20);
assert.ok(spin.ball.distance < 1e-8);

const normal = run({ left: 128, right: 128 });
const slick = run({ floor: 'slick', left: 128, right: 128 });
assert.ok(normal.peakSlip < 1e-8);
assert.ok(slick.peakSlip > 0.1);
assert.ok(slick.ball.distance < normal.ball.distance);

const wall = new RollingBall();
for (let tick = 0; tick < 400 && !wall.hitWall; tick++) wall.step(255, 255);
assert.ok(wall.hitWall);
assert.ok(Math.abs(wall.pos[1] - arena.radius) < 1e-8);

let reached = 0;
const cases = [[0.65, 0.32], [1.35, 0.32], [1, 0.25]];
for (const goal of cases) {
  const trial = run({}, goal);
  assert.equal(trial.status, 'reached');
  assert.ok(Math.hypot(trial.ball.pos[0] - goal[0], trial.ball.pos[1] - goal[1]) <= reach);
  assert.ok(trial.ball.speed < 0.015);
  assert.ok(Math.abs(trial.ball.yawRate) < 0.05);
  reached++;
}

const stress = cases.map((goal) => run({ floor: 'slick', delayMs: 180 }, goal));

// Check the forecast against the later state, not the current simulator state.
// The predictor gets only delayed observations and previously issued commands.
const commandDelayMs = 140;
const arrivalTicks = commandDelayMs / (dt * 1000);
const predictive = new Twin({ predict: true, observationDelayMs: 60, commandDelayMs });
const forecasts = new Map();
let forecastMovedAhead = false;
let forecastCount = 0;
const goal = [1.35, 0.32];
while (predictive.status === 'running') {
  const { ticks, ball } = predictive;
  const due = forecasts.get(ticks);
  if (due) {
    assert.ok(Math.hypot(ball.pos[0] - due[0], ball.pos[1] - due[1]) < 1e-8);
    forecastCount++;
  }
  const current = ball.pos;
  predictive.step(goal);
  const predicted = predictive.forecast.pos;
  if (Math.hypot(predicted[0] - current[0], predicted[1] - current[1]) > 0.02) forecastMovedAhead = true;
  forecasts.set(ticks + arrivalTicks, predicted);
}
assert.equal(predictive.status, 'reached');
assert.ok(forecastMovedAhead && forecastCount >= 100);

const noDelay = { observationDelayMs: 0, commandDelayMs: 0 };
const immediate = run(noDelay, goal);
const predictedImmediate = run({ ...noDelay, predict: true }, goal);
assert.deepEqual(predictedImmediate.ball.pos, immediate.ball.pos);
assert.equal(predictedImmediate.time, immediate.time);

const trials = new Twin({ predict: true, trialShelfCount: 3 });
const chosen = new Set();
while (trials.status === 'running') {
  trials.step([1.28, 1.29]);
  chosen.add(trials.trials.choice);
}
assert.equal(trials.status, 'reached');
assert.ok([...chosen].some((choice) => choice.startsWith('bearing_')));
assert.ok([...chosen].some((choice) => choice.startsWith('pivot ') || choice.startsWith('nudge ')));

const brakingBall = new RollingBall();
for (let tick = 0; tick < 20; tick++) brakingBall.step(120, 120);
assert.ok(brakingBall.driveWork > brakingBall.kineticEnergy);
assert.equal(brakingBall.brakeWork, 0);
for (let tick = 0; tick < 10; tick++) brakingBall.step(-180, -180);
assert.ok(brakingBall.brakeWork > 0);

const onePair = { predict: true, trialShelfCount: 1 };
const normalWork = run(onePair, [1.35, 0.32]);
const lowerWork = run({ ...onePair, energyWeight: 0.5 }, [1.35, 0.32]);
assert.equal(lowerWork.status, 'reached');
assert.ok(lowerWork.ball.effort < normalWork.ball.effort);
assert.ok(lowerWork.ball.driveWork < normalWork.ball.driveWork);

const motorVolume = new MotorVolume({
  anchors: 4, recurrent: true, field: new Array(64).fill(0), links: new Array(32).fill(0),
  motor: new Array(16).fill(0), bias: [Math.atanh(0.2), Math.atanh(-0.2)]
});
const pure = new Twin({ delayMs: 0, motorController: motorVolume.step.bind(motorVolume) });
pure.step(start);
assert.deepEqual(pure.applied, [51, -51]);
assert.equal(pure.controller, null);
assert.equal(pure.predictor, null);
assert.equal(pure.trials, null);

const relieved = new MotorVolume({
  anchors: 4, recurrent: true, field: new Array(64).fill(0), links: new Array(32).fill(0),
  motor: new Array(16).fill(0), bias: [Math.atanh(0.2), Math.atanh(-0.2)],
  relief: require('../../sphero/school-settle.cjs').trainRelief()
});
const atRest = { pos: start, th: 0, velocity: [0, 0], yawRate: 0 };
let power;
for (let tick = 0; tick < 60; tick++) power = relieved.step(atRest, start, [0, 0]);
assert.deepEqual(power.map(Math.abs), [0, 0]);
assert.deepEqual(relieved.step(atRest, [1.5, 0.9], [0, 0]), [51, -51]);

console.log('PASS motor delay, motor lag, coast, reverse, differential turn, grip and wall contact');
console.log('PASS command-arrival forecasting, asymmetric delay, and zero-delay equivalence');
console.log('PASS body trials reach a rear beacon and select both shelf and primitive proposals');
console.log('Nominal beacons: ' + reached + '/' + cases.length + ' stopped inside the target');
console.log('Low grip and 180 ms one-way delay: ' + stress.map((trial) => trial.status).join(', '));
