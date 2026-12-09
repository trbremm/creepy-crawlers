// Checks the browser brain (docs/decide/brain.js) against Python (decide/export_js.py reference rows): node decide/toy_test.js
const path = require('path'); global.window = {}; require(path.join(__dirname, '..', 'docs', 'decide', 'decide_parts.js'));
const P = window.DECIDE_PARTS, {Brain} = require(path.join(__dirname, '..', 'docs', 'decide', 'brain.js'));
let worst = 0;
for (const ref of P.ref) {
  const b = new Brain(P, ref.seed, ref.arm === 'dial' ? 'dial' : 'trained', ref.latch, ref.drives === 'chain' ? 'chain' : 'body'); let e = {a: 0, s: 0, gf: 0, gr: 0, fear: 0, held: 0, dh: 0, df: 0};
  let n = 0, flips = 0;
  for (const r of ref.rows) {
    n++; if (b.dial) b.dial.force = r.dd;           // the dial's tick is a threshold: follow Python's tick, count where JS alone would differ
    const o = b.step({fe: r.fe, se: r.se, hunger: r.h, fatigue: r.f, speed: r.v, ate: r.ate, alive: r.al}), L = b.last;
    const d = {a: Math.hypot(o.arrow[0] - r.a[0], o.arrow[1] - r.a[1]), s: Math.abs(o.speed - r.s), gf: Math.abs(L.gf - r.gf), gr: Math.abs(L.gr - r.gr), fear: Math.abs(L.fear - r.fear), held: Math.abs(L.held - r.held), dh: Math.abs(L.hunger - r.dh), df: Math.abs(L.fatigue - r.df)};
    for (const k in d) e[k] = Math.max(e[k], d[k]);
    if (b.dial && b.dial.own !== r.dd) flips++;
  }
  if (b.dial) console.log(`  dial ticks JS alone would take differently: ${flips} of ${n} (near-ties at the threshold)`);
  console.log(`seed ${ref.seed} ${ref.arm === 'dial' ? 'dial' : 'gates'} latch ${ref.latch} drives ${ref.drives}: max |JS - Python| over ${n} ticks`, Object.fromEntries(Object.entries(e).map(([k, v]) => [k, v.toExponential(1)])));
  worst = Math.max(worst, ...Object.values(e));
}
console.log('worst', worst.toExponential(1), worst < 1e-3 ? 'OK' : 'MISMATCH');
