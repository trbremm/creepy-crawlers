/* Exams of the rolling tap ears (sphero/rollear.py, log 2026-12-13 19:20). Refuses to overwrite OUT.json.
   node sphero/rollear_exam.cjs deaf OUT.json [lives per cell]     one push, one knock at a set age: recall by age
   node sphero/rollear_exam.cjs whole OUT.json [worlds]            the whole Frankenbolt, plain wiring (arm naive)
   Ears: the frozen stationary ears (docs/bolt/tapear-weights.js: frozen = hard, range = mix) and the rolling ears
   (docs/frankenbolt/rollear-weights.js). `across` = the sensor with its own-push direction taken out while a push lasts. */
'use strict';
const fs = require('node:fs'), path = require('node:path');
const {one, score, info, pairs, schedule} = require('./whole_frankenbolt.cjs');
const {episode} = require('./rollear_world.cjs');
const Ear = globalThis.TapEar, Still = globalThis.TapEarWeights;
const Roll = require(process.env.ROLLEAR || path.join(__dirname, '..', 'docs', 'frankenbolt', 'rollear-weights.js'));
const EARS = {frozen: Still.hard, range: Still.mix, ...Roll};
const mean = xs => xs.reduce((a, b) => a + b, 0) / Math.max(1, xs.length);
const TAIL = 1.4;

// An ear at the whole animal's port. how: 'plain', 'cut' (command held at 0) or 'late' (command one tick late).
function port(W, how = 'plain', points = 16) {
  const s = Ear.stream(W, Ear.sphere(points, 700 + points)), past = [];
  let now = 0;
  return (v, dt, cmd) => {
    now += dt; past.push([now, cmd]);
    while (past.length > 1 && past[1][0] <= now - .2) past.shift();
    return s(v, dt, null, how === 'cut' ? 0 : how === 'late' ? (past[0][0] <= now - .2 ? past[0][1] : 0) : cmd);
  };
}

// Pulses of an ear on one recorded life (rows [t, tt, x, y, z, cmd]). across: the life's own-push direction
// (nose plus lift; the animal finds it by babbling, here it is given) is taken out for TAIL s after each push.
function hear(W, life, {how = 'plain', across = false, points = 16} = {}) {
  let rows = life.rows.map(r => ({t: r[0], x: r[2], y: r[3], z: r[4]}));
  if (across && life.pushes.length) {
    const q = rows.filter(r => r.t < 1), med = k => { const s = q.map(r => r[k]).sort((a, b) => a - b); return s[s.length >> 1]; };
    const zero = [med('x'), med('y'), med('z')], n = Math.hypot(1, life.lift), a = [1 / n, 0, life.lift / n];
    rows = rows.map(r => {
      const v = [r.x - zero[0], r.y - zero[1], r.z - zero[2]];
      if (life.pushes.some(p => r.t >= p && r.t - p < TAIL)) { const k = v[0] * a[0] + v[2] * a[2]; v[0] -= k * a[0]; v[2] -= k * a[2]; }
      return {t: r.t, x: v[0], y: v[1], z: v[2]};
    });
  }
  const {x, dt} = Ear.ownUnits(rows), step = port(W, how, points), p = x.map((v, k) => step(v, dt[k], life.rows[k][5]));
  return Ear.pulses(rows.map(r => r.t), p).filter(t => t >= 1);
}

const AGES = [-.3, -.1, .02, .1, .2, .3, .4, .5, .6, .8, 1, 1.4];
function deaf(n) {
  const out = {ages: AGES, lives: n, push_at: 2, note: 'recall = knocks with a pulse from .05 s before to max(.15, 2 dt) s after; false = pulses per lone push within 1.2 s; rest = the same knock with no push', cells: []};
  const arms = [];
  for (const e of ['frozen', 'place_known_copy11']) arms.push([e, 'plain', false]);
  for (const e of Object.keys(EARS)) if (!e.startsWith('place')) arms.push([e, 'plain', true]);
  arms.push(['across_copy11', 'cut', true]);
  for (const d of [0, .25]) for (const [self, lift] of [[2, 0], [2, .3], [4, .3]]) {
    // the same lives for every ear: seeds by cell, never used by the school (500000+) or the animal (31001+, 41001+)
    const lives = AGES.map((age, a) => Array.from({length: n}, (_, i) => episode(700000 + 1000 * a + i, {d, self, rumble: .03, lift, plan: {pushes: [5], knocks: [1 + age]}})));
    const lone = Array.from({length: n}, (_, i) => episode(700000 + i, {d, self, rumble: .03, lift, plan: {pushes: [5], knocks: []}}));
    const rest = Array.from({length: n}, (_, i) => episode(700000 + i, {d, self, rumble: .03, lift, plan: {pushes: [], knocks: [1.3]}}));
    for (const [name, how, across] of arms) {
      if (process.env.ONLY && !new RegExp(process.env.ONLY).test(name)) continue;
      const ps = l => hear(EARS[name], l, {how, across});
      const hit = (l, T) => { const w = Math.max(.15, 2 * l.dt); return ps(l).some(p => p - T >= -.05 && p - T <= w); };
      const cell = {d, self, lift, ear: name, how, across, recall: lives.map((ls, a) => +mean(ls.map(l => +hit(l, 2 + AGES[a]))).toFixed(3)),
        rest: +mean(rest.map(l => +hit(l, 2.3))).toFixed(3), false_per_push: +mean(lone.map(l => ps(l).filter(p => p >= 1.95 && p <= 3.2).length)).toFixed(3)};
      console.log(JSON.stringify(cell)); out.cells.push(cell);
    }
  }
  return out;
}

function whole(N) {
  const out = {worlds: N, ticks: 133, cells: []};
  const only = process.env.ONLY && new RegExp(process.env.ONLY);
  const run = (label, opts, seeds, fresh) => {
    if (only && !only.test(label.ear)) return;
    const runs = seeds.map(seed => { const plan = fresh ? schedule(seed) : undefined, rows = one({arm: 'naive', ...opts(seed), seed, schedule: plan}); rows.plan = plan; return rows; });
    const s = runs.map(score);
    const row = {...label, first_seed: seeds[0], fresh_beat: !!fresh, onTime: s.filter(x => x.onTime).length, noEdit: s.filter(x => !x.edits.length).length,
      hits: +mean(s.map(x => x.hits)).toFixed(2), heardKnocks: +mean(s.map(x => x.heardKnocks)).toFixed(2),
      earOnPush: s.reduce((a, x) => a + x.earOnPush, 0), lonePushes: s.reduce((a, x) => a + x.lonePushes, 0), falseQuiet: +mean(s.map(x => x.falseQuiet)).toFixed(2),
      bitsPush: +info(runs.flatMap(r => pairs(r, true))).toFixed(3), bitsCoast: +info(runs.flatMap(r => pairs(r, false))).toFixed(3)};
    if (fresh) { row.sizeRight = runs.reduce((a, r) => a + r.plan.ends.filter(([t, n]) => 2 * r[t].n === n).length, 0); row.stretches = 3 * runs.length;
      row.knocks = runs.reduce((a, r) => a + r.plan.knocks.length, 0); row.moved = s.reduce((a, x) => a + x.moved, 0); }
    console.log(JSON.stringify(row)); out.cells.push(row);
  };
  const ref = Array.from({length: N}, (_, i) => 31001 + i), fresh = Array.from({length: N}, (_, i) => 41001 + i);
  const all = Object.keys(Roll), behind = all.filter(e => e.startsWith('across')), copies = behind.filter(e => e.includes('_copy'));
  const W = ear => ({weights: EARS[ear]});
  // 1. the bar: plain wiring, reference worlds and fresh worlds, the animal's own Skin (self 2, rumble .03, lift 0)
  for (const seeds of [ref, fresh]) for (const d of [0, .25, 1]) {
    for (const ear of ['frozen', 'range', ...all]) for (const across of ['off', 'push']) run({part: 'bar', d, ear, how: 'plain', across}, () => ({d, across, ...W(ear)}), seeds);
    for (const ear of ['frozen', 'range']) run({part: 'bar', d, ear, how: 'plain', across: 'always'}, () => ({d, across: 'always', ...W(ear)}), seeds);
    for (const ear of copies) for (const how of ['cut', 'late']) run({part: 'bar', d, ear, how, across: 'push'}, () => ({d, across: 'push', ear: port(EARS[ear], how)}), seeds);
    for (const ear of ['frozen', 'range', ...behind]) run({part: 'ceiling', d, ear, how: 'deaf to itself', across: 'off'}, () => ({d, arm: 'deaf', ...W(ear)}), seeds);
  }
  // 2. assumptions varied, fresh worlds only, listening across the own push
  for (const d of [0, .25]) for (const ear of ['range', ...behind]) {
    const A = o => ({d, across: 'push', ...o, ...W(ear)});
    for (const self of [.25, .5, 1, 4]) run({part: 'self', d, ear, self}, () => A({self}), fresh);
    for (const rumble of [0, .09]) run({part: 'rumble', d, ear, rumble}, () => A({rumble}), fresh);
    for (const [self, lift] of [[2, .3], [2, -.3], [4, .3]]) run({part: 'lift', d, ear, self, lift}, () => A({self, lift}), fresh);
    for (const points of [8, 32, 48]) run({part: 'density', d, ear, points}, () => A({points}), fresh);
    run({part: 'beat', d, ear}, () => A({}), fresh, true);
  }
  return out;
}

if (require.main === module) {
  const [cmd, out, n] = process.argv.slice(2);
  if (!out || fs.existsSync(out)) throw Error('Give an unused output path');
  fs.writeFileSync(out, JSON.stringify(cmd === 'deaf' ? deaf(+(n || 60)) : whole(+(n || 20)), null, 1), {flag: 'wx'});
}
module.exports = {port, hear, EARS};
