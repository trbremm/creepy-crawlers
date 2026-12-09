// The gear cell and its ruler against Python (library/reverse.py ref -> library/results/js_ref_gear.json): same fields in, same outputs.
const V = require('./vbug.js'); V.load(require('./vbug_parts.json')); const SB = require('./seebug.js'); SB.load(require('./seebug_parts.json'));
const fs = require('fs'); const L = require('./libbug.js'); L.load(JSON.parse(fs.readFileSync(__dirname + '/libbug_parts.json')));
const R = JSON.parse(fs.readFileSync(__dirname + '/../../library/results/js_ref_gear.json'));
for (const [name, rows] of Object.entries(R)) {
  const g = new L.Gear(name); let e = 0, er = 0, flips = 0;
  for (const r of rows) { const out = g.stepFields(r.f, r.vf); e = Math.max(e, Math.abs(g.y[0] - r.y[0]), Math.abs(g.y[1] - r.y[1])); er = Math.max(er, Math.abs(g.ruler.r - r.r)); if ((out[0] < 0) !== (r.y[0] < 0)) flips++; }
  console.log(`${name}: ${rows.length} ticks, max output error ${e.toExponential(1)}, ruler error ${er.toExponential(1)}, gear sign differs on ${flips} ticks`);
}
