/* Whole Frankenbolt: knocks -> sensor -> frozen ear -> ring -> pushes that
   shake the sensor. Usage: node sphero/whole_frankenbolt.cjs OUT.json [worlds] [first seed] [confirm]
   `confirm` runs only ideal, deaf, naive and offsub (default and fresh beats).
   Refuses to overwrite OUT.json. */
'use strict';
const fs = require('node:fs'), path = require('node:path');
const docs = path.join(__dirname, '..', 'docs');
globalThis.TapEar = require(path.join(docs, 'bolt', 'tapear.js'));
require(path.join(docs, 'bolt', 'tapear-weights.js'));
require(path.join(docs, 'frankenbolt', 'parts.js'));
// The round-two evidence predates the occupied-detector repair.
if (process.env.CC_WHOLE_WORDS_CLOCK === '20261213') require('./results/whole_words_clock_20261213.cjs');
else require(path.join(docs, 'frankenbolt', 'live.js'));
require(path.join(docs, 'frankenbolt', 'whole.js'));
const {Whole, Lamp, ARMS} = globalThis.FrankenWhole, weights = globalThis.TapEarWeights.hard;
const TICKS = 133;

function one(opts) {
  const w = new Whole({weights, ...opts}), lamp = new Lamp(), rows = [], plan = opts.schedule;
  const knocks = plan && new Set(plan.knocks);
  for (let t = 0; t < (plan ? plan.ticks : TICKS); t++) {
    const r = w.tick(plan ? knocks.has(t) : lamp.sample(t)); delete r.trace; rows.push(r);
  }
  return rows;
}
// A fresh beat: three stretches of five knocks, intervals from 8, 12, 16, never the same twice running.
function schedule(seed) {
  const R = globalThis.TapEar.rng(seed + 77000), knocks = [0], ends = [];
  let last = 0;
  for (let s = 0; s < 3; s++) {
    let n; do n = [8, 12, 16][Math.floor(R.uniform(0, 3))]; while (n === last);
    last = n;
    for (let k = 0; k < 5; k++) knocks.push(knocks.at(-1) + n);
    ends.push([knocks.at(-1), n]);
  }
  return {knocks, ends, ticks: knocks.at(-1) + 1};
}
// Plug-in mutual information in bits between two binary lists.
function info(pairs) {
  const n = pairs.length, c = [[0, 0], [0, 0]];
  for (const [a, b] of pairs) c[+a][+b]++;
  let I = 0;
  for (const a of [0, 1]) for (const b of [0, 1]) {
    const p = c[a][b] / n, pa = (c[a][0] + c[a][1]) / n, pb = (c[0][b] + c[1][b]) / n;
    if (p) I += p * Math.log2(p / pa / pb);
  }
  return I;
}
function score(rows) {
  const at = f => rows.filter(f).map(r => r.t), K = new Set(at(r => r.beat)), P = new Set(at(r => r.pred)), M = new Set(at(r => r.push));
  const near = (S, t) => S.has(t - 1) || S.has(t) || S.has(t + 1);
  const edits = rows.filter(r => r.edit).map(r => [r.t, 2 * r.edit.to]);
  return {hits: [...K].filter(t => P.has(t)).length, near: [...K].filter(t => near(P, t)).length,
    extra: [...P].filter(t => !K.has(t)).length, pushes: P.size, edits,
    moved: [...K].filter(t => M.has(t) || M.has(t + 1)).length, stray: [...M].filter(t => !K.has(t) && !K.has(t - 1)).length,
    onTime: edits.length === 2 && Math.abs(edits[0][0] - 49) <= 13 && edits[0][1] === 12 && Math.abs(edits[1][0] - 101) <= 13 && edits[1][1] === 8,
    heardKnocks: rows.filter((r, i) => r.beat && (r.ear || rows[i + 1]?.ear)).length,
    earOnPush: rows.filter((r, i) => r.push && !r.beat && !rows[i + 1]?.beat && !rows[i - 1]?.beat && (r.ear || rows[i + 1]?.ear)).length,
    lonePushes: rows.filter((r, i) => r.push && !r.beat && !rows[i + 1]?.beat && !rows[i - 1]?.beat).length,
    falseQuiet: rows.filter((r, i) => r.ear && !r.push && !rows[i - 1]?.push && !rows[i - 2]?.push && !r.beat && !rows[i - 1]?.beat).length};
}
// Window of two ticks for the ear's lag; the same window for every arm.
function pairs(rows, pushTicks) {
  const out = [];
  rows.forEach((r, i) => {
    const pushed = r.push || !!rows[i - 1]?.push;
    if (r.t > 0 && i + 1 < rows.length && pushed === pushTicks) out.push([r.beat, r.ear || rows[i + 1].ear]);
  });
  return out;
}

if (require.main === module) {
  const out = process.argv[2], N = +(process.argv[3] || 20), first = +(process.argv[4] || 31001), confirm = process.argv[5] === 'confirm';
  if (!out) throw Error('Give an unused output path');
  const result = {ticks: TICKS, worlds: N, seeds: [first, first + N - 1], main: [], dose: [], exact: []};
  const mean = xs => xs.reduce((a, b) => a + b, 0) / xs.length;
  const cell = (label, runs) => {
    const s = runs.map(score);
    const row = {...label, hits: mean(s.map(x => x.hits)), near: mean(s.map(x => x.near)), extra: mean(s.map(x => x.extra)), moved: mean(s.map(x => x.moved)), stray: mean(s.map(x => x.stray)),
      onTime: s.filter(x => x.onTime).length, noEdit: s.filter(x => !x.edits.length).length,
      heardKnocks: mean(s.map(x => x.heardKnocks)), earOnPush: s.reduce((a, x) => a + x.earOnPush, 0), lonePushes: s.reduce((a, x) => a + x.lonePushes, 0),
      falseQuiet: mean(s.map(x => x.falseQuiet)),
      bitsPush: info(runs.flatMap(r => pairs(r, true))), bitsCoast: info(runs.flatMap(r => pairs(r, false))),
      nPush: runs.flatMap(r => pairs(r, true)).length, perWorld: s.map(x => ({hits: x.hits, moved: x.moved, stray: x.stray, edits: x.edits}))};
    console.log(JSON.stringify({...row, perWorld: undefined}));
    return row;
  };
  const seeds = Array.from({length: N}, (_, i) => first + i);
  for (const d of confirm ? [0, .25] : [0, .25, 1]) for (const arm of confirm ? ['ideal', 'deaf', 'naive', 'offsub'] : ARMS)
    result.main.push(cell({d, arm, self: 2}, seeds.map(seed => one({arm, d, seed, self: 2}))));
  result.fresh = [];
  for (const d of [0, .25]) for (const arm of ['ideal', 'deaf', 'naive', 'offsub']) {
    const runs = seeds.map(seed => { const plan = schedule(seed), rows = one({arm, d, seed, schedule: plan}); rows.plan = plan; return rows; });
    const row = cell({d, arm, fresh: true}, runs);
    row.knocks = runs.reduce((a, r) => a + r.plan.knocks.length, 0);
    row.movedAll = runs.reduce((a, r) => a + score(r).moved, 0);
    row.sizeRight = runs.reduce((a, r) => a + r.plan.ends.filter(([t, n]) => 2 * r[t].n === n).length, 0);
    row.stretches = 3 * runs.length;
    console.log(JSON.stringify({knocks: row.knocks, movedAll: row.movedAll, sizeRight: row.sizeRight, stretches: row.stretches}));
    result.fresh.push(row);
  }
  if (!confirm) for (const d of [0, .25, 1]) result.exact.push(cell({d, arm: 'deaf', exact: true}, seeds.map(seed => one({arm: 'deaf', d, seed, exact: true}))));
  if (!confirm) for (const self of [.25, .5, 1, 4]) for (const arm of ['naive', 'subtract', 'offsub']) for (const d of [0, .25])
    result.dose.push(cell({d, arm, self}, seeds.map(seed => one({arm, d, seed, self}))));
  fs.writeFileSync(out, JSON.stringify(result, null, 1), {flag: 'wx'});
}
module.exports = {one, score, info, pairs, schedule};
