const S = require('./sim.js'), R = require('./ref2.json');
const wrap = a => ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
for (const [k, r] of Object.entries(R)) {
  const env = new S.Crawler(r.legs); for (const d of r.dead) env.alive[d] = false; let o = env.reset(r.a0);
  const c = new S.LegRule(r.theta, r.kind); c.reset(env, r.phi0); const tr = [];
  for (let t = 0; t < 300; t++) {
    const b = wrap(Math.atan2(r.T[1] - env.pos[1], r.T[0] - env.pos[0]) - env.th), cmd = Math.max(-1, Math.min(1, b / (Math.PI / 2)));
    o = env.step(c.act(o, cmd)); if (t % 50 === 49) tr.push([env.pos[0], env.pos[1], env.th]);
  }
  let e = 0; tr.forEach((p, i) => p.forEach((v, j) => e = Math.max(e, Math.abs(v - r.trace[i][j]))));
  console.log(k.padEnd(36), 'final', tr[5].map(v => v.toFixed(3)).join(' '), ' max diff', e.toExponential(2));
}
