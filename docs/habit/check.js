// node docs/habit/check.js: the JS habituating ring against Python's reference runs (neurons/export_habit_js.py -> ring.js, ref.json)
const fs = require('fs'), path = require('path'); const E = require('./engine.js'), H = require('./ring.js');
const ref = JSON.parse(fs.readFileSync(path.join(__dirname, 'ref.json'))); let bad = 0;
ref.forEach((r, k) => { const R = new E.Ring(H.rings[r.ring ?? k], r.rule ? H.meta.rules[r.rule] : H.meta.rule); let worst = 0; const C = H.meta.C;
  r.x.forEach((flat, t) => { const x = []; for (let i = 0; i < H.meta.N; i++) x.push(flat.slice(i * C, i * C + C));
    const o = R.step(x); o.forEach((v, i) => { worst = Math.max(worst, Math.abs(v - r.o[t][i])); }); });
  if (worst > 1e-3) bad++;
  console.log(`habituating ring ${H.meta.part} rule '${r.rule || 'hand curve'}' at ${r.m}x (${H.rings[r.ring ?? k].n} points): ${r.x.length} ticks, worst |JS - Python| ${worst.toExponential(2)}`); });
process.exit(bad ? 1 : 0);
