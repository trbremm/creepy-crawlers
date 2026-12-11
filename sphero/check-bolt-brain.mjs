import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import model from '../docs/bolt/twin.js';
import sensorModel from '../docs/bolt/sensors.js';
import motorModel from '../docs/bolt/motor-volume.js';
import weights from '../docs/bolt/motor-volume-weights.js';
import { verify } from '../volumes/engine.mjs';
import { createBoltBrain } from './bolt-brain.mjs';

const { RollingBall, floors, dt } = model;
const { SensorRig } = sensorModel;
const { MotorVolume } = motorModel;
const origin = [0.42, 0.62];
const goal = [0.51, 0.11];
const zero = [0, 0];
const duration = 180;
const lossTick = 30;
const returnTick = 74;
const empty = pair => pair.every(power => power === 0);

function run({ tractionProgram, fixture, sensorSeed, weights, commandDelay, useReflex }) {
  const body = new RollingBall();
  body.pos = origin.slice();
  body.th = 0;
  const rig = new SensorRig({ noisy: fixture !== 'nominal_clean', seed: sensorSeed });
  const motor = new MotorVolume(weights, { delay: [3 * dt * 1000, commandDelay * dt * 1000] });
  const brain = createBoltBrain({ tractionProgram, motor, useReflex });
  const queue = Array.from({ length: commandDelay }, () => zero);
  const frames = [];
  const positions = [];
  let settleTicks = 0;
  let settled = false;
  for (let tick = 0; tick < duration; tick++) {
    body.floor = fixture === 'slick' || (fixture === 'returns_to_grip' && tick >= 20 && tick < returnTick)
      ? floors.slick : floors.nominal;
    positions.push(body.pos.map((value, i) => value - origin[i]));
    const captured = rig.capture(body);
    // Drop one packet the integrator needs. Later packets are delivered as usual.
    const packets = fixture === 'packet_loss' && tick === lossTick
      ? captured.filter(packet => packet.sensor !== 'accelerometer') : captured;
    const frame = brain.step({ tick, packets }, goal);
    const sensed = frame.sensing.pose?.pos;
    const matchingPose = positions[frame.sensing.sampleTick];
    const poseError = sensed ? Math.hypot(...sensed.map((value, i) => value - matchingPose[i])) : null;
    queue.push(frame.command);
    const applied = queue.shift();
    body.step(...applied);
    const pos = body.pos.map((value, i) => value - origin[i]);
    const error = Math.hypot(...goal.map((value, i) => value - pos[i]));
    const quiet = error <= 0.07 && body.speed < 0.025 && Math.abs(body.yawRate) < 0.1 &&
      applied.every(power => Math.abs(power) <= 8);
    settleTicks = quiet ? settleTicks + 1 : 0;
    settled ||= settleTicks >= 10;
    frames.push({ tick, packets, ...frame, applied, truth: {
      pos, error, poseError, speed: body.speed, yawRate: body.yawRate, slip: body.slip,
      driveWork: body.driveWork, motorEffort: body.effort, wall: body.hitWall,
    } });
  }
  const cuts = frames.filter(frame => frame.reflex.appliedGain < 1 && frame.status === 'ready');
  const firstFault = frames.findIndex(frame => frame.status === 'stale-sensors');
  const last = frames.at(-1).truth;
  const lastEstimate = frames.findLast(frame => frame.sensing.pose);
  if (fixture === 'packet_loss') {
    assert.ok(firstFault >= lossTick);
    const { sampleAge } = frames[firstFault].sensing;
    assert.equal(sampleAge, 9);
    assert.ok(frames.slice(firstFault).every(frame => empty(frame.command)));
    assert.ok(frames.slice(firstFault + commandDelay).every(frame => empty(frame.applied)));
  } else {
    assert.equal(firstFault, -1);
  }
  assert.ok(frames.slice(0, 3).every(frame => empty(frame.command)));
  const recovery = fixture === 'returns_to_grip' && cuts.some(frame => frame.tick < returnTick)
    ? frames.slice(returnTick).find(frame => frame.reflex.held && frame.reflex.appliedGain === 1)?.tick ?? null
    : null;
  return {
    fixture, sensorSeed, motorSeed: weights.seed, commandDelay, useReflex,
    metrics: {
      settled, wall: last.wall, finalError: last.error, poseError: lastEstimate.truth.poseError,
      estimatedGoalError: Math.hypot(...goal.map((value, i) => value - lastEstimate.sensing.pose.pos[i])),
      peakSlip: Math.max(...frames.map(f => f.truth.slip)),
      driveWork: last.driveWork, motorEffort: last.motorEffort,
      interventionTicks: cuts.length,
      interventions: cuts.filter(({ tick }) => frames[tick - 1]?.reflex.appliedGain === 1).length,
      firstFault: firstFault < 0 ? null : firstFault,
      recoveryTicks: recovery === null ? null : recovery - returnTick,
    },
    frames,
  };
}

export function bench(compiled) {
  verify(compiled);
  const tractionProgram = compiled.runs.find(run => run.name === 'live_socket').program;
  // Invalid requests must leave the actuator off, even if the motor later recovers.
  const body = new RollingBall();
  const rig = new SensorRig();
  let calls = 0;
  const motor = { step: () => (++calls === 1 ? [NaN, 255] : [100, 100]) };
  const brain = createBoltBrain({ tractionProgram, motor });
  for (let tick = 0; tick < 10; tick++) {
    const frame = brain.step({ tick, packets: rig.capture(body) }, goal);
    assert.ok(empty(frame.command));
    if (tick >= 3) assert.equal(frame.status, 'invalid-motor-request');
  }
  assert.equal(calls, 1);
  const runs = [];
  for (const fixture of ['nominal', 'slick', 'returns_to_grip', 'packet_loss', 'nominal_clean']) {
    for (const sensorSeed of [11, 23, 47]) {
      for (const frozen of weights.filter(model => model.recurrent && model.relief)) {
        for (const commandDelay of [2, 6]) {
          for (const useReflex of fixture === 'nominal_clean' ? [false] : [false, true]) {
            runs.push(run({ tractionProgram, fixture, sensorSeed, weights: frozen, commandDelay, useReflex }));
          }
        }
      }
    }
  }
  return runs;
}

export function summarize(runs) {
  const groups = new Map();
  for (const run of runs) {
    const key = run.fixture + (run.useReflex ? '_reflex' : '_control');
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(run);
  }
  return Object.fromEntries([...groups].map(([key, group]) => {
    const values = group.map(run => run.metrics);
    const mean = name => values.reduce((sum, item) => sum + item[name], 0) / group.length;
    const recovery = values.map(item => item.recoveryTicks).filter(ticks => ticks !== null);
    return [key, {
      runs: group.length, settled: values.filter(m => m.settled).length, walls: values.filter(m => m.wall).length,
      finalError: mean('finalError'), poseError: mean('poseError'), estimatedGoalError: mean('estimatedGoalError'),
      peakSlip: mean('peakSlip'), driveWork: mean('driveWork'),
      motorEffort: mean('motorEffort'), interventionRuns: values.filter(m => m.interventionTicks > 0).length,
      interventions: values.reduce((sum, m) => sum + m.interventions, 0),
      recovered: recovery.length, longestRecoveryTicks: recovery.length ? Math.max(...recovery) : null,
      faults: values.filter(m => m.firstFault !== null).length,
    }];
  }));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [compiledFile, output] = process.argv.slice(2);
  if (!compiledFile) throw new Error('Usage: node sphero/check-bolt-brain.mjs COMPILED.json [NEW_RESULTS.json]');
  const runs = bench(JSON.parse(readFileSync(compiledFile, 'utf8')));
  const summary = summarize(runs);
  if (output) writeFileSync(output, JSON.stringify({ summary, runs }) + '\n', { flag: 'wx' });
  console.log(JSON.stringify(summary, null, 2));
}
