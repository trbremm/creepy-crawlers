'use strict';
// Independent copies ask whether one additional flash would still fit.
// No imagined pulse enters an animal. See reader.template for why silence
// can be bundled into dt. Use --ticks to replay each intervening tick.
const assert = require('node:assert/strict');
const ticks = process.argv.includes('--ticks');
const interrogate = (make, gaps, age) => {
  const copy = make();
  let answer;
  for (const ms of [0, ...gaps, age]) {
    if (ticks) for (let q = 1; q < ms; q++) copy({pulse: false, dt: .001});
    answer = copy({pulse: true, dt: ticks ? .001 : ms / 1000});
  }
  return answer;
};
function ranges(values) {
  const spans = [];
  let start;
  for (let t = 1; t <= 321; t++) {
    if (values[t] >= .8) start ??= t;
    else if (start !== undefined) {
      spans.push(start + '-' + (t - 1));
      start = undefined;
    }
  }
  return spans.join(',');
}

const rows = [];
for (const seed of [1, 2, 3]) {
  const make = require('../fly/rhythm_handoff/school/s' + seed + '.cjs');
  for (const [S, L] of [[48, 113], [65, 135], [83, 158]]) {
    const dueS = [], dueL = [], fit = [], clash = [];
    for (let t = 1; t <= 320; t++) {
      dueS[t] = interrogate(make, [S,L,S,L], t);
      dueL[t] = interrogate(make, [L,S,L,S], t);
      if (48 <= t && t <= 83) { fit.push(dueS[t]); clash.push(dueL[t]); }
      if (113 <= t && t <= 158) { fit.push(dueL[t]); clash.push(dueS[t]); }
    }
    rows.push({seed, S, L, yesShort: ranges(dueS), yesLong: ranges(dueL),
      worstFit: Math.min(...fit), worstClash: Math.max(...clash), lateLong: dueL[320]});
    assert.equal(fit.length, 82);
  }
}
console.table(rows);
