const S = require('./sim.js'); global.window = {}; require('./rules.js'); const R = window.RULES;
const wrap = a => ((a + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
const [mode, lc] = [process.argv[2], process.argv[3] === 'local'];
let line = mode + (lc ? ' local' : ' head ') + ':';
for (const n of [12, 24, 40, 60, 80]) {
  let es = [];
  for (let rep = 0; rep < 6; rep++) {
    const env = new S.Milli(n); let o = env.reset(); const c = new S.LegRule(R.target_legg_6_3, 'legg'); c.reset(env);
    const spawn = () => { const a = env.th + (Math.random() * 2 - 1) * Math.PI, r = 5 + Math.random() * 5; return [env.pos[0] + r * Math.cos(a), env.pos[1] + r * Math.sin(a)]; };
    let f = spawn(), e = 0;
    for (let t = 0; t < 3000; t++) {
      const cmd = Math.max(-1, Math.min(1, wrap(Math.atan2(f[1] - env.pos[1], f[0] - env.pos[0]) - env.th) / (Math.PI / 2)));
      const lcmd = mode === 'body' ? 0 : (lc ? env.localCmd(f) : cmd);
      o = env.step(c.act(o, lcmd), mode === 'legs' ? 0 : cmd); if (Math.hypot(f[0] - env.pos[0], f[1] - env.pos[1]) < 0.9) { e++; f = spawn(); }
    }
    es.push(e);
  }
  es.sort((a, b) => a - b); line += `  ${n}: ${(es.reduce((a, b) => a + b) / 6).toFixed(1)} [${es[0]}-${es[5]}]`;
}
console.log(line);
