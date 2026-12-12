import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { test } from 'node:test';
import { createTwin, DEFAULT, freeRollVelocity, makeBumpTrial, record } from '../docs/sphero/twin.mjs';
import { runShortfallBench } from './check-motion-shortfall.mjs';

const near = (a, b, tolerance = 1e-8) => assert(Math.abs(a - b) <= tolerance, `${a} vs ${b}`);
const seeds = [11, 29, 47];
const modes = ['approaching', 'still', 'receding'];
const rows = [];

test('local terrain drag changes only the requested rolling tick', () => {
  const velocity = [0.3, 0];
  const command = { speed: 0.3, heading: 0 };
  const clean = createTwin({ velocity });
  const explicitZero = createTwin({ velocity });
  const gravel = createTwin({ velocity });

  clean.step(command);
  explicitZero.step(command, { surfaceDrag: 0 });
  assert.deepEqual(clean.snapshot(), explicitZero.snapshot());
  assert.deepEqual(clean.snapshot().robot.velocity, freeRollVelocity(velocity, command, DEFAULT));

  const start = gravel.snapshot();
  assert.throws(() => gravel.step(command, { surfaceDrag: -1 }), RangeError);
  assert.deepEqual(gravel.snapshot(), start);
  gravel.step(command, { surfaceDrag: 50 });
  const slowed = gravel.snapshot().robot.velocity;
  assert.ok(slowed[0] < clean.snapshot().robot.velocity[0]);
  near(slowed[1], 0);
  gravel.step(command);
  assert.deepEqual(gravel.snapshot().robot.velocity, freeRollVelocity(slowed, command, DEFAULT));
});

test('matched impacts have the same location and pre-impact speed and follow the impulse law', () => {
  for (const seed of seeds) {
    const runs = modes.map(mode => {
      const trial = makeBumpTrial({
        mode, seed, parameters: { positionNoise: 0.001, velocityNoise: 0.01, accelerationNoise: 0.05 },
      });
      const result = record(trial);
      assert.deepEqual(result, record(trial), 'Repeatable noisy telemetry');
      const impact = result.truth.impacts.find(event => event.kind === 'target');
      assert(impact, `Missed ${mode}`);
      near(impact.impulse, DEFAULT.mass * (1 + DEFAULT.restitution) * impact.closingSpeed);
      return { mode, seed, ...impact, firstSample: result.telemetry.find(row => row.t >= impact.t) };
    });
    runs.forEach(row => {
      near(row.t, runs[1].t);
      near(row.position[0], runs[1].position[0]);
      near(row.preVelocity[0], runs[1].preVelocity[0]);
    });
    assert(runs[0].impulse > runs[1].impulse && runs[1].impulse > runs[2].impulse);
    assert.notDeepEqual(runs[0].firstSample.acceleration, runs[1].firstSample.acceleration);
    rows.push(...runs);
  }
  assert.notDeepEqual(rows[0].firstSample, rows[3].firstSample, 'Different noise seeds');
});

test('different restitution can make a moving and a still target share an impulse', () => {
  const still = record(makeBumpTrial({ mode: 'still', parameters: { restitution: 0.7 } }));
  const a = still.truth.impacts.find(row => row.kind === 'target');
  const moving = record(makeBumpTrial({ mode: 'approaching', parameters: {
    restitution: 1.7 * a.closingSpeed / (a.closingSpeed + 0.24) - 1,
  } }));
  const b = moving.truth.impacts.find(row => row.kind === 'target');
  near(a.impulse, b.impulse);
  assert.notEqual(a.closingSpeed, b.closingSpeed);
  rows.push({ ambiguity: [a, b] });
});

test('finite-mass target conserves momentum and respects restitution', () => {
  const world = createTwin({ start: [0.5, 0.825], velocity: [0.7, 0], target: {
    position: [1, 0.825], velocity: [-0.24, 0], radius: 0.095, mass: 0.27,
  } });
  for (let i = 0; i < 150; i++) world.step({ speed: 0.7, heading: 0 });
  const hit = world.events().find(event => event.kind === 'target');
  assert(hit);
  near(DEFAULT.mass * hit.preVelocity[0] + 0.27 * hit.targetPreVelocity[0],
       DEFAULT.mass * hit.postVelocity[0] + 0.27 * hit.targetPostVelocity[0]);
  near(hit.postVelocity[0] - hit.targetPostVelocity[0], -DEFAULT.restitution * hit.closingSpeed);
});

test('swept disks and walls catch an impact within one large step', () => {
  const parameters = { dt: 0.05, traction: 0, rollingDrag: 0 };
  const target = createTwin({ parameters, start: [0.4, 0.825], velocity: [20, 0],
    target: { position: [0.8, 0.825], velocity: [0, 0], radius: 0.095 } });
  target.step();
  assert.equal(target.events()[0].kind, 'target');
  assert(target.snapshot().robot.velocity[0] < 0);
  const wall = createTwin({ parameters, start: [2.4, 0.825], velocity: [20, 0] });
  wall.step();
  assert.equal(wall.events()[0].kind, 'wall');
  assert(wall.snapshot().robot.position[0] <= DEFAULT.width - DEFAULT.radius);
  assert(wall.snapshot().robot.velocity[0] < 0);
});

test('controller sees only sampled observations and cannot mutate the plant', () => {
  const trial = makeBumpTrial();
  let called = 0;
  const result = record(trial, sample => {
    assert(!Object.hasOwn(sample, 'truth') && !Object.hasOwn(sample, 'target'));
    near(sample.t, called++ * 0.02);
    return trial.command;
  }, 0.1);
  assert.equal(called, 5);
  assert.equal(result.telemetry.length, 6);
  const world = createTwin();
  world.observe().position[0] = 100;
  assert.equal(world.observe().position[0], 0.42);
  assert.throws(() => world.step({ speed: Infinity, heading: 0 }), TypeError);
});

test('save verification rows when requested', () => {
  if (process.env.SPHERO_CHECK_OUT) {
    writeFileSync(process.env.SPHERO_CHECK_OUT, JSON.stringify({ rows }) + '\n', { flag: 'wx' });
  }
});

test('motion shortfall separates sustained wall contact from free rolls and finite impacts', () => {
  const rows = runShortfallBench();
  assert.equal(rows.length, 27);
  for (const row of rows) {
    assert(!row.impactBeforeContact);
    if (row.mode === 'wall') {
      assert(row.impulseDelay !== null && row.impulseDelay <= 0.02);
      assert(row.shortfallDelay !== null && row.shortfallDelay > 0 && row.shortfallDelay < 0.4);
    } else {
      assert.equal(row.contacts, row.mode === 'free' ? 0 : 1);
      assert.equal(row.sustainedAt, null);
    }
  }
});
