#!/usr/bin/env node
'use strict';
// Replays the frozen tap ears in docs/bolt/tapear.js against Python (sphero/results/tapear/replay-fixture.json).
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const TapEar = require('../docs/bolt/tapear.js');
const W = require('../docs/bolt/tapear-weights.js');
const fx = JSON.parse(fs.readFileSync(path.join(__dirname, 'results/tapear/replay-fixture.json'), 'utf8'));
let worst = 0, cases = 0;
for (const [name, runs] of Object.entries(fx.ears)) {
  let k = 0;
  for (const run of runs) {
    const rec = fx.recordings[k++ % fx.recordings.length];
    const {x, dt} = TapEar.ownUnits(rec.rows);
    const p = TapEar.hear(W[name], x, dt, run.dirs);
    assert.equal(p.length, run.p.length);
    p.forEach((v, i) => { worst = Math.max(worst, Math.abs(v - run.p[i])); });
    cases++;
  }
}
assert(worst < 1e-4, 'JS ear differs from Python by ' + worst);
// The browser twin draws worlds of every class and level, and the goal rule reads pulse gaps.
for (const kind of TapEar.CLASSES) for (const d of [0, 1]) {
  const rec = TapEar.record(kind, d, 7);
  assert(rec.rows.length > 30 && rec.rows.every((r, i) => !i || r.t > rec.rows[i - 1].t));
}
assert.equal(TapEar.rhythm([1, 1.3]), 'follow');
assert.equal(TapEar.rhythm([1, 1.8]), 'stop');
assert.equal(TapEar.rhythm([1]), 'listen');
console.log(`tap ear replay: ${cases} runs, max |JS - Python| = ${worst.toExponential(2)}`);
