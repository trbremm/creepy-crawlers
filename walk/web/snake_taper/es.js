global.window = global; require('/home/claude/crawlweb/rules.js'); const S = require('/home/claude/crawlweb/sim.js');
const TAPER = +(process.env.TAPER ?? 0.5), LAM = +(process.env.LAM ?? 0.4), SEED = +(process.env.SEED ?? 1), GENS = +(process.env.GENS ?? 120);
const NS = (process.env.NS || '8,12,20').split(',').map(Number);
const th0 = process.env.START ? JSON.parse(require('fs').readFileSync(process.env.START)) : window.RULES['steer_chain_seg_snake_12_2'].slice();
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
const orig = S.Chain.prototype.step;
S.Chain.prototype.step = function (act) { const n = this.n, tp = this.tp || 0; return orig.call(this, act.map((a, i) => [a[0] * (1 - tp * i / Math.max(1, n - 1)), a[1]])); };
function episode(th, n, seed, steps, tp) {
  let rs = seed; const rnd = () => (rs = (rs * 16807) % 2147483647) / 2147483647;
  const e = new S.Chain(n, 'snake'); e.tp = tp; const c = new S.SegRule(th); const r0 = Math.random; Math.random = rnd; c.reset(e); Math.random = r0;
  let T = [e.pos[0] + 15 * (rnd() - .5), e.pos[1] + 15 * (rnd() - .5)], prog = 0, jit = 0, prevH = e.th, got = 0, ce = e.centre(), dPrev = Math.hypot(T[0] - ce[0], T[1] - ce[1]), path = 0, pc = ce;
  for (let t = 0; t < steps; t++) {
    const want = Math.atan2(T[1] - e.pos[1], T[0] - e.pos[0]); const cm = Math.max(-1, Math.min(1, 1.2 * wrap(want - e.th)));
    e.step(c.act(e.obs(), cm, null)); const dh = wrap(e.th - prevH); jit += dh * dh; prevH = e.th;
    ce = e.centre(); path += Math.hypot(ce[0] - pc[0], ce[1] - pc[1]); pc = ce; const d = Math.hypot(T[0] - ce[0], T[1] - ce[1]); prog += dPrev - d; dPrev = d;
    if (d < 2) { got++; T = [ce[0] + 15 * (rnd() - .5), ce[1] + 15 * (rnd() - .5)]; dPrev = Math.hypot(T[0] - ce[0], T[1] - ce[1]); }
    if (!isFinite(ce[0])) return { f: -1e9 };
  }
  const sec = steps * S.C.DT, turn = Math.sqrt(jit / steps) / S.C.DT;
  return { f: prog / sec - LAM * turn, prog: prog / sec, turn, got, speed: path / sec, hz: Math.exp(th[0]) };
}
function fit(th, seeds, steps, tp) { let f = 0; for (const n of NS) for (const s of seeds) f += episode(th, n, s, steps, tp).f; return f; }
if (require.main === module) {
  let rs = SEED * 9973; const rnd = () => (rs = (rs * 16807) % 2147483647) / 2147483647; const gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(2 * Math.PI * rnd());
  let th = th0.slice(); const D = th.length, sig = 0.08, lr = 0.03, P = 16; const m = new Array(D).fill(0), v = new Array(D).fill(0); let b1 = 1, b2 = 1;
  for (let g = 0; g < GENS; g++) {
    const seeds = [1, 2].map(k => 1 + Math.floor(rnd() * 1e6)); const eps = [], fs = [];
    for (let p = 0; p < P; p++) { const ep = th.map(() => gauss()); eps.push(ep); fs.push(fit(th.map((x, i) => x + sig * ep[i]), seeds, 600, TAPER), fit(th.map((x, i) => x - sig * ep[i]), seeds, 600, TAPER)); }
    const order = fs.map((f, i) => [f, i]).sort((a, b) => a[0] - b[0]); const rk = new Array(fs.length); order.forEach(([, i], r) => rk[i] = r / (fs.length - 1) - 0.5);
    const gr = new Array(D).fill(0); for (let p = 0; p < P; p++) for (let i = 0; i < D; i++) gr[i] += (rk[2 * p] - rk[2 * p + 1]) * eps[p][i] / (P * sig);
    b1 *= 0.9; b2 *= 0.999; for (let i = 0; i < D; i++) { m[i] = 0.9 * m[i] + 0.1 * gr[i]; v[i] = 0.999 * v[i] + 0.001 * gr[i] * gr[i]; th[i] += lr * (m[i] / (1 - b1)) / (Math.sqrt(v[i] / (1 - b2)) + 1e-8); }
    if (g % 20 === 19 || g === GENS - 1) { const r = episode(th, 12, 777, 1500, TAPER); console.error(`seed ${SEED} gen ${g + 1}: prog ${r.prog.toFixed(2)} turn ${r.turn.toFixed(2)} got ${r.got} hz ${r.hz.toFixed(2)}`); }
  }
  require('fs').writeFileSync(`snake_${process.env.TAG||'a'}_s${SEED}.json`, JSON.stringify(th));
}
module.exports = { episode, th0 };
