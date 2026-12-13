/* Whole Frankenbolt, round two (log 2026-12-13 22:33).
   A: the rolling ear behind the across step, re-tested on fresh worlds.
   B: stop and here said during the beat, through sensor, ear and own pushes.
   Usage: node sphero/whole_words.cjs OUT.json [worlds]   (refuses to overwrite) */
'use strict';
const fs = require('node:fs'), path = require('node:path');
const {one, score} = require('./whole_frankenbolt.cjs');
const docs = path.join(__dirname, '..', 'docs', 'frankenbolt');
require(path.join(docs, 'rollear-weights.js'));
globalThis.Knocks = require(path.join(docs, 'listening.js'));
require(path.join(docs, 'onestream.js'));
const {Whole} = globalThis.FrankenWhole, OS = globalThis.OneStream;
const FROZEN = globalThis.TapEarWeights.hard, ROLL = globalThis.RollEarWeights;
const TICK = 200, LEAD = 80, WAIT = 1280;

// What each arm of part B is made of.
const ARMS = {
  supplied: {ear: 'across_copy29', across: 'push', framing: 'supplied'},
  stream: {ear: 'across_copy29', across: 'push', framing: 'stream', ignore: 1},
  stream2: {ear: 'across_copy29', across: 'push', framing: 'stream', ignore: 2},
  numb: {ear: 'across_copy29', across: 'off', numb: true, framing: 'stream', ignore: 1},
  plain: {ear: null, across: 'off', framing: 'stream', ignore: 1},
};

// One life of 80 s. The floor is OneStream's (beat 8 -> 12 -> 8 from tick 100 to 250, a request every 7 to 11 s
// said twice, stop and here in turn) with no damage added by hand: every knock goes through the sensor twin.
// World times are moved LEAD ms earlier so that beat knocks land about 20 ms into their tick, as in round one.
function live(seed, d, name) {
  const arm = ARMS[name], floor = OS.makeWorld(seed, {twice: true, pick: ['stop', 'here'], drop: 0, falseEvery: 0});
  const raw = floor.raw.map(p => ({...p, t: p.src === 'beat' ? floor.beats[p.beat].tick * TICK + Math.min(190, Math.max(5, p.t - floor.beats[p.beat].tick * TICK - LEAD)) : p.t - LEAD}));
  const sayings = floor.sayings.map(s => ({...s, start: s.start - LEAD, end: s.end - LEAD}));
  const perTick = Array.from({length: floor.ticks}, () => []);
  for (const p of raw) { const t = Math.floor(p.t / TICK); if (t >= 0 && t < floor.ticks) perTick[t].push((p.t - t * TICK) / 1000); }
  const w = new Whole({arm: arm.numb ? 'deaf' : 'naive', d, seed, across: arm.across, weights: arm.ear ? ROLL[arm.ear] : FROZEN, brain: OS.READERS.lagOct()});
  w.parked = false;
  const world = {...floor, sayings, pulses: []}, rows = [], done = [], windows = [];
  // What the sayings ask for; from a request's first knock until its answer is due either state is fine (2).
  const acts = [];
  for (const s of sayings) { const a = acts[s.group] ??= {word: s.word, from: s.start, to: s.end}; a.to = s.end; }
  let state = 0, k = 0, same = 0, free = 0, pushed = 0, parkedPush = 0;
  for (let t = 0; t < floor.ticks; t++) {
    while (k < acts.length && acts[k].to + WAIT + 80 + 2 * TICK < t * TICK) state = +(acts[k++].word === 'stop');
    const asked = k < acts.length && acts[k].from < t * TICK ? 2 : state;
    const r = w.tick(false, perTick[t]);
    if (r.pred) windows.push([t * TICK, (t + arm.ignore) * TICK]);
    for (const ms of r.pulses) {
      // Which knock made this pulse: the nearest one up to 160 ms before it.
      let src = null;
      for (const q of raw) if (ms - q.t >= -5 && ms - q.t <= 160 && (!src || q.t > src.t)) src = q;
      world.pulses.push({...(src || {src: 'false'}), t: ms, own: !src && (r.push || rows.at(-1)?.push)});
    }
    const now = (t + 1) * TICK, recent = {...world, pulses: world.pulses.filter(p => p.t > now - 14000)};
    const cmds = arm.framing === 'supplied' ? OS.supplied(recent)
      : OS.listen(recent, {need: 4, closed: true, before: WAIT, after: WAIT, windows});
    for (const c of cmds) if (c.at < now && !done.some(o => o.word === c.word && Math.abs(o.start - c.start) < 1500)) {
      done.push(c);
      if (c.word === 'stop') w.parked = true;
      if (c.word === 'here') w.parked = false;
    }
    const beat = floor.beats.some(b => b.tick === t);
    if (asked === 2 || +w.parked === asked) same++;
    if (beat && asked === 0) { free++; pushed += +r.push; }
    if (asked === 1 && r.push) parkedPush++;
    rows.push({t, pred: r.pred, push: r.push, n: r.n, beat, parked: w.parked, asked});
  }
  const s = OS.score(world, done);
  const by = word => s.groups.filter(g => g.said === word);
  return {requests: s.groups.length, obeyed: s.groups.filter(g => g.obeyed).length, wrong: s.groups.filter(g => g.wrong).length,
    outside: s.outside, stop: [by('stop').filter(g => g.obeyed).length, by('stop').length], here: [by('here').filter(g => g.obeyed).length, by('here').length],
    same: same / floor.ticks, free, pushed, parkedPush, beats: floor.beats.length, forecast: rows.filter(r => r.beat && r.pred).length,
    idealForecast: OS.ringScore(floor, OS.follow(floor, 'lagOct')).hits,
    pulses: world.pulses.length, knocks: raw.length, heard: new Set(world.pulses.filter(p => p.src !== 'false').map(p => p.src + (p.beat ?? p.say + '.' + p.i))).size,
    stray: world.pulses.filter(p => p.src === 'false').length, own: world.pulses.filter(p => p.own).length};
}

if (require.main === module) {
  const out = process.argv[2], N = +(process.argv[3] || 20);
  if (!out) throw Error('Give an unused output path');
  const result = {worlds: N, A: {seeds: [51001, 51000 + N], rows: []}, B: {seeds: [52001, 52000 + N], rows: []}};
  const A = [['numb, frozen ear', {arm: 'deaf'}], ['plain, frozen ear', {arm: 'naive'}], ['three hand pieces, frozen ear', {arm: 'offsub'}],
    ['across, frozen ear', {arm: 'naive', across: 'push'}],
    ...['across_copy11', 'across_copy29', 'across_copy47'].map(e => ['across, rolling ear ' + e.slice(11), {arm: 'naive', across: 'push', weights: ROLL[e]}]),
    ['numb, rolling ear 29', {arm: 'deaf', weights: ROLL.across_copy29}]];
  for (const d of [0, .25]) for (const [label, opts] of A) {
    const s = Array.from({length: N}, (_, i) => score(one({...opts, d, seed: 51001 + i})));
    const row = {d, label, onTime: s.filter(x => x.onTime).length, hits: s.reduce((a, x) => a + x.hits, 0) / N, perWorld: s.map(x => x.onTime)};
    console.log(JSON.stringify({...row, perWorld: undefined}));
    result.A.rows.push(row);
  }
  for (const d of [0, .25]) for (const name of Object.keys(ARMS)) {
    const s = Array.from({length: N}, (_, i) => live(52001 + i, d, name)), sum = f => s.reduce((a, x) => a + f(x), 0);
    const row = {d, arm: name, requests: sum(x => x.requests), obeyed: sum(x => x.obeyed), wrong: sum(x => x.wrong), outside: sum(x => x.outside),
      stop: [sum(x => x.stop[0]), sum(x => x.stop[1])], here: [sum(x => x.here[0]), sum(x => x.here[1])],
      same: sum(x => x.same) / N, free: sum(x => x.free), pushed: sum(x => x.pushed), parkedPush: sum(x => x.parkedPush),
      beats: sum(x => x.beats), forecast: sum(x => x.forecast), idealForecast: sum(x => x.idealForecast), knocks: sum(x => x.knocks), heard: sum(x => x.heard), stray: sum(x => x.stray), own: sum(x => x.own),
      perWorld: s.map(x => [x.obeyed, x.wrong, x.requests, x.forecast, x.beats])};
    console.log(JSON.stringify({...row, perWorld: undefined}));
    result.B.rows.push(row);
  }
  fs.writeFileSync(out, JSON.stringify(result, null, 1), {flag: 'wx'});
}
module.exports = {live, ARMS};
