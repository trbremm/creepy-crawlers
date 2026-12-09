// Checks the browser brain (docs/decide/brain.js) against Python (decide/export_js.py reference rows): node decide/toy_test.js
const path = require('path'); global.window = {}; require(path.join(__dirname, '..', 'docs', 'decide', 'decide_parts.js'));
const P = window.DECIDE_PARTS, {Brain} = require(path.join(__dirname, '..', 'docs', 'decide', 'brain.js'));
let worst = 0;
for (const ref of P.ref) {
  const b = new Brain(P, ref.seed, 'trained', ref.latch, ref.drives === 'chain' ? 'chain' : 'body'); let e = {a: 0, s: 0, gf: 0, gr: 0, fear: 0, held: 0, dh: 0, df: 0};
  for (const r of ref.rows) {
    const o = b.step({fe: r.fe, se: r.se, hunger: r.h, fatigue: r.f, speed: r.v, ate: r.ate, alive: r.al}), L = b.last;
    const d = {a: Math.hypot(o.arrow[0] - r.a[0], o.arrow[1] - r.a[1]), s: Math.abs(o.speed - r.s), gf: Math.abs(L.gf - r.gf), gr: Math.abs(L.gr - r.gr), fear: Math.abs(L.fear - r.fear), held: Math.abs(L.held - r.held), dh: Math.abs(L.hunger - r.dh), df: Math.abs(L.fatigue - r.df)};
    for (const k in d) e[k] = Math.max(e[k], d[k]);
  }
  console.log(`seed ${ref.seed} latch ${ref.latch} drives ${ref.drives}: max |JS - Python| over ${ref.rows.length} ticks`, Object.fromEntries(Object.entries(e).map(([k, v]) => [k, v.toExponential(1)])));
  worst = Math.max(worst, ...Object.values(e));
}
console.log('worst', worst.toExponential(1), worst < 1e-3 ? 'OK' : 'MISMATCH');
