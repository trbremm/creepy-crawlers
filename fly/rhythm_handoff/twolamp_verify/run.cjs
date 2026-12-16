'use strict';
// Fresh-world verification of the two-lamp handoff lead (log 2026-12-16 22:18 has the predictions).
// node run.cjs  -> results.json (refuses to overwrite)
const fs = require('fs');
const {fly} = require('./world.cjs');
let s = 20261216 >>> 0;   // mulberry32, seed never used by this line
const rnd = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const U = (a, b) => a + (b - a) * rnd();
const worlds = Array.from({length: 12}, () => {
  const w = {A: [U(.09, .14), U(.12, .21), .2], B: [U(.09, .14), -U(.12, .21), .2],
    start: [U(-.12, -.09), U(-.02, .02), .2], short: Math.round(U(50, 80)), long: Math.round(U(117, 155)),
    first: Math.round(U(15, 60)), handoff: Math.round(U(450, 1000))};
  w.jitter = Array.from({length: 80}, () => Math.round(U(-4, 4)));
  return w;
});
for (const w of worlds) for (const k in w) if (Array.isArray(w[k]) && k !== 'jitter') w[k] = w[k].map(x => +x.toFixed(4));
function gapsFor(w, grouped) {
  let after = -1;
  return (k, t) => {
    let long;
    if (grouped && t >= w.handoff) { if (after < 0) after = k; long = ((k - after) >> 1) % 2 === 1; }
    else long = k % 2 === 1;
    return (long ? w.long : w.short) + w.jitter[k % 80];
  };
}
const arms = {
  A_alone:      w => ({plan: () => 0}),
  B_alone:      w => ({plan: () => 1}),
  handoff_AB:   w => ({plan: t => t < w.handoff ? 0 : 1}),
  mirror_BA:    w => ({plan: t => t < w.handoff ? 1 : 0}),
  reset_AB:     w => ({plan: t => t < w.handoff ? 0 : 1, reset: w.handoff}),
  grouped_AB:   w => ({plan: t => t < w.handoff ? 0 : 1, grouped: true}),
  dark_after_A: w => ({plan: t => t < w.handoff ? 0 : -1}),
  dark:         w => ({plan: () => -1}),
  open_grouped: w => ({plan: t => t < w.handoff ? 0 : 1, grouped: true, gateOpen: true}),
};
const rows = [];
for (const [arm, mk] of Object.entries(arms)) for (let wi = 0; wi < worlds.length; wi++)
  for (const reader of [1, 2, 3]) for (const body of [1, 2, 3]) {
    const w = worlds[wi], a = mk(w);
    const o = fly({reader, body, lamps: [w.A, w.B], start: w.start, first: w.first,
      gaps: gapsFor(w, a.grouped), plan: a.plan, reset: a.reset, gateOpen: a.gateOpen});
    rows.push({arm, world: wi, reader, body, end: o.end || 'none', ms: o.ms,
      after: o.end ? o.ms - w.handoff : null, drift: +o.drift.toFixed(4), minD: o.minD.map(x => +x.toFixed(4))});
  }
const out = 'results.json';
if (fs.existsSync(out)) throw new Error('refusing to overwrite ' + out);
fs.writeFileSync(out, JSON.stringify({seed: 20261216, worlds, rows}, null, 0));
console.log('wrote', rows.length, 'flights');
