#!/usr/bin/env node
'use strict';
// Codex's frozen fly rhythm readers (rhythm_s1-3) as the rhythm stage of the BOLT tap ear.
// node sphero/tapear-rhythm.cjs PULSES.json OUT.json   (PULSES from python sphero/tapear_pulses.py)
const fs = require('node:fs');
const make = require('../docs/volume/rhythm.js');
const [input, output] = process.argv.slice(2);
const data = JSON.parse(fs.readFileSync(input, 'utf8'));
const SCALE = 5;  // the clock division used in the transfer claim (log 2026-12-12 22:10)
function readerGoal(p, pulses, t0) {
  const tick = make(p);
  let prev = t0, out = {short: 0, long: 0};
  for (const t of pulses) { out = tick({pulse: true, dt: (t - prev) / SCALE}); prev = t; }
  return out.short >= .8 && out.long <= .2 ? 'follow' : out.long >= .8 && out.short <= .2 ? 'stop' : 'listen';
}
function ruleGoal(pulses) {
  let goal = 'listen', prev = null;
  for (const p of pulses) {
    const gap = prev === null ? Infinity : p - prev;
    const cmd = gap >= .18 - 1e-9 && gap <= .46 + 1e-9 ? 'follow' : gap >= .65 - 1e-9 && gap <= 1.1 + 1e-9 ? 'stop' : null;
    if (cmd) { goal = cmd; prev = null; } else prev = p;
  }
  return goal;
}
const result = {scale: SCALE, levels: data.levels, rows: []};
for (const [source, byLevel] of Object.entries(data.sources)) {
  for (const level of data.levels) {
    const recs = data.recs[level], pulses = byLevel[level];
    const stages = {R: ps => ruleGoal(ps)};
    for (const s of [1, 2, 3]) { const p = require(`../fly/rhythm_school/rhythm_s${s}.json`); stages['reader_s' + s] = (ps, t0) => readerGoal(p, ps, t0); }
    for (const [stage, fn] of Object.entries(stages)) {
      const per = {};
      recs.forEach((r, i) => { (per[r.kind] ||= []).push(fn(pulses[i], r.t0) === r.goal); });
      const frac = k => per[k].filter(Boolean).length / per[k].length;
      const row = {source, level, stage, quick: frac('quick'), spaced: frac('spaced'),
        listen: ['quiet', 'single', 'step', 'hum'].reduce((a, k) => a + frac(k), 0) / 4};
      result.rows.push(row);
    }
  }
}
for (const r of result.rows) if (r.source === 'truth' || r.stage === 'R' || r.stage === 'reader_s1')
  console.log(r.source.padEnd(9), r.level.padEnd(5), r.stage.padEnd(10), 'quick', r.quick.toFixed(2), 'spaced', r.spaced.toFixed(2), 'listen', r.listen.toFixed(2));
fs.writeFileSync(output, JSON.stringify(result, null, 1), {flag: 'wx'});
