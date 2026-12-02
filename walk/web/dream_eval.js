global.performance = require('perf_hooks').performance;
const S = require('./sim.js'), D = require('./learner.js'); global.window = {}; require('./rules.js'); const R = window.RULES;
const wrap = a => ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
const [n, deadS] = [+process.argv[2], process.argv[3] || ''], dead = deadS.split(',').filter(Boolean).map(Number);
const alive = Array.from({ length: n }, (_, i) => !dead.includes(i));
function food(th) { let e = 0; for (let rep = 0; rep < 5; rep++) { const env = new S.Crawler(n); let o = env.reset(); dead.forEach(d => env.alive[d] = false); const c = new S.LegRule(th, 'legg'); c.reset(env);
  const sp = () => { const a = env.th + (Math.random() * 2 - 1) * Math.PI, r = 5 + Math.random() * 5; return [env.pos[0] + r * Math.cos(a), env.pos[1] + r * Math.sin(a)]; }; let f = sp();
  for (let t = 0; t < 3000; t++) { const cmd = Math.max(-1, Math.min(1, wrap(Math.atan2(f[1] - env.pos[1], f[0] - env.pos[0]) - env.th) / (Math.PI / 2))); o = env.step(c.act(o, cmd)); if (Math.hypot(f[0] - env.pos[0], f[1] - env.pos[1]) < 0.9) { e++; f = sp(); } } } return e / 5; }
const base = food(R.target_legg_6_3); let line = `n=${n} dead=[${deadS}]  food/min trained ${base.toFixed(1)}  after 20 s of dreaming (3 dreamers):`;
for (let s = 0; s < 3; s++) { const d = new D(S, R.target_legg_6_3, 'legg', n, alive); const t0 = Date.now(); while (Date.now() - t0 < 20000) d.work(50);
  line += `  ${food(d.inUse).toFixed(1)} (imagined ${d.score0.toFixed(1)}->${d.scoreUse.toFixed(1)}, ${d.gen} gens)`; }
console.log(line);
