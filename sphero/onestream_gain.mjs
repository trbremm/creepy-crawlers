// A graded gain against the hard window (log 2026-12-13 21:13).
// node sphero/onestream_gain.mjs [out.json] [seeds]   default batches 71000,72000,73000
import {createRequire} from 'node:module';
import {existsSync, writeFileSync} from 'node:fs';
import '../docs/frankenbolt/parts.js';
import '../docs/frankenbolt/live.js';
globalThis.Knocks = createRequire(import.meta.url)('../docs/frankenbolt/listening.js');
await import('../docs/frankenbolt/onestream.js');
const O = globalThis.OneStream, out = process.argv[2];
if (out && existsSync(out)) throw Error('Result file exists; choose a new name');
const BATCHES = process.argv[3] ? process.argv[3].split(',').map(Number) : [71000, 72000, 73000];
const ARMS = (process.argv[4] || 'supplied,forecastLong,soft100,soft150,softSure,hardGated,truthLong').split(',');
const pct = (a, b) => b ? Math.round(1000 * a / b) / 10 : null;
function run(opts, grouped = false) {
  const res = {};
  for (const arm of ARMS) {
    const T = {}, by = [];
    for (const base of BATCHES) {
      const B = {n: 0, obeyed: 0, wrong: 0};
      for (let i = 0; i < 40; i++) {
        const w = O.makeWorld(base + i, opts), rows = O.follow(w, 'lagOct');
        const sc = O.score(w, O.EARS[arm](w, rows, 200));
        for (const s of grouped ? sc.groups : sc.per) {
          const size = rows[Math.min(w.ticks - 1, s.tick + 5)].n * 2;
          for (const k of ['all', size !== s.regime ? 'change' : 'beat' + s.regime]) {
            const t = T[k] ??= {n: 0, obeyed: 0, wrong: 0};
            t.n++; t.obeyed += s.obeyed; t.wrong += s.wrong;
          }
          B.n++; B.obeyed += s.obeyed; B.wrong += s.wrong;
        }
      }
      by.push([pct(B.obeyed, B.n), pct(B.wrong, B.n)]);
    }
    res[arm] = {byBatch: by, ...Object.fromEntries(Object.entries(T).map(([k, t]) => [k, {n: t.n, obeyed: pct(t.obeyed, t.n), wrong: pct(t.wrong, t.n)}]))};
  }
  return res;
}
const flat = r => Object.fromEntries(Object.entries(r).map(([k, v]) => [k, {n: v.all.n, obeyed: v.all.obeyed, wrong: v.all.wrong, o8: v.beat8?.obeyed, w8: v.beat8?.wrong, o12: v.beat12?.obeyed, w12: v.beat12?.wrong,
  nCh: v.change?.n, oCh: v.change?.obeyed, wCh: v.change?.wrong, batches: JSON.stringify(v.byBatch)}]));
const R = {signed: 'claude:rqoi0l', batches: BATCHES};
console.log('four words said once'); R.once = run({}); console.table(flat(R.once));
console.log('stop and here said twice (per request)'); R.twice = run({pick: ['stop', 'here'], say: [10, 14], twice: true}, true); console.table(flat(R.twice));
if (out) writeFileSync(out, JSON.stringify(R, null, 1));
