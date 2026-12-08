// Trials of the shore sense (no evolution): the same 24 seeing bugs (random shelf choices, eye ring sense, drawn once with seed 7)
// run in the valley with the shore ring off, with the shelf arrow adder seeds 1-3, and with an exact adder (control), on one world seed.
//   node docs/terrain/trials.js WORLD_SEED SEASONS ARM [wgain]      ARM = none | 1 | 2 | 3 | exact      -> JSON on stdout
const path = require('path');
require(path.join(__dirname, '..', 'arena', 'parts.js')); globalThis.VBUG.load(globalThis.VBUG.parts);
require(path.join(__dirname, '..', 'arena', 'arena.js')); require(path.join(__dirname, 'adders.js'));
const T = require(path.join(__dirname, 'terrain.js'));
const [ws = 1, seasons = 3, arm = 'none', wg = 1.5, ...kv] = process.argv.slice(2);
const extra = {}; for (const a of kv) { const [k, v] = a.split('='); extra[k] = +v; }
const rnd = T.W && require(path.join(__dirname, '..', 'arena', 'arena.js')).rngOf(7);
const fixed = Array.from({ length: 24 }, (_, i) => Object.assign(T.randomGenome(rnd, Object.assign({}, T.DEF, { allSeer: 1, startShore: 0 })), { id: i + 1, wgain: +wg }));
const shore = arm === 'none' ? null : arm === 'exact' ? 'exact' : +arm;
const I = new T.Valleyland(Object.assign({ seed: 1000 + +ws, fixed, shoreAll: shore }, extra)), t0 = Date.now();
while (I.gen < +seasons) if (I.step()) { const h = I.history[I.history.length - 1];
  process.stderr.write(`world ${ws} arm ${arm} season ${h.gen} mean ${h.mean.toFixed(2)} drowned ${h.drowned} cross ${h.cross} bridge ${h.bridge} blocked ${h.blocked} (${((Date.now() - t0) / 1000).toFixed(0)} s)\n`); }
console.log(JSON.stringify({ world: +ws, arm, wgain: +wg, extra, genomes: fixed, history: I.history.map(h => ({ gen: h.gen, mean: h.mean, best: h.best, drowned: h.drowned, cross: h.cross, bridge: h.bridge, blocked: h.blocked, swam: h.swamTicks, berries: h.berries, perBug: h.perBug })) }));
