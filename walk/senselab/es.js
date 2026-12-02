'use strict';
const { Brain, run, rngf, gauss } = require('./world.js'), fs = require('fs');
const [name, cfgS, seedS] = process.argv.slice(2), cfg = JSON.parse(cfgS), seed = +seedS;
const GENS = +(process.env.GENS || 200), POP = +(process.env.POP || 32), K = +(process.env.K || 4), NFOOD = +(process.env.NFOOD || 30), SIG = 0.1, LR = 0.05;
const br = new Brain(cfg), r = rngf(seed * 101 + 3); let th = br.init(r); const m = th.map(() => 0), v = th.map(() => 0);
const ropt = { nfood: NFOOD, secs: 30, predator: cfg.nopred ? false : true, memory: !cfg.nomem };
const t0 = Date.now(); let ties = null;
for (let g = 1; g <= GENS; g++) {
  const E = [], F = [];
  for (let p = 0; p < POP / 2; p++) { const e = th.map(() => gauss(r)); E.push(e); for (const s of [1, -1]) { const c = th.map((x, j) => x + s * SIG * e[j]); let f = 0; for (let k = 0; k < K; k++) f += run(br, c, g * 1000 + k + seed * 1e6, ropt).fit; F.push(f / K); } }
  if (g <= 5) { const z = F.filter(f => f === F[0]).length; ties = (ties || 0) + z / F.length / 5; }
  const N = F.length, ord = [...F.keys()].sort((a, b) => F[a] - F[b]), rk = []; ord.forEach((i, q) => rk[i] = q / (N - 1) - 0.5);
  for (let j = 0; j < th.length; j++) { let gr = 0; for (let q = 0; q < POP / 2; q++) gr += (rk[2 * q] - rk[2 * q + 1]) * E[q][j]; gr /= N * SIG;
    m[j] = 0.9 * m[j] + 0.1 * gr; v[j] = 0.999 * v[j] + 0.001 * gr * gr; th[j] += LR * (m[j] / (1 - 0.9 ** g)) / (Math.sqrt(v[j] / (1 - 0.999 ** g)) + 1e-8); }
}
function test(opt) { opt = Object.assign({ memory: !cfg.nomem }, opt); let e = 0, al = 0, ca = 0, to = 0; const n = 30; for (let s = 0; s < n; s++) { const q = run(br, th, 900000 + s, Object.assign({ secs: 60, predator: !cfg.nopred }, opt)); e += q.eaten; al += q.alive; ca += q.caught; to += q.touch; }
  return { fpm: +(60 * e / al).toFixed(2), caught: +(ca / n).toFixed(2), touch: +(to / n).toFixed(3) }; }
const res = { name, cfg, seed, n: br.n, secs: (Date.now() - t0) / 1000, ties5: ties,
  rich: test({ nfood: 30 }), sparse: test({ nfood: 14 }), nopred: test({ nfood: 30, predator: false }),
  memoff: test({ nfood: 30, memory: false }), selfoff: (cfg.vib || cfg.vibsum || cfg.vibfear) ? test({ nfood: 30, selfNoise: false }) : null,
  h0: cfg.hunger ? test({ nfood: 30, clamp: { hunger: 0 } }) : null, h1: cfg.hunger ? test({ nfood: 30, clamp: { hunger: 1 } }) : null,
  f0: cfg.fear ? test({ nfood: 30, clamp: { fear: 0 } }) : null, theta: th };
fs.mkdirSync('res', { recursive: true }); fs.writeFileSync(`res/${name}_${seed}.json`, JSON.stringify(res));
console.log(name, seed, 'rich', JSON.stringify(res.rich), 'sparse', JSON.stringify(res.sparse), 'ties', ties.toFixed(2), res.secs.toFixed(0) + 's');
