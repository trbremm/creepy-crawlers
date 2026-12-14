#!/usr/bin/env node
'use strict';
// Replays the rolling tap ears (sphero/rollear.py) in docs/bolt/tapear.js against Python, and the claims of
// log 2026-12-13 (results entry) against the saved tables. node sphero/check-rollear.cjs
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const {one, score} = require('./whole_frankenbolt.cjs');
const {EARS} = require('./rollear_exam.cjs');
const Ear = globalThis.TapEar, res = p => JSON.parse(fs.readFileSync(path.join(__dirname, 'results', 'rollear', p), 'utf8'));

// 1. JS forward pass = Python, with the command and the place inputs.
const fx = res('replay-fixture.json');
let worst = 0, cases = 0;
for (const [name, runs] of Object.entries(fx.ears)) runs.forEach((run, k) => {
  const rec = fx.recordings[k % fx.recordings.length], {x, dt} = Ear.ownUnits(rec.rows);
  const step = Ear.stream(EARS[name], run.dirs), p = x.map((v, i) => step(v, dt[i], null, rec.rows[i].cmd));
  assert.equal(p.length, run.p.length);
  p.forEach((v, i) => { worst = Math.max(worst, Math.abs(v - run.p[i])); });
  cases++;
});
assert(worst < 1e-4, 'JS rolling ear differs from Python by ' + worst);

// 2. The saved whole-animal table replays: first three fresh worlds of the rows the claims rest on.
const saved = res('whole.json'), cell = (f) => saved.cells.find(f);
const bar = (ear, d, across, first = 41001, how = 'plain') => cell(r => r.part === 'bar' && r.ear === ear && r.d === d && r.across === across && r.first_seed === first && r.how === how);
for (const [ear, across] of [['frozen', 'push'], ['across_copy11', 'push']]) {
  const n = [0, 1, 2].filter(i => score(one({arm: 'naive', d: 0, seed: 41001 + i, across, weights: EARS[ear]})).onTime).length;
  assert(n <= bar(ear, 0, across).onTime, 'replayed worlds exceed the saved count');
}
// 3. The claims, from the saved table.
for (const first of [31001, 41001]) {
  for (const d of [0, .25]) for (const ear of ['frozen', 'range', 'across_copy11', 'across_copy29', 'across_copy47'])
    assert(bar(ear, d, 'off', first).onTime === 0, 'without listening across, no ear follows the change');
  assert(bar('frozen', 0, 'push', first).onTime >= 14, 'the frozen ear follows once it listens across its own push');
  for (const s of [11, 29, 47]) assert(bar('across_copy' + s, 0, 'push', first).onTime >= 16, 'the bar at level 0, every seed');
}
console.log(`rolling ear: ${cases} replays, max |JS - Python| = ${worst.toExponential(2)}; saved claims hold on reference and fresh worlds`);
