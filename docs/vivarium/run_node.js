// Bugs on a grown floating island, no evolution: the same 24 seeing bugs as the terrain trials (seed 7, eye ring sense).
//   node docs/vivarium/run_node.js ISLAND SEASONS ARM [drop=0|1]     ARM = none | 1 | 2 | 3 (shore sense with shelf adder seed)  -> JSON on stdout
const path = require('path');
require(path.join(__dirname, '..', 'arena', 'parts.js')); globalThis.VBUG.load(globalThis.VBUG.parts);
const AR = require(path.join(__dirname, '..', 'arena', 'arena.js')); require(path.join(__dirname, '..', 'terrain', 'adders.js'));
const T = require(path.join(__dirname, '..', 'terrain', 'terrain.js'));
const { Vivland } = require('./vivland.js');
const [isl = 1, seasons = 2, arm = 'none', ...kv] = process.argv.slice(2);
const extra = {}; for (const a of kv) { const [k, v] = a.split('='); extra[k] = +v; }
const rnd = AR.rngOf(7);
const fixed = Array.from({ length: 24 }, (_, i) => Object.assign(T.randomGenome(rnd, Object.assign({}, T.DEF, { allSeer: 1, startShore: 0 })), { id: i + 1, wgain: extra.wgain ?? 1.5 }));
const I = new Vivland(Object.assign({ island: +isl, seed: 100 + +isl, fixed, shore: arm === 'none' ? null : +arm }, extra)), t0 = Date.now();
while (I.gen < +seasons) if (I.step()) { const h = I.history[I.history.length - 1];
  process.stderr.write(`island ${isl} arm ${arm} ${JSON.stringify(extra)} season ${h.gen} regions ${h.regions} food ${h.mean.toFixed(2)} links ${h.links} falls ${h.falls} blocked ${h.blocked} slid ${h.slid} visited ${h.regsVisited.toFixed(2)} (${((Date.now() - t0) / 1000).toFixed(0)} s)\n`); }
console.log(JSON.stringify({ island: +isl, arm, extra, history: I.history }));
