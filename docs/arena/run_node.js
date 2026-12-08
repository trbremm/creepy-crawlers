// Run the arena headless: node docs/arena/run_node.js SEED GENS [key=value ...] > result.json
// Same engine as the page. Prints one JSON object: options, per-generation history, best genome.
const path = require('path');
require(path.join(__dirname, 'parts.js')); globalThis.VBUG.load(globalThis.VBUG.parts);
const A = require(path.join(__dirname, 'arena.js'));
const [seed = 1, gens = 20, ...kv] = process.argv.slice(2);
const opts = { seed: +seed }; for (const a of kv) { const [k, v] = a.split('='); opts[k] = +v; }
const I = new A.Island(opts), t0 = Date.now();
while (I.gen < +gens) { if (I.step()) { const h = I.history[I.history.length - 1];
  const top = Object.entries(h.species).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, n]) => k + ':' + n).join(' ');
  process.stderr.write(`seed ${seed} gen ${h.gen} best ${h.best} mean ${h.mean.toFixed(2)} ns ${h.meanNs.toFixed(1)} top ${top} (${((Date.now() - t0) / 1000).toFixed(0)} s)\n`); } }
console.log(JSON.stringify({ opts: I.o, history: I.history, best: I.best }));
