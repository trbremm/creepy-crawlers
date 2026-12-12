import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import bolt from '../docs/bolt/twin.js';
import { createNeedReaction } from './bolt-need-reaction.mjs';

const { RollingBall, floors, dt } = bolt;
const arms = {
  active: { constrained: true, need: 0.95 },
  neutral: { constrained: true, need: 0.95, neutral: true },
  lowNeed: { constrained: true, need: 0.10 },
  noCue: { constrained: true, need: 0.95, noCue: true },
  free: { constrained: false, need: 0.95 },
};
const pulseTicks = 24;
const runTicks = 90;
const watchdogTicks = 40;
const commandDelayTicks = 4;
const approachCases = [[130, .055], [155, .070], [180, .085]];
const positionAnchor = 1;

function stepWithContact(ball, command, wall, direction, constrained) {
  ball.step(command, command);
  assert.equal(ball.hitWall, false, 'A terminal arena boundary would invalidate this fixture.');
  if (!constrained || direction * (ball.pos[0] - wall) <= 0) return false;

  // Interior plane is unilateral: leave shell rotation, yaw and motor state intact.
  ball.pos = [wall, ball.pos[1]];
  ball.velocity = [direction * Math.min(direction * ball.velocity[0], 0), ball.velocity[1]];
  return true;
}

function run({ floor, power, gap, direction }, arm) {
  const ball = new RollingBall(floors[floor]);
  ball.pos = [positionAnchor - 0.45 * direction, 0.75];
  ball.th = direction === 1 ? 0 : Math.PI;
  const wall = ball.pos[0] + direction * gap;
  const react = createNeedReaction();
  const delayed = Array(commandDelayTicks).fill(0);
  const frames = [];
  let clippedSteps = 0;
  let strokeStart = null;

  for (let tick = 0; tick < runTicks; tick++) {
    // The test sense reads the result of the previous body step.
    const nativeEvidence = clippedSteps >= 3 ? 0.95 : 0.05;
    const evidence = arm.noCue ? 0.05 : nativeEvidence;
    const { urgeToChange } = react({ evidence, fresh: true, need: arm.need });
    const consumed = arm.neutral ? 0 : urgeToChange;
    if (strokeStart === null && consumed >= 0.5) strokeStart = tick;

    let issued = power;
    if (strokeStart !== null) issued = tick < strokeStart + pulseTicks ? -160 : 0;
    const before = {
      x: ball.pos[0] - positionAnchor,
      y: ball.pos[1],
      vx: ball.velocity[0],
      vy: ball.velocity[1],
      shellX: ball.rim[0],
      force: ball.motors.slice(),
      delayed: delayed.slice(),
      clippedSteps,
    };
    delayed.push(issued);
    const applied = delayed.shift();
    const contact = stepWithContact(ball, applied, wall, direction, arm.constrained);
    clippedSteps = contact ? clippedSteps + 1 : 0;
    frames.push({ tick, nativeEvidence, evidence, need: arm.need, fresh: true, urgeToChange, consumed,
      issued, applied, before, contact, clearance: direction * (wall - ball.pos[0]),
      outwardSpeed: -direction * ball.velocity[0] });
  }
  return { strokeStart, frames };
}

function summarize(run, fork) {
  const during = run.frames.slice(fork, fork + watchdogTicks);
  let speedRun = 0;
  let speedTick = null;
  let clearanceTick = null;
  for (const frame of during) {
    speedRun = frame.outwardSpeed >= 0.050 ? speedRun + 1 : 0;
    if (speedRun === 3 && speedTick === null) speedTick = frame.tick;
    if (clearanceTick === null && frame.clearance >= 0.020) clearanceTick = frame.tick;
  }
  const motionAway = Math.max(...during.map(frame => frame.clearance));
  const firstFree = during.find(frame => !frame.contact);
  const release = run.frames.find(frame => firstFree && frame.tick === firstFree.tick + 1);
  return { strokeStart: run.strokeStart, speedTick, clearanceTick, motionAway,
    windowTicks: during.length, peakOutwardSpeed: Math.max(...during.map(frame => frame.outwardSpeed)),
    released: release ? (release.fresh && release.evidence === 0.05 && release.urgeToChange === 0) : false,
    releaseTick: release?.tick ?? null };
}

function compare(scene) {
  const runs = Object.fromEntries(Object.entries(arms).map(([name, arm]) => [name, run(scene, arm)]));
  const active = runs.active;
  const fork = active.frames.findIndex(frame => frame.nativeEvidence === 0.95);
  assert.ok(fork >= 0, 'Every constrained fixture must reach the intended body state.');
  assert.equal(active.strokeStart, fork, 'Ideal high cue must mobilize the high-need reaction on the fresh tick.');
  for (const name of ['neutral', 'lowNeed', 'noCue']) {
    const control = runs[name];
    assert.deepEqual(active.frames.slice(0, fork + 1).map(row => row.before),
      control.frames.slice(0, fork + 1).map(row => row.before));
    assert.deepEqual(active.frames.slice(0, fork + commandDelayTicks).map(row => row.applied),
      control.frames.slice(0, fork + commandDelayTicks).map(row => row.applied));
  }
  for (const row of active.frames.slice(0, fork + 1)) {
    assert.equal(row.urgeToChange, runs.neutral.frames[row.tick].urgeToChange);
  }
  for (const trial of Object.values(runs)) {
    const count = trial.frames.filter(row => row.applied === -160).length;
    assert.equal(count, trial.strokeStart === null ? 0 : pulseTicks);
  }

  const scores = Object.fromEntries(Object.entries(runs).map(([name, trial]) => [name, summarize(trial, fork)]));
  const controlQuiet = Object.entries(runs).filter(([name]) => name !== 'active')
    .every(([, trial]) => trial.strokeStart === null && trial.frames.every(row => row.issued >= 0));
  const constrainedStill = ['neutral', 'lowNeed', 'noCue']
    .every(name => scores[name].speedTick === null && scores[name].clearanceTick === null);
  const score = scores.active;
  const passed = score.speedTick !== null && score.clearanceTick !== null && score.released &&
    controlQuiet && constrainedStill;
  return { scene, fork, runs, scores, passed };
}

function checkMirrors(straight, reflected, twice) {
  const near = (x, y) => assert.ok(Math.abs(x - y) < 1e-10);
  assert.deepEqual(straight, twice);
  assert.equal(straight.fork, reflected.fork);
  assert.equal(straight.passed, reflected.passed);
  for (const name of Object.keys(arms)) {
    const base = straight.runs[name];
    const other = reflected.runs[name];
    assert.equal(base.strokeStart, other.strokeStart);
    for (const [index, frame] of base.frames.entries()) {
      const pair = other.frames[index];
      near(frame.before.x, -pair.before.x);
      near(frame.before.vx, -pair.before.vx);
      near(frame.before.shellX, -pair.before.shellX);
      near(frame.before.y, pair.before.y);
      near(frame.before.vy, pair.before.vy);
      near(frame.clearance, pair.clearance);
      near(frame.outwardSpeed, pair.outwardSpeed);
      for (const key of ['nativeEvidence', 'evidence', 'urgeToChange', 'consumed', 'contact', 'issued', 'applied']) {
        assert.equal(frame[key], pair[key], key);
      }
    }
  }
}

const cases = [];
for (const floor of ['nominal', 'slick']) {
  for (const [power, gap] of approachCases) {
    const fixture = { floor, power, gap, direction: 1 };
    const mirror = scene => ({ ...scene, direction: -scene.direction });
    const straight = compare(fixture);
    const reflected = compare(mirror(fixture));
    checkMirrors(straight, reflected, compare(mirror(mirror(fixture))));
    cases.push({ straight, reflected });
    const { scores, fork } = straight;
    const { motionAway, peakOutwardSpeed, clearanceTick, speedTick, releaseTick, windowTicks } = scores.active;
    const delay = (tick, offset = 0) => tick === null ? null : Math.round((tick - fork + offset) * dt * 1000);
    console.log(JSON.stringify({ floor, power, fork, passed: straight.passed, windowTicks,
      clearanceMm: Math.round(motionAway * 1000), peakOutwardMmPerSec: Math.round(peakOutwardSpeed * 1000),
      clearanceMs: delay(clearanceTick, 1), speedMs: delay(speedTick, 1), releaseMs: delay(releaseTick) }));
  }
}
const passed = cases.filter(row => row.straight.passed && row.reflected.passed).length;
console.log(passed + '/' + cases.length + ' passed in both orientations; body feasibility gate: ' + (passed >= 5));
if (process.argv[2]) writeFileSync(process.argv[2], gzipSync(JSON.stringify({ dt, passed, cases })), { flag: 'wx' });
