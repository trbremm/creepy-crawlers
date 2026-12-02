const S = require('./sim.js'), R = require('./ref4.json');
const wrap = a => ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
for (const [k, r] of Object.entries(R)) {
  const env = new S.Crawler(6); let o = env.reset(r.a0); const c = new S.LegRule(r.theta, 'legf'); c.reset(env, r.phi0); let X = r.X0.slice(); const tr = []; let t;
  for (t = 0; t < 400; t++) {
    const cmd = Math.max(-1, Math.min(1, wrap(Math.atan2(r.T[1] - env.pos[1], r.T[0] - env.pos[0]) - env.th) / (Math.PI / 2)));
    const ex = X[0] - env.pos[0], ey = X[1] - env.pos[1], dist = Math.hypot(ex, ey), b = Math.atan2(ey, ex) - env.th, near = Math.max(0, Math.min(1, 1 - dist / 15));
    o = env.step(c.act(o, cmd, [Math.sin(b) * near, Math.cos(b) * near]));
    const fx = env.pos[0] - X[0], fy = env.pos[1] - X[1], d2 = Math.hypot(fx, fy), st = Math.min(3.5 * 0.02, d2); X = [X[0] + fx / Math.max(d2, 1e-9) * st, X[1] + fy / Math.max(d2, 1e-9) * st];
    if (t % 50 === 49) tr.push([env.pos[0], env.pos[1], env.th]);
    if (Math.hypot(env.pos[0] - X[0], env.pos[1] - X[1]) < 1.5) break;
  }
  let e = 0; tr.forEach((p, i) => p.forEach((v, j) => e = Math.max(e, Math.abs(v - r.trace[i][j]))));
  console.log(k, 'steps', t + 1, '(py', r.steps + ')', 'max diff', e.toExponential(2));
}
