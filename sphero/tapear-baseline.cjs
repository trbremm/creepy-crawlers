#!/usr/bin/env node
'use strict';
// The current tap detector (docs/bolt/taps.js analyze, unchanged) on the tap-ear exam recordings.
// python sphero/tapear.py dump EXAM.json ; node sphero/tapear-baseline.cjs EXAM.json OUT.json
const fs = require('node:fs');
const {analyze} = require('../docs/bolt/taps.js');
const [input, output] = process.argv.slice(2);
const data = JSON.parse(fs.readFileSync(input, 'utf8'));
const result = {};
for (const [level, recs] of Object.entries(data)) {
  const per = {};
  let right = 0;
  for (const rec of recs) {
    const {goal} = analyze(rec.rows);
    const ok = Number(goal === rec.goal);
    right += ok;
    per[rec.kind] = (per[rec.kind] || 0) + ok / recs.filter(r => r.kind === rec.kind).length;
  }
  result[level] = {acc: right / recs.length, per_class: per};
  console.log(level, (right / recs.length).toFixed(3), JSON.stringify(per));
}
fs.writeFileSync(output, JSON.stringify(result, null, 1), {flag: 'wx'});
