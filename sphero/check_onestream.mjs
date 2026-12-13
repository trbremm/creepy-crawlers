// Quick replay of the one-stream study on 12 of the final worlds (about 5 s).
// node sphero/check_onestream.mjs [--write]
import {createRequire} from 'node:module';
import assert from 'node:assert/strict';
import {readFileSync, writeFileSync} from 'node:fs';
import '../docs/frankenbolt/parts.js';
import '../docs/frankenbolt/live.js';
globalThis.Knocks = createRequire(import.meta.url)('../docs/frankenbolt/listening.js');
await import('../docs/frankenbolt/onestream.js');
const O = globalThis.OneStream, file = new URL('./results/onestream_check.json', import.meta.url);
const got = {};
for (const ear of ['supplied', 'silence', 'open', 'forecast1', 'forecast', 'forecastLong', 'shift']) {
  const c = {n: 0, obeyed: 0, wrong: 0};
  for (let i = 0; i < 12; i++) {
    const w = O.makeWorld(61000 + i), rows = O.follow(w, 'lagOct');
    for (const s of O.score(w, O.EARS[ear](w, rows, 200)).per) { c.n++; c.obeyed += s.obeyed; c.wrong += s.wrong; }
  }
  got[ear] = c;
}
const a = O.animal(O.makeWorld(61000, {pick: ['stop', 'here'], say: [10, 14], twice: true}), {ear: 'forecastLong'});
got.animal = {same: Math.round(1e6 * a.same) / 1e6, freeBeats: a.freeBeats, pushed: a.pushed, x: a.trace.at(-1).x};
if (process.argv.includes('--write')) writeFileSync(file, JSON.stringify(got, null, 1));
assert.deepEqual(got, JSON.parse(readFileSync(file, 'utf8')));
// the shape of the result, whatever the exact counts
assert(got.forecastLong.wrong <= 1 && got.open.wrong > .3 * got.open.n && got.silence.obeyed < .15 * got.silence.n);
assert(got.forecastLong.obeyed > got.shift.obeyed && got.supplied.wrong === 0);
console.log('one stream: 12 worlds replay', JSON.stringify(got));
