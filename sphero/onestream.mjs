// One knock stream for the beat ring and the word ear (log 2026-12-13 19:18).
// node sphero/onestream.mjs [out.json] [first seed of batch 1,2,3]   (refuses to overwrite)
// Batches 41000.. were the development worlds, 51000.. the fresh test of the second design
// (and where the third was found), 61000.. the fresh test of everything.
import {createRequire} from 'node:module';
import {existsSync, writeFileSync} from 'node:fs';
import '../docs/frankenbolt/parts.js';
import '../docs/frankenbolt/live.js';
globalThis.Knocks = createRequire(import.meta.url)('../docs/frankenbolt/listening.js');
await import('../docs/frankenbolt/onestream.js');
const O = globalThis.OneStream;
const out = process.argv[2];
if (out && existsSync(out)) throw Error('Result file exists; choose a new name');

const BATCHES = process.argv[3] ? process.argv[3].split(',').map(Number) : [61000, 62000, 63000], WORLDS = 40;
const WORDS = ['here', 'stop', 'again', 'me'], HEARD = [...WORDS, 'none'];
const pct = (a, b) => b ? Math.round(1000 * a / b) / 10 : null;
const median = xs => { const s = xs.slice().sort((a, b) => a - b); return s.length ? s[Math.floor((s.length - 1) / 2)] : null; };
function info(table) {   // I(said; heard) in bits
  const N = table.flat().reduce((a, b) => a + b, 0), col = HEARD.map((_, j) => table.reduce((a, r) => a + r[j], 0));
  let I = 0;
  table.forEach(r => { const row = r.reduce((a, b) => a + b, 0); r.forEach((n, j) => { if (n) I += n / N * Math.log2(n * N / row / col[j]); }); });
  return Math.round(1000 * I) / 1000;
}
function tally() { return {n: 0, obeyed: 0, wrong: 0, silent: 0, outside: 0, minutes: 0, table: WORDS.map(() => HEARD.map(() => 0)), by: {}}; }
function add(T, world, sc, rows, grouped = false) {
  T.outside += sc.outside; T.minutes += world.ticks * O.TICK / 60000;
  // "change" = said while the ring's size is not the beat's
  for (const s of grouped ? sc.groups : sc.per) {
    const size = rows ? rows[Math.min(world.ticks - 1, s.tick + 5)].n * 2 : s.regime;
    const key = size !== s.regime ? 'change' : 'beat' + s.regime;
    for (const t of [T, T.by[key] ??= {n: 0, obeyed: 0, wrong: 0, silent: 0}, T.by[s.said] ??= {n: 0, obeyed: 0, wrong: 0, silent: 0}]) {
      t.n++; t.obeyed += s.obeyed; t.wrong += s.wrong; t.silent += s.silent;
    }
    T.table[WORDS.indexOf(s.said)][HEARD.indexOf(s.last)]++;
  }
}
function close(T) {
  const row = t => ({n: t.n, obeyed: pct(t.obeyed, t.n), wrong: pct(t.wrong, t.n), silent: pct(t.silent, t.n)});
  return {...row(T), outsidePerMinute: Math.round(100 * T.outside / T.minutes) / 100, bits: info(T.table),
    by: Object.fromEntries(Object.entries(T.by).map(([k, v]) => [k, row(v)])), table: T.table};
}

function ears(opts, reader = 'lagOct', width = 200, names = Object.keys(O.EARS), grouped = false) {
  const perBatch = BATCHES.map(base => {
    const T = Object.fromEntries(names.map(n => [n, tally()]));
    for (let i = 0; i < WORLDS; i++) {
      const w = O.makeWorld(base + i, opts), rows = O.follow(w, reader);
      for (const n of names) add(T[n], w, O.score(w, O.EARS[n](w, rows, width)), rows, grouped);
    }
    return T;
  });
  const res = {};
  for (const n of names) {
    const all = tally();
    for (const b of perBatch) {
      const t = b[n];
      for (const k of ['n', 'obeyed', 'wrong', 'silent', 'outside', 'minutes']) all[k] += t[k];
      t.table.forEach((r, i) => r.forEach((v, j) => all.table[i][j] += v));
      for (const [k, v] of Object.entries(t.by)) { const a = all.by[k] ??= {n: 0, obeyed: 0, wrong: 0, silent: 0}; for (const f in a) a[f] += v[f]; }
    }
    res[n] = {...close(all), batches: perBatch.map(b => { const c = close(b[n]); return {obeyed: c.obeyed, wrong: c.wrong, bits: c.bits}; })};
  }
  return res;
}
function rings(opts, readers = Object.keys(O.READERS)) {
  const res = {};
  for (const r of readers) {
    const grow = [], shrink = [], perBatch = [];
    let hits = 0, beats = 0, extra = 0, wrongWorlds = 0, never = 0, worlds = 0, rephase = 0;
    for (const base of BATCHES) {
      let h = 0, b = 0;
      for (let i = 0; i < WORLDS; i++) {
        const w = O.makeWorld(base + i, opts), s = O.ringScore(w, O.follow(w, r));
        hits += s.hits; beats += s.beats; extra += s.extra; h += s.hits; b += s.beats; worlds++;
        const sized = s.edits.filter(e => e.from !== e.to);
        rephase += s.edits.length - sized.length;
        const g = sized.find(e => e.to === 12 && e.t >= 100 && e.t < 250), k = sized.find(e => e.to === 8 && e.t >= 250);
        if (g) grow.push(g.t); if (k) shrink.push(k.t);
        if (!g || !k) never++;
        // a size change the beat did not ask for
        if (sized.some(e => e !== g && e !== k)) wrongWorlds++;
      }
      perBatch.push(pct(h, b));
    }
    res[r] = {hits: pct(hits, beats), hitsByBatch: perBatch, extraPerWorld: Math.round(10 * extra / worlds) / 10, growAt: median(grow), shrinkAt: median(shrink),
      missedAChange: never, worldsWithUnaskedSizeChange: wrongWorlds, rephasesPerWorld: Math.round(10 * rephase / worlds) / 10, worlds};
  }
  return res;
}
function animals(opts, arms) {
  const res = {};
  for (const [name, a] of Object.entries(arms)) {
    let same = 0, free = 0, pushed = 0, parkedPush = 0, n = 0; const by = [];
    for (const base of BATCHES) {
      let s = 0;
      for (let i = 0; i < WORLDS; i++) {
        const r = O.animal(O.makeWorld(base + i, opts), a);
        same += r.same; s += r.same; free += r.freeBeats; pushed += r.pushed; parkedPush += r.parkedPush; n++;
      }
      by.push(pct(s, WORLDS));
    }
    res[name] = {parkedAsAsked: pct(same, n), byBatch: by, pushedOnFreeKnocks: pct(pushed, free), pushesWhileAskedToStop: Math.round(10 * parkedPush / n) / 10};
  }
  return res;
}

const R = {signed: 'claude:rqoi0l', batches: BATCHES, worldsPerBatch: WORLDS};
console.log('rings, sayings on the floor');
R.rings = rings({});
console.table(R.rings);
console.log('rings, no sayings');
R.ringsNoWords = rings({say: null});
console.table(R.ringsNoWords);
const show = e => console.table(Object.fromEntries(Object.entries(e).map(([k, v]) => [k, {n: v.n, obeyed: v.obeyed, wrong: v.wrong, silent: v.silent, outside: v.outsidePerMinute, bits: v.bits,
  o8: v.by.beat8?.obeyed, w8: v.by.beat8?.wrong, o12: v.by.beat12?.obeyed, w12: v.by.beat12?.wrong, oCh: v.by.change?.obeyed, wCh: v.by.change?.wrong, nCh: v.by.change?.n}])));
console.log('ears (ring reader lagOct)');
R.ears = ears({}); show(R.ears);
R.earsByReader = {};
for (const r of ['gap', 'lag', 'lag0', 'ideal']) { console.log('forecast ear, ring reader', r); R.earsByReader[r] = ears({}, r, 200, ['forecast', 'shift', 'forecastLong']); show(R.earsByReader[r]); }
R.drop = {}; for (const d of [0, .05, .1, .2]) { console.log('drop', d); R.drop[d] = ears({drop: d}, 'lagOct', 200, ['supplied', 'openStrict', 'open', 'closed', 'forecast', 'truth', 'forecastLong', 'truthLong']); show(R.drop[d]); }
R.width = {}; for (const wd of [80, 120, 200, 400, 600]) { console.log('mask width', wd); R.width[wd] = ears({}, 'lagOct', wd, ['forecast', 'forecastStrict', 'shift', 'forecastLong']); show(R.width[wd]); }
R.quiet = ears({quietBeat: true}, 'lagOct', 200, ['supplied', 'silence', 'open', 'closed']); console.log('no beat on the floor'); show(R.quiet);
R.rate = {}; for (const say of [[3, 5], [7, 11], [15, 20]]) { console.log('saying every', say); R.rate[say.join('-')] = {ears: ears({say}, 'lagOct', 200, ['supplied', 'open', 'forecast', 'forecastLong']), rings: rings({say}, ['gap', 'lag0', 'lagOct'])}; show(R.rate[say.join('-')].ears); console.table(R.rate[say.join('-')].rings); }
const pick = ['stop', 'here'], say = [10, 14], earNames = ['supplied', 'silence', 'open', 'closed', 'forecast', 'truth', 'shift', 'forecastLong', 'truthLong'];
const arms = {
  'ideal flash + supplied framing': {reader: 'ideal', ear: 'supplied'},
  'one stream: supplied framing': {reader: 'lagOct', ear: 'supplied'},
  'one stream: open lenient': {reader: 'lagOct', ear: 'open'},
  'one stream: closed': {reader: 'lagOct', ear: 'closed'},
  'one stream: closed + forecast': {reader: 'lagOct', ear: 'forecast'},
  'one stream: closed + shifted mask': {reader: 'lagOct', ear: 'shift'},
  'one stream: long silence + forecast': {reader: 'lagOct', ear: 'forecastLong'},
  'one stream: long silence + true beat away': {reader: 'lagOct', ear: 'truthLong'},
  'one stream: long silence + forecast, gap reader': {reader: 'gap', ear: 'forecastLong'},
};
console.log('the animal: stop and here in turn, said once');
R.animalEars = ears({pick, say}, 'lagOct', 200, earNames); show(R.animalEars);
R.animal = animals({pick, say}, arms); console.table(R.animal);
console.log('the animal: every word said twice (scored per request)');
R.animalTwiceEars = ears({pick, say, twice: true}, 'lagOct', 200, earNames, true); show(R.animalTwiceEars);
R.animalTwice = animals({pick, say, twice: true}, arms); console.table(R.animalTwice);
R.animalTwiceRings = rings({pick, say, twice: true}, ['gap', 'lagOct', 'ideal']); console.table(R.animalTwiceRings);
console.log('all four words said twice');
R.twiceAll = ears({say: [12, 16], twice: true}, 'lagOct', 200, earNames, true); show(R.twiceAll);
if (out) writeFileSync(out, JSON.stringify(R, null, 1));
