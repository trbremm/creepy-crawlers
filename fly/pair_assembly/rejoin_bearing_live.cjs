const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const makeShelf = require('./rejoin.cjs');
const {makeBearingLead} = require('./rejoin_bearing.cjs');
const {run, DT} = require(path.join(process.argv[2], 'arena.cjs'));

function* worlds() {
  for (const [seed, yaw, offset, skew, gust] of [
    [1, 0.62, 1.12, 0.17, 0.44],
    [2, 1.68, 0.83, 0.24, 0.52],
    [3, 2.37, 1.28, 0.20, 0.48],
  ]) {
    for (const side of [-1, 1]) {
      const pose = {seed, side, yaw: side * yaw, angle: side * (yaw + offset), skew: side * skew};
      yield {...pose, kind: 'Separated start', gap: 0.207, kick: 0};
      yield {...pose, kind: 'Lateral gust', gap: 0.095, kick: side * gust};
    }
  }
}

function rejoinMetrics(scene, gaps) {
  const gust = scene.kick !== 0;
  const event = gust ? Math.round(1 / DT) : 0;
  const excursion = gust ? gaps.findIndex((gap, i) => i >= event && gap > 0.13) : -1;
  const first = Math.max(event, excursion);
  const origin = excursion >= 0 ? (excursion + 1) * DT : event * DT;
  const hold = Math.round(0.10 / DT);
  let inBand = 0;
  let rejoinTime = null;
  let overshoot = 0;
  for (let i = event; i < gaps.length; i++) {
    overshoot = Math.max(overshoot, 0.065 - gaps[i]);
    if (i < first || rejoinTime !== null) continue;
    inBand = gaps[i] >= 0.065 && gaps[i] <= 0.13 ? inBand + 1 : 0;
    if (inBand === hold) rejoinTime = (i - hold + 2) * DT - origin;
  }
  return {rejoinTime: rejoinTime ?? gaps.length * DT - origin, timeout: rejoinTime === null,
    origin, overshoot};
}

function fly(scene, makePilot) {
  const gaps = [];
  const row = run(makePilot, scene, gap => gaps.push(gap));
  assert.equal(gaps.length, Math.round(2.5 / DT));
  assert.equal(Math.min(...gaps), row.metrics.minimum);
  Object.assign(row.metrics, rejoinMetrics(scene, gaps));
  return row;
}

const byArm = {method: [], anticipated: []};
for (const scene of worlds()) {
  process.env.FLY_REJOIN_ARM = String(scene.seed);
  byArm.method.push(fly(scene, makeShelf));
  byArm.anticipated.push(fly(scene, () => makeShelf(makeBearingLead(2 * DT))));
}

fs.writeFileSync(process.argv[3], JSON.stringify(byArm), {flag: 'wx'});
