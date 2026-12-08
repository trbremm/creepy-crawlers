// Run the terrain arena headless: node docs/terrain/run_node.js SEED GENS [key=value ...] > result.json
// Same engine as the page. key=value sets an option (numbers); fixed=<file.json> runs a fixed list of genomes unchanged (trials).
const path = require('path'), fs = require('fs');
require(path.join(__dirname, '..', 'arena', 'parts.js')); globalThis.VBUG.load(globalThis.VBUG.parts);
require(path.join(__dirname, '..', 'arena', 'arena.js')); require(path.join(__dirname, 'adders.js'));
const T = require(path.join(__dirname, 'terrain.js'));
const [seed = 1, gens = 20, ...kv] = process.argv.slice(2);
const opts = { seed: +seed }; for (const a of kv) { const [k, v] = a.split('='); opts[k] = k === 'fixed' ? JSON.parse(fs.readFileSync(v, 'utf8')) : (v === 'null' ? null : (isNaN(+v) ? v : +v)); }
const I = new T.Valleyland(opts), t0 = Date.now();
while (I.gen < +gens) { if (I.step()) { const h = I.history[I.history.length - 1];
  process.stderr.write(`seed ${seed} gen ${h.gen} best ${h.best} mean ${h.mean.toFixed(2)} drowned ${h.drowned} cross ${h.cross} (bridge ${h.bridge}) shore ${h.shoreShare.toFixed(2)} food shore/no ${h.foodShore == null ? '-' : h.foodShore.toFixed(2)}/${h.foodNo == null ? '-' : h.foodNo.toFixed(2)} (${((Date.now() - t0) / 1000).toFixed(0)} s)\n`); } }
const { fixed, ...o } = I.o;
console.log(JSON.stringify({ opts: o, history: I.history, best: I.best }));
