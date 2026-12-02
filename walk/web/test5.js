const S = require('./sim.js'), R = require('./ref5.json');
for (const [k, r] of Object.entries(R)) {
  const env = new S.Crawler(r.n); env.bscale = true; let o = env.reset(r.a0); const c = new S.LegRule(r.theta, 'leg'); c.reset(env, r.phi0); const tr = [];
  for (let t = 0; t < 300; t++) { o = env.step(c.act(o, 0)); if (t % 50 === 49) tr.push([env.pos[0], env.pos[1], env.th]); }
  let e = 0; tr.forEach((p, i) => p.forEach((v, j) => e = Math.max(e, Math.abs(v - r.trace[i][j])))); console.log(k, 'x', env.pos[0].toFixed(2), 'max diff', e.toExponential(2));
}
