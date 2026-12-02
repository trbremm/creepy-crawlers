const S = require('./sim.js'), R = require('./ref.json');
for (const [k, r] of Object.entries(R)) {
  let tr = [];
  if (r.kind) {
    const env = new S.Crawler(r.legs); for (const d of r.dead) env.alive[d] = false; let o = env.reset(r.a0);
    const c = new S.LegRule(r.theta, r.kind); c.reset(env, r.phi0);
    for (let t = 0; t < 300; t++) { o = env.step(c.act(o, 0)); if (t % 50 === 49) tr.push([env.pos[0], env.pos[1], env.th]); }
  } else {
    const env = new S.Chain(12, r.body); let o = env.reset(r.b0); const c = new S.SegRule(r.theta); c.reset(env, r.phi0);
    for (let t = 0; t < 300; t++) { o = env.step(c.act(o)); if (t % 50 === 49) { const ce = env.centre(); tr.push([ce[0], ce[1], env.th]); } }
  }
  let e = 0; tr.forEach((p, i) => p.forEach((v, j) => e = Math.max(e, Math.abs(v - r.trace[i][j]))));
  console.log(k.padEnd(40), 'final', tr[tr.length - 1].map(v => v.toFixed(4)).join(' '), ' max diff', e.toExponential(2));
}
