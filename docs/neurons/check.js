// node docs/neurons/check.js: the JS chooser ring against Python's reference runs (neurons/export_js.py -> ring.js, ref.json)
const fs = require('fs'), path = require('path'); const E = require('./engine.js'), C = require('./ring.js');
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'ref.json')));
ref.forEach((r, k) => { const R = new E.Ring(C.rings[k]); let worst = 0;
  r.f.forEach((f, t) => { const o = R.step(f); o.forEach((v, i) => { worst = Math.max(worst, Math.abs(v - r.o[t][i])); }); });
  console.log(`chooser ring ${C.meta.part} at ${r.m}x (${C.rings[k].n} points): ${r.f.length} ticks, worst |JS - Python| ${worst.toExponential(2)}`); });
