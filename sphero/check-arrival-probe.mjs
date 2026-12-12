/** Straight-line active sensing. All command powers and velocities are signed. */
import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import plant from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';

const { RollingBall, floors, dt } = plant;
const names = ['nominal', 'slick'];
const followPowers = [-160, -80, 0, 80, 160];
const stroke = 6, follow = 24;
const startX = 0.45;

function random(seed) {
  let state = seed;
  return () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return (state + 0.5) / 2 ** 32;
  };
}

function routes(seed, fold) {
  const rand = random(seed * 100003 + (fold === 'selection' ? 1000 : 80000));
  return Array.from({ length: 48 }, (_, id) => {
    const fork = 20 + Math.floor(16 * rand());
    return { seed, fold, id, fork, transition: fork - 2 - Math.floor(10 * rand()),
      approach: 14 + Math.round(130 * rand()), goal: startX + 0.10 + 0.52 * rand(),
      gripScale: 0.9 + 0.2 * rand(), noiseSeed: Math.floor(rand() * 2 ** 31),
      outage: id % 4 === 0 };
  });
}

function body() {
  const b = new RollingBall();
  b.th = 0;
  b.pos = [startX, 0.75];
  return b;
}

function advance(b, power) { b.step(power, power); }
function weighted(pair, p) { return p * pair[0] + (1 - p) * pair[1]; }

// Each candidate predicts packet values at ACQUISITION time from issued commands.
// Unknown model error is allowed for in the residual scales. Score the equal-prior
// hypotheses with the same diagonal Gaussian reference at every delivered sample.
function motionPort() {
  const candidates = names.map(() => ({ ball: body(), trace: [], previous: 0 }));
  let logOdds = 0;
  return {
    candidates,
    read(tick, packets) {
      for (const c of candidates) {
        const velocity = c.ball.velocity[0];
        c.trace[tick] = { accel: (velocity - c.previous) / dt, shell: c.ball.rim[0] };
        c.previous = velocity;
      }
      for (const packet of packets) {
        const { sensor, values } = packet;
        if (sensor !== 'encoder' && sensor !== 'accelerometer') continue;
        const shell = sensor === 'encoder';
        const value = shell ? values.y / 100 : values.y * 9.80665;
        const errors = candidates.map(c => {
          const prediction = c.trace[packet.tick];
          return (value - (shell ? prediction.shell : prediction.accel)) / (shell ? 0.025 : 0.35);
        });
        logOdds += (errors[1] ** 2 - errors[0] ** 2) / 2;
      }
      return 1 / (1 + Math.exp(-Math.max(-40, Math.min(40, logOdds))));
    }
  };
}

function arrivalDecision(port, queue, p, goal) {
  const forecasts = port.candidates.map(c => {
    const b = c.ball.copy();
    for (const pending of queue) advance(b, pending);
    return b;
  });
  const ends = followPowers.map(power => forecasts.map(b => {
    const trial = b.copy();
    for (let t = 0; t < follow; t++) advance(trial, power);
    return Math.abs(trial.pos[0] - goal);
  }));
  const losses = ends.map(pair => weighted(pair, p));
  return { p, velocity: weighted(forecasts.map(b => b.velocity[0]), p),
    separation: Math.abs(forecasts[0].velocity[0] - forecasts[1].velocity[0]),
    power: followPowers[losses.indexOf(Math.min(...losses))] };
}

function arm(route, floor, delay, mode) {
  const { fork, transition, goal, approach } = route;
  const ball = body(), port = motionPort();
  const rig = new sensors.SensorRig({ noisy: true, seed: route.noiseSeed });
  const queue = Array(delay).fill(0);
  const issue = fork + delay + 2 * stroke + 3;
  const arrival = issue + delay;
  let prior, range, decision, arrivalVelocity, startEffort, lastPacket = -1;
  for (let tick = 0; tick < arrival + follow; tick++) {
    if (tick === transition) {
      ball.floor = { ...floors[floor], grip: floors[floor].grip * route.gripScale };
      port.candidates.forEach((c, i) => { c.ball.floor = floors[names[i]]; });
    }
    const packets = rig.capture(ball).filter(packet =>
      !(route.outage && packet.sensor === 'encoder' && packet.tick >= fork && packet.tick < issue));
    const p = port.read(tick, packets);
    if (tick === fork) {
      prior = p;
      range = Math.abs(goal - weighted(port.candidates.map(c => c.ball.pos[0]), p));
      startEffort = ball.effort;
    }
    if (tick === issue) {
      decision = arrivalDecision(port, queue, mode === 'blind' ? prior : p, goal);
      lastPacket = Math.max(...packets.filter(x => ['encoder','accelerometer'].includes(x.sensor)).map(x => x.tick));
      assert.ok(lastPacket <= issue);
    }
    if (tick === arrival) arrivalVelocity = ball.velocity[0];
    let command = approach;
    if (tick >= issue) command = decision.power;
    else if (mode !== 'hold' && tick >= fork && tick < fork + 2 * stroke) {
      command = tick < fork + stroke ? -160 : 160;
    }
    queue.push(command);
    const applied = queue.shift();
    advance(ball, applied);
    for (const c of port.candidates) advance(c.ball, applied);
  }
  return { prior, range, issue, arrival, lastPacket, ...decision, arrivalVelocity,
    speedError: Math.abs(decision.velocity - arrivalVelocity), correct: (decision.p >= 0.5) === (floor === 'nominal'),
    endpointError: Math.abs(ball.pos[0] - goal), effort: ball.effort - startEffort, wall: ball.hitWall };
}

function paired(route, floor, delay) {
  const hold = arm(route, floor, delay, 'hold'), probe = arm(route, floor, delay, 'probe');
  const blind = arm(route, floor, delay, 'blind');
  assert.equal(hold.prior, probe.prior);
  assert.equal(hold.range, probe.range);
  assert.equal(probe.arrivalVelocity, blind.arrivalVelocity);
  assert.equal(probe.separation, blind.separation);
  return { ...route, floor, delay, near: hold.range < 0.25,
    confident: Math.max(hold.prior, 1 - hold.prior) >= 0.8, hold, probe, blind };
}

function score(rows, choose) {
  let speedError = 0, endpointError = 0, correct = 0, effort = 0, walls = 0, probes = 0;
  for (const r of rows) {
    const action = choose(r), result = r[action];
    speedError += result.speedError; endpointError += result.endpointError;
    correct += Number(result.correct); effort += result.effort; walls += Number(result.wall);
    probes += Number(action !== 'hold');
  }
  const n = rows.length;
  return { n, speedError: speedError/n, endpointError: endpointError/n, correct: correct/n,
    effort: effort/n, walls, probes };
}

function fit(rows, key) {
  const table = {};
  for (const k of new Set(rows.map(key))) {
    const group = rows.filter(r => key(r) === k);
    const hold = score(group, () => 'hold'), probe = score(group, () => 'probe');
    table[k] = probe.walls <= hold.walls && probe.endpointError < hold.endpointError ? 'probe' : 'hold';
  }
  return table;
}

function shuffled(rows, seed) {
  const rng = random(6701 + seed), bits = new Map();
  for (const near of [false,true]) for (const delay of [2,6]) {
    const group = rows.filter(r => r.near === near && r.delay === delay);
    const labels = group.map(r => r.confident);
    for (let i = labels.length - 1; i > 0; i--) {
      const j = Math.floor(rng() * (i+1));
      [labels[i], labels[j]] = [labels[j], labels[i]];
    }
    group.forEach((r, i) => bits.set(r, labels[i]));
  }
  return bits;
}

export function bench() {
  const rows = [], summaries = [];
  for (const seed of [11,29,47]) {
    const generate = fold => routes(seed, fold).flatMap(route =>
      names.flatMap(floor => [2,6].map(delay => paired(route, floor, delay))));
    const selection = generate('selection'), held = generate('held');
    rows.push(...selection, ...held);
    const key = (r, bit) => r.near + '/' + bit;
    const base = fit(selection, r => String(r.near)), split = fit(selection, r => key(r,r.confident));
    const baseline = r => base[r.near] ?? 'hold';
    const choose = (r, bit) => split[key(r,bit)] ?? baseline(r);
    const mixed = shuffled(held, seed);
    const scores = Object.fromEntries(['hold','probe','blind'].map(a => [a, score(held, () => a)]));
    scores.range = score(held, baseline);
    scores.local = score(held, r => choose(r,r.confident));
    scores.shuffled = score(held, r => choose(r,mixed.get(r)));
    const diagnosis = ['hold','blind'].every(a => scores.probe.speedError < scores[a].speedError);
    const decision = ['hold','probe','range','shuffled'].every(a =>
      scores.local.endpointError < scores[a].endpointError && scores.local.walls <= scores[a].walls);
    summaries.push({ seed, base, split, scores, diagnosis, decision });
  }
  return { summaries, rows };
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const result = bench();
  if (process.argv[2]) writeFileSync(process.argv[2], JSON.stringify(result) + '\n', { flag:'wx' });
  console.log(JSON.stringify(result.summaries, null, 2));
}
