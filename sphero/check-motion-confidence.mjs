/** Matched counterfactuals for deciding whether to spend six ticks probing. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import plant from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motorModel from '../docs/bolt/motor-volume.js';
import weights from '../docs/bolt/motor-volume-weights.js';
import { createBoltBrain } from './bolt-brain.mjs';

const { RollingBall, floors, dt } = plant;
const profiles = ['firm', 'slip-onset', 'restored', 'bias', 'gap'];
const origin = [0.85, 0.75];
const relative = pos => pos.map((value, i) => value - origin[i]);
const difference = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

function scenes(seed, fold) {
  let state = seed + (fold === 'selection' ? 10000 : 20000);
  const random = () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return (state + 0.5) / 2 ** 32;
  };
  const rows = [];
  for (let route = 0; route < 4; route++) {
    const angle = (random() - 0.5) * 2.4;
    const range = 0.15 + random() * 0.55;
    const goal = [range * Math.cos(angle), range * Math.sin(angle)];
    const fork = 28 + Math.floor(random() * 26);
    const noiseSeed = Math.floor(random() * 2 ** 31);
    for (const profile of profiles) for (const delay of [2, 6]) {
      rows.push({ seed, fold, route, profile, delay, fork, goal, noiseSeed });
    }
  }
  return rows;
}

function packetsAt(scene, tick, packets) {
  if (scene.profile === 'gap' && tick >= scene.fork - 4 && tick <= scene.fork + 3) {
    return packets.filter(packet => packet.sensor !== 'encoder');
  }
  if (scene.profile === 'bias' && tick >= 6) {
    return packets.map(packet => packet.sensor === 'accelerometer'
      ? { ...packet, values: { ...packet.values, y: packet.values.y + 0.04 } } : packet);
  }
  return packets;
}

function runArm(scene, program, model, probe) {
  const { delay, goal, fork, profile } = scene;
  const ball = new RollingBall();
  ball.pos = origin.slice();
  ball.th = 0;
  const rig = new sensors.SensorRig({ noisy: true, seed: scene.noiseSeed });
  const volume = new motorModel.MotorVolume(model, { delay: [60, delay * dt * 1000] });
  let pulse = false;
  const motor = { step(pose, goal, previous) {
    const pursuit = volume.step(pose, goal, previous);
    return pulse ? [24, 24] : pursuit;
  } };
  const brain = createBoltBrain({ tractionProgram: program, motor, useReflex: false });
  const queue = Array.from({ length: delay }, () => [0, 0]);
  const velocities = [];
  const prefix = createHash('sha256');
  let checkpoint;
  let startRange, startEffort;
  for (let tick = 0; tick < fork + 30 + delay; tick++) {
    const slippery = (profile === 'slip-onset' && tick >= fork - 8) ||
      (profile === 'restored' && tick < fork - 8);
    ball.floor = slippery ? floors.slick : floors.nominal;
    velocities.push(ball.velocity.slice());
    const packets = packetsAt(scene, tick, rig.capture(ball));
    pulse = probe && tick >= fork && tick < fork + 6;
    const frame = brain.step({ tick, packets }, goal);
    if (tick < fork) prefix.update(JSON.stringify([packets, frame, ball.pos, ball.velocity, queue]));
    if (tick === fork) {
      const { pose, sampleTick } = frame.sensing;
      const error = pose ? difference(pose.velocity, velocities[sampleTick]) : null;
      checkpoint = { prefix: prefix.digest('hex'), sampleTick, error,
        reliable: error !== null && error <= 0.10,
        rangeBin: pose ? (difference(pose.pos, goal) < 0.25 ? 'near' : 'far') : 'missing',
        status: frame.status };
      startRange = difference(relative(ball.pos), goal);
      startEffort = ball.effort;
    }
    // Zero new commands during the drain; only earlier decisions reach the plant.
    queue.push(tick < fork + 30 ? frame.command : [0, 0]);
    ball.step(...queue.shift());
  }
  return { checkpoint, outcome: { progress: startRange - difference(relative(ball.pos), goal),
    effort: ball.effort - startEffort, wall: ball.hitWall } };
}

function pair(scene, program, model) {
  // Reconstruct the same hidden RNG, packet buffers, motor field and observer by
  // replaying the complete deterministic prefix in two independent instances.
  const a = runArm(scene, program, model, false);
  const b = runArm(scene, program, model, true);
  assert.deepEqual(a.checkpoint, b.checkpoint);
  return { ...scene, ...a.checkpoint, pursue: a.outcome, probe: b.outcome };
}

function score(rows, choose) {
  let progress = 0, effort = 0, walls = 0, probes = 0;
  for (const row of rows) {
    const action = choose(row);
    progress += row[action].progress;
    effort += row[action].effort;
    walls += Number(row[action].wall);
    probes += Number(action === 'probe');
  }
  return { progress: progress / rows.length, effort: effort / rows.length, walls, probes };
}

function table(rows, key) {
  const choices = {};
  for (const bin of new Set(rows.map(key))) {
    const group = rows.filter(row => key(row) === bin);
    const a = score(group, () => 'pursue'), b = score(group, () => 'probe');
    choices[bin] = b.walls <= a.walls && b.progress > a.progress ? 'probe' : 'pursue';
  }
  return choices;
}

export function bench() {
  const archive = new URL('./results/bolt-live-brain-2026-12-11.json.gz', import.meta.url);
  const compiled = JSON.parse(gunzipSync(readFileSync(archive))).compiled;
  const program = compiled.runs.find(run => run.name === 'live_socket').program;
  const rows = [], summaries = [];
  for (const seed of [11, 29, 47]) {
    const model = weights.find(m => m.seed === seed && m.recurrent && m.relief);
    const generate = fold => scenes(seed, fold).map(scene => pair(scene, program, model));
    const selection = generate('selection'), held = generate('held');
    rows.push(...selection, ...held);
    const baseKey = row => row.rangeBin;
    const bitKey = row => row.rangeBin + '/' + row.reliable;
    const base = table(selection, baseKey), withBit = table(selection, bitKey);
    const baseline = row => base[baseKey(row)] ?? 'pursue';
    const scores = {
      pursue: score(held, () => 'pursue'), probe: score(held, () => 'probe'),
      baseline: score(held, baseline),
      reference: score(held, row => withBit[bitKey(row)] ?? baseline(row))
    };
    const pass = [scores.pursue, scores.probe, scores.baseline].every(control =>
      scores.reference.progress > control.progress && scores.reference.walls <= control.walls);
    summaries.push({ seed, base, withBit, scores, pass });
  }
  return { advance: summaries.every(row => row.pass), summaries, rows };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const result = bench();
  if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify(result) + '\n', { flag: 'wx' });
  console.log(JSON.stringify({ advance: result.advance, summaries: result.summaries }, null, 2));
}
