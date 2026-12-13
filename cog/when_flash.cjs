'use strict';
// Can an omitted flash distinguish phases as well as a real flash?
// The same number of flashes, the same elapsed time, the same darkness.
// Both readers see rising edges only, one call per millisecond.
const assert = require('node:assert/strict');

function pairing(make, short, long, probe) {
  const a = make(), b = make(), cycle = short + long;
  const dt = 0.001;
  const trace = [];
  for (let t = -2 * cycle; t <= 320; t++) {
    const phase = (t + 2 * cycle) % cycle;
    const pulse = gap => t <= 0 ? phase === 0 || phase === gap : t === probe;
    const dueShort = a({pulse: pulse(short), dt});
    const dueLong  = b({pulse: pulse(long), dt});
    if (t >= 0) trace.push([dueShort, dueLong]);
  }
  return trace;
}

const rows = [];
for (const seed of [1, 2, 3]) {
  const make = require('../fly/rhythm_handoff/school/s' + seed + '.cjs');
  for (const [S, L] of [[48, 113], [65, 135], [83, 158]]) {
    const dark = pairing(make, S, L, null);
    const flashed = pairing(make, S, L, L);
    const maxDiff = Math.max(...dark.map(([a, b]) => Math.abs(a - b)));
    const quiet = dark.findIndex(([a]) => a <= .2);
    const [afterShortDue, afterLongDue] = flashed[L];
    rows.push({seed, S, L, maxDiff, at95: dark[95][0], quiet, afterShortDue, afterLongDue});
    assert.deepEqual(flashed.slice(0, L), dark.slice(0, L));
    assert.equal(maxDiff, 0);
    assert.ok(quiet > 95 && quiet <= 320);
    assert.ok(afterShortDue < .2 && afterLongDue > .8);
    if (process.argv.includes('--show') && S === 65 && seed === 1) {
      console.log('Seed 1. Flash at age 135 only in the last two columns.');
      console.table([0, S, 95, L, quiet, 320].map(age => ({
        age, darkDueS: dark[age][0], darkDueL: dark[age][1],
        flashDueS: flashed[age][0], flashDueL: flashed[age][1],
      })));
    }
  }
}
console.table(rows);
