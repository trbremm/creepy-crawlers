// node docs/style/effortcell_test.js : the JS effort cell against Python's reference run (biped/export_effort_js.py)
globalThis.window = globalThis; require('./effortcell_parts.js'); const { EffortCell } = require('./effortcell.js');
let worst = 0; for (const k of [1, 2, 3]) { const P = window.EFFORT_PARTS[k], c = new EffortCell(k);
  P.ref_u.forEach((u, i) => { c.step(u); worst = Math.max(worst, Math.abs(c.y - P.ref_y[i])); }); }
console.log('max |JS - Python| over 3 x 300 ticks:', worst.toExponential(2)); process.exit(worst < 1e-4 ? 0 : 1);
