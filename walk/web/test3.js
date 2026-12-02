const S = require('./sim.js'), R = require('./ref3.json');
for (const [k, r] of Object.entries(R)) {
  const env = new S.Crawler(r.n); let o = env.reset(r.a0); const c = new S.LegRule(r.legs, 'legg'); c.reset(env, r.phi0); const br = new S.Brain(r.brain); const tr = []; let touch = 0;
  for (let t = 0; t < 300; t++) { const u = br.act(S.brainSenses(env.pos, env.th, r.T, r.obs)); o = env.step(c.act(o, u)); const [p, hit] = S.pushOut(env.pos, r.obs); env.pos = p; touch += hit; if (t % 50 === 49) tr.push([env.pos[0], env.pos[1], env.th]); }
  let e = 0; tr.forEach((p, i) => p.forEach((v, j) => e = Math.max(e, Math.abs(v - r.trace[i][j]))));
  console.log(k, 'touch', touch, '(py', r.touch + ')', 'max diff', e.toExponential(2));
}
