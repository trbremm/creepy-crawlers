// node docs/catalog/twist_check.js : the page's twist multiplier (twist.js) against Python (library/export_twistdemo.py -> library/results/twist_ref.json)
const T = require('./twist.js'), R = require('../../library/results/twist_ref.json');
for (const [n, arr] of Object.entries(R.arrows)) { const g = new T.NAngle(n); let e = 0; R.b.forEach((b, t) => { const u = g.step(b); e = Math.max(e, Math.abs(u[0] - arr[t][0]), Math.abs(u[1] - arr[t][1])); }); console.log(`${n}: max arrow diff over ${R.b.length} ticks ${e.toExponential(2)}`); }
const g1 = new T.NAngle(R.chain.n1), g2 = new T.NAngle(R.chain.n2); let ap = R.a[0], abp = 0, e1 = 0, e2 = 0, err = 0;
R.b.forEach((b, t) => { const u1 = g1.step(b), u2 = g2.step(R.c[t]); const al = t ? R.a[t - 1] : R.a[0], ab = T.turn([al, 0], u1)[0], abl = t ? abp : ab, abc = T.turn([abl, 0], u2)[0]; abp = ab;
  e1 = Math.max(e1, Math.abs(ab - R.chain.ab[t])); e2 = Math.max(e2, Math.abs(abc - R.chain.abc[t]));
  if (t >= 12) { const exact = R.a[t - 2] * R.b[t - 2] * R.c[t - 1]; /* each angle part answers one tick late, and a·b waits one tick for c */ err += (abc - exact) ** 2; } });
console.log(`chain ${R.chain.n1} + ${R.chain.n2}: a·b max diff ${e1.toExponential(2)}, a·b·c max diff ${e2.toExponential(2)}; RMSE of a·b·c against the exact product (ticks 12+): ${Math.sqrt(err / (R.b.length - 12)).toFixed(3)}`);
