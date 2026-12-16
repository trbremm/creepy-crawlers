'use strict';
// When does the gated cue point at B after the handoff? And how long does an inherited
// register keep the gate open on a grouped rhythm? Reads paths sampled every 20 ms.
// node gate.cjs -> gate.json (refuses to overwrite)
const fs = require('fs');
const {fly} = require('./world.cjs');
const {worlds} = JSON.parse(fs.readFileSync('results.json', 'utf8'));
function gapsFor(w, grouped) {
  let after = -1;
  return (k, t) => { let long; if (grouped && t >= w.handoff) { if (after < 0) after = k; long = ((k - after) >> 1) % 2 === 1; } else long = k % 2 === 1;
    return (long ? w.long : w.short) + w.jitter[k % 80]; };
}
const rows = [];
for (let wi = 0; wi < worlds.length; wi++) for (const reader of [1, 2, 3]) {
  const w = worlds[wi], r = {world: wi, reader};
  for (const [arm, extra] of [['plain', {}], ['reset', {reset: w.handoff}], ['grouped', {grouped: true}]]) {
    const o = fly({reader, body: 1, lamps: [w.A, w.B], start: w.start, first: w.first, gaps: gapsFor(w, extra.grouped),
      plan: t => t < w.handoff ? 0 : 1, reset: extra.reset});
    const after = o.path.filter(p => p[0] >= w.handoff);
    // dip: first sample after handoff where the gate is shut (cue < .1), and when it reopens
    const firstShut = after.find(p => p[4] < .1), reopen = firstShut && after.find(p => p[0] > firstShut[0] && p[4] >= .1);
    const lastOpen = [...after].reverse().find(p => p[4] >= .1);
    r[arm] = {shut: firstShut ? firstShut[0] - w.handoff : null, reopen: reopen ? reopen[0] - w.handoff : null,
      lastOpen: lastOpen ? lastOpen[0] - w.handoff : null, end: o.end || 'none'};
  }
  rows.push(r);
}
if (fs.existsSync('gate.json')) throw new Error('refusing to overwrite gate.json');
fs.writeFileSync('gate.json', JSON.stringify(rows));
const med = a => { const b = a.filter(x => x != null).sort((x, y) => x - y); return b.length ? `${b[b.length >> 1]} (n ${b.length}, ${b[0]}..${b[b.length - 1]})` : 'none'; };
console.log('plain:   gate shut after handoff', med(rows.map(r => r.plain.shut)), ' reopen', med(rows.map(r => r.plain.reopen)));
console.log('reset:   gate shut after handoff', med(rows.map(r => r.reset.shut)), ' reopen', med(rows.map(r => r.reset.reopen)));
console.log('grouped: gate last open after handoff', med(rows.map(r => r.grouped.lastOpen)));
