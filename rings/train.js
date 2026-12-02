// Train one living-ring rule (pupil or dish) with evolution strategies on random synthetic scenes.
// node train.js <pupil|dish> <seed> [gens]
'use strict';
const S = require('./sim.js'), fs = require('fs');
const [which, seedS, gensS] = process.argv.slice(2), seed = +seedS, GENS = +(gensS || 250), POP = 48, K = 12, SIG = 0.08, LR = 0.04, T = 10;
const r = S.rngf(seed * 7777 + (which === 'dish' ? 3 : 1));
let th = Array.from({ length: S.NPAR }, () => S.gauss(r) * 0.3);
const m = th.map(() => 0), v = th.map(() => 0);
const rad = (ring, sc) => (which === 'dish' ? sc.w.rDish * sc.w.pxPerUnit : 22) * ring.scale;
function evalRule(th, scenes, opt = {}) {
  let L = 0;
  for (const sc of scenes) {
    const ring = new S.ContourRing(32), tr = sc.st[which]; ring.start(sc.pred[which], ...sc.pred[which + 'C']);
    let mid = 0;
    for (let t = 0; t < T; t++) { ring.step(sc.img, th, opt); if (t === 3) mid = Math.hypot(ring.cx - tr.x, ring.cy - tr.y) + Math.abs(rad(ring, sc) - tr.r); }
    const e = Math.hypot(ring.cx - tr.x, ring.cy - tr.y) + Math.abs(rad(ring, sc) - tr.r);
    L += Math.min(20, e) + 0.3 * Math.min(20, mid);
  }
  return L / scenes.length;
}
function scenes(n, rr) { const out = []; for (let i = 0; i < n; i++) { const sc = S.randomHScene(rr); sc.img = S.render(sc.st); out.push(sc); } return out; }
const t0 = Date.now();
for (let g = 1; g <= GENS; g++) {
  const sc = scenes(K, r), E = [], F = [];
  for (let p = 0; p < POP / 2; p++) { const e = th.map(() => S.gauss(r)); E.push(e); for (const s of [1, -1]) F.push(-evalRule(th.map((x, j) => x + s * SIG * e[j]), sc)); }
  const N = F.length, ord = [...F.keys()].sort((a, b) => F[a] - F[b]), rk = []; ord.forEach((i, q) => rk[i] = q / (N - 1) - 0.5);
  for (let j = 0; j < th.length; j++) { let gr = 0; for (let q = 0; q < POP / 2; q++) gr += (rk[2 * q] - rk[2 * q + 1]) * E[q][j]; gr /= N * SIG; m[j] = 0.9 * m[j] + 0.1 * gr; v[j] = 0.999 * v[j] + 0.001 * gr * gr; th[j] += LR * (m[j] / (1 - 0.9 ** g)) / (Math.sqrt(v[j] / (1 - 0.999 ** g)) + 1e-8); }
  if (g % 50 === 0) console.error(which, seed, 'gen', g, 'loss', evalRule(th, sc).toFixed(2), ((Date.now() - t0) / 1000).toFixed(0) + 's');
}
// test on fixed scenes: centre and radius error, calibration vs ring vs ablations
const test = scenes(300, S.rngf(424242 + (which === 'dish' ? 1 : 0)));
function errs(th, opt, useCal) {
  const ec = [], er = [];
  for (const sc of test) { const tr = sc.st[which], c = sc.pred[which + 'C'], r0 = which === 'dish' ? sc.w.rDish * sc.w.pxPerUnit : 22;
    if (useCal) { ec.push(Math.hypot(c[0] - tr.x, c[1] - tr.y)); er.push(Math.abs(r0 - tr.r)); continue; }
    const ring = new S.ContourRing(32); ring.start(sc.pred[which], ...c); for (let t = 0; t < T; t++) ring.step(sc.img, th, opt); ec.push(Math.hypot(ring.cx - tr.x, ring.cy - tr.y)); er.push(Math.abs(rad(ring, sc) - tr.r)); }
  const q = (a, f) => { const s = a.slice().sort((x, y) => x - y); return +s[Math.floor(f * (s.length - 1))].toFixed(2); };
  return { centre_med: q(ec, 0.5), centre_p90: q(ec, 0.9), radius_med: q(er, 0.5), radius_p90: q(er, 0.9) };
}
const out = { which, seed, gens: GENS, secs: (Date.now() - t0) / 1000, calibration: errs(null, {}, true), ring: errs(th, {}), no_neighbours: errs(th, { noNeighbours: true }), no_confidence: errs(th, { noConfidence: true }), theta: th };
fs.writeFileSync(`hrule_${which}_${seed}.json`, JSON.stringify(out));
console.log(which, seed, JSON.stringify({ calibration: out.calibration, ring: out.ring, no_neighbours: out.no_neighbours, no_confidence: out.no_confidence }), out.secs.toFixed(0) + 's');
