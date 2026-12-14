/* Replay check for round two of the whole Frankenbolt (log 2026-12-13 22:33).
   node sphero/check_whole_words.cjs */
'use strict';
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
// Run the archived clock in a separate process so neither global leaks into the other.
const historical = process.env.CC_WHOLE_WORDS_CLOCK === '20261213';
if (!historical) require('node:child_process').execFileSync(process.execPath, [__filename], {
  env: {...process.env, CC_WHOLE_WORDS_CLOCK:'20261213'}, stdio:'inherit'
});
// Same seeds and sensor arms after 7e1b018d moved an occupied detector.
// Columns are obeyed, wrong, requests, forecast and beats.
const aligned = {
  supplied:[[8,0,8,35,44],[8,0,8,33,44]],
  stream:[[8,0,8,35,44],[6,0,8,31,44]],
  plain:[[8,0,8,26,44],[2,0,8,21,44]]
};
const {live} = require('./whole_words.cjs');
const saved = JSON.parse(fs.readFileSync(path.join(__dirname, 'results', 'whole_words.json'), 'utf8'));
// 1. Two worlds of the claims' arms replay.
for (const arm of ['supplied', 'stream', 'plain']) {
  const row = saved.B.rows.find(r => r.d === 0 && r.arm === arm);
  for (let i = 0; i < 2; i++) {
    const x = live(saved.B.seeds[0] + i, 0, arm);
    assert.deepEqual([x.obeyed, x.wrong, x.requests, x.forecast, x.beats], historical ? row.perWorld[i] : aligned[arm][i], `${arm} world ${i}`);
  }
}
// 2. The claims, from the saved tables.
const A = (d, label) => saved.A.rows.find(r => r.d === d && r.label === label), B = (d, arm) => saved.B.rows.find(r => r.d === d && r.arm === arm);
for (const e of ['11', '29', '47']) {
  assert(A(0, 'across, rolling ear ' + e).onTime >= 16 && A(0, 'across, rolling ear ' + e).onTime > A(0, 'three hand pieces, frozen ear').onTime);
  assert(A(.25, 'across, rolling ear ' + e).onTime > A(.25, 'across, frozen ear').onTime);
}
assert.equal(A(0, 'plain, frozen ear').onTime, 0);
for (const d of [0, .25]) {
  assert.equal(B(d, 'supplied').wrong, 0);
  assert(B(d, 'stream').obeyed / B(d, 'stream').requests > .65 && B(d, 'stream').wrong / B(d, 'stream').requests < .05);
  assert(Math.abs(B(d, 'stream').obeyed - B(d, 'numb').obeyed) <= 3, 'own pushes no longer cost words');
  assert(B(d, 'plain').obeyed < B(d, 'stream').obeyed / 2, 'without the across step the words go too');
  assert(B(d, 'stream2').obeyed < B(d, 'stream').obeyed);
}
console.log(historical ? '2026-12-13' : 'aligned clock', 'whole Frankenbolt, round two: 6 lives replay; claims hold in the saved tables');
