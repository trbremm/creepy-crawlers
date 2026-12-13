/* Replay check for the whole Frankenbolt (log 2026-12-13 19:01).
   node sphero/check_whole.cjs */
'use strict';
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path');
const {one, score} = require('./whole_frankenbolt.cjs');
const res = p => JSON.parse(fs.readFileSync(path.join(__dirname, 'results', p), 'utf8'));

// 1. With the ideal flash the new loop is the old animal: same pushes and positions as log 14:36.
const old = res('frankenbolt.json').trials.live, ideal = one({arm: 'ideal', d: 0, seed: 31001});
assert.equal(ideal.length, old.length);
ideal.forEach((r, i) => {
  assert.equal(r.pred, old[i].pred); assert.equal(r.beat, old[i].beat);
  assert(Math.abs(r.x - old[i].x) < 1e-10 && Math.abs(r.velocity - old[i].velocity) < 1e-10);
});
// 2. The saved table replays: first three worlds of the arms the claims rest on.
const saved = res('whole_frankenbolt.json');
for (const d of [0, .25]) for (const arm of ['deaf', 'naive', 'offsub']) {
  const row = saved.main.find(r => r.d === d && r.arm === arm);
  for (let i = 0; i < 3; i++) {
    const s = score(one({arm, d, seed: saved.seeds[0] + i}));
    assert.deepEqual({hits: s.hits, moved: s.moved, stray: s.stray, edits: s.edits}, row.perWorld[i], `${arm} d=${d} world ${i}`);
  }
}
// 3. The claims themselves, from the saved tables.
const cell = (t, d, arm) => t.main.find(r => r.d === d && r.arm === arm);
for (const t of [saved, res('whole_frankenbolt_confirm.json')]) for (const d of [0, .25]) {
  assert(cell(t, d, 'naive').onTime === 0, 'the naive animal never follows the change');
  assert(cell(t, d, 'naive').earOnPush >= .97 * cell(t, d, 'naive').lonePushes, 'it hears its own pushes');
  assert(cell(t, d, 'offsub').onTime >= 9 && cell(t, d, 'offsub').onTime <= cell(t, d, 'deaf').onTime);
}
for (const arm of ['blank', 'believe', 'subtract', 'soft', 'offbeat', 'blanksub'])
  for (const d of [0, .25]) assert(cell(saved, d, arm).onTime <= 2, arm + ' alone does not do it');
console.log('whole Frankenbolt: ideal loop matches the saved run on 133 ticks; 18 worlds replay; claims hold in both tables');
