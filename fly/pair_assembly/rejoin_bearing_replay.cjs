const assert = require('node:assert/strict');
const {HORIZON_MS, HISTORY_MS, angleBetween, makeBearingLead} = require('./rejoin_bearing.cjs');
const makeMethod = require('./method.cjs');

const mean = values => values.reduce((sum, value) => sum + value, 0) / values.length;
const degrees = radians => radians * 180 / Math.PI;
const dt = 0.001;

function* tracks() {
  for (const seed of [4101, 4102, 4103]) {
    // Fixed world seeds parameterize the scripted position and yaw histories.
    const i = seed - 4101;
    for (const kind of ['crossing', 'receding', 'stable']) {
      const {x, y, vx, vy} = {
        crossing: {x: 0.16 + 0.03 * i, y: -0.07 - 0.008 * i, vx: 0, vy: 0.51 + 0.09 * i},
        receding: {x: 0.13 + 0.02 * i, y: 0.045 + 0.01 * i, vx: 0.32 + 0.08 * i, vy: 0.40 + 0.08 * i},
        stable: {x: 0.18 + 0.02 * i, y: -0.035 - 0.012 * i, vx: 0, vy: 0},
      }[kind];
      for (const side of [-1, 1]) {
        yield {seed, kind, side, x, y: side * y, vx, vy: side * vy,
          yaw: side * (0.45 + 1.15 * i), yawRate: side * (1.3 + 0.55 * i)};
      }
    }
  }
}

function observe(track, tick) {
  const t = tick * dt;
  const x = track.x + track.vx * t, y = track.y + track.vy * t;
  const yaw = track.yaw + track.yawRate * t;
  const c = Math.cos(yaw), s = Math.sin(yaw);
  return {relative: [c * x + s * y, -s * x + c * y], yaw, dt};
}

function score(track) {
  const lead = makeBearingLead(dt);
  const present = [], anticipated = [];
  let maxRangeError = 0, maxDirectionChange = 0;
  const first = HISTORY_MS + 1, last = 250;
  const observations = Array.from({length: last + HORIZON_MS + 1}, (_, tick) => observe(track, tick));
  const worldBearing = ([x, y], yaw) => yaw + Math.atan2(y, x);
  for (let tick = 0; tick <= last; tick++) {
    const input = observations[tick];
    const direction = lead(input.relative, input);
    const currentAngle = worldBearing(input.relative, input.yaw);
    const leadAngle = worldBearing(direction, input.yaw);
    maxDirectionChange = Math.max(maxDirectionChange, degrees(Math.abs(angleBetween(currentAngle, leadAngle))));
    maxRangeError = Math.max(maxRangeError, Math.abs(Math.hypot(...direction) - Math.hypot(...input.relative)));
    if (tick < first) {
      assert.deepEqual(direction, input.relative, 'lead before the prior observations are available');
      continue;
    }
    const future = observations[tick + HORIZON_MS];
    const target = worldBearing(future.relative, future.yaw);
    present.push(degrees(Math.abs(angleBetween(currentAngle, target))));
    anticipated.push(degrees(Math.abs(angleBetween(leadAngle, target))));
  }
  return {track, samples: present.length, presentMae: mean(present), anticipatedMae: mean(anticipated),
    maxRangeError, maxDirectionChange};
}

function checkAttractionJoin() {
  const turn = ([x, y]) => [-y, x];
  const sense = x => ({relative: [x, 0], peerHeading: [0.8, 0.6], height: 0.20, dt});
  const gap = 0.19;
  const presentGaps = [], anticipatedGaps = [];
  const active = makeMethod(range => (presentGaps.push(range), 0.3));
  const shifted = makeMethod(range => (anticipatedGaps.push(range), 0.3), turn);
  const passive = makeMethod(() => 0);
  const close = (actual, expected) => assert.ok(Math.abs(actual - expected) < 1e-12);
  // Exercise an unclamped drive, negative damping and both saturated directions.
  for (const x of [gap, gap - 0.005, gap + 0.05, 0.04, gap]) {
    const input = sense(x);
    const base = active(input), lead = shifted(input), quiet = passive(input);
    close(lead[0], quiet[0]);
    close(lead[1] - quiet[1], base[0] - quiet[0]);
    close(lead[2], base[2]);
  }
  assert.deepEqual(presentGaps, anticipatedGaps);
}

checkAttractionJoin();
const rows = Array.from(tracks(), score);
const stats = subset => {
  const presentMae = mean(subset.map(row => row.presentMae));
  const anticipatedMae = mean(subset.map(row => row.anticipatedMae));
  return {presentMae, anticipatedMae, gain: 1 - anticipatedMae / presentMae};
};
const moving = rows.filter(row => row.track.kind !== 'stable');
const stable = rows.filter(row => row.track.kind === 'stable');
const summary = Object.fromEntries(['crossing', 'receding'].map(kind =>
  [kind, stats(moving.filter(row => row.track.kind === kind))]));
summary.moving = stats(moving);
summary.maxStableError = Math.max(...stable.flatMap(row => [row.presentMae, row.anticipatedMae, row.maxDirectionChange]));
summary.maxMirrorError = Math.max(...rows.filter(row => row.track.side === -1).flatMap(row => {
  const twin = rows.find(other => other.track.seed === row.track.seed && other.track.kind === row.track.kind &&
    other.track.side === 1);
  return ['presentMae', 'anticipatedMae', 'maxDirectionChange'].map(key => Math.abs(row[key] - twin[key]));
}));
summary.maxRangeError = Math.max(...rows.map(row => row.maxRangeError));
summary.passed = summary.moving.gain >= 0.25 && summary.crossing.gain >= 0.15 && summary.receding.gain >= 0.15 &&
  moving.every(row => row.anticipatedMae <= row.presentMae) && summary.maxStableError <= 0.01 &&
  summary.maxMirrorError <= 0.01 && summary.maxRangeError < 1e-12;
console.log(JSON.stringify({horizonMs: HORIZON_MS, historyMs: HISTORY_MS, summary, rows}));
