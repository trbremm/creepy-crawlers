// Imagination for reaching near AND far: ES on an imagined copy, starting from a reach cell. Lesson: 2 targets of 1.5 s each,
// spread from 0.3 m to full length (angle up to 1.4 rad from straight down, never above 2.05 m). Score = - mean tip distance over the
// last 1 s of each target. Keep-if-better every 20 gens on the same 16 fresh practice runs (+1 cm margin).
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const n = +process.argv[2], start = process.argv[3], seed = +process.argv[4], GENS = +process.argv[5], LR = +(process.argv[6] || 0.02);
let s = seed * 7477 + 1; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd());
const S = makeSim(mj, R, n, start, 'follow'), th0 = R.theta[start].slice();
function tgtFrom(r, a) { return [r * Math.sin(a), Math.min(2.05, 2.2 - r * Math.cos(a))]; }
function episode(th, es, T) {
  let z = es >>> 0; const rr = () => { z = (z * 1664525 + 1013904223) >>> 0; return z / 4294967296; };
  const tg = T || [0, 1].map(() => tgtFrom(0.3 + 1.25 * rr(), (rr() * 2 - 1) * 1.4));
  S.setTheta(th); S.reset(es); let sum = 0, c = 0;
  for (const t of tg) { S.tgt = t; for (let k = 0; k < 75; k++) { S.step(); if (k >= 25) { sum += S.dist; c++; } } }
  return -sum / c;
}
function practice(th) { let sc = 0; for (let k = 0; k < 16; k++) sc += episode(th, 300000 + ((rnd() * 1e9) | 0) % 100000); return sc / 16; }
function test(th) { const out = []; for (const r of [0.4, 0.8, 1.2, 1.45]) { let e = 0; for (const a of [-1.2, -0.6, 0, 0.6, 1.2]) for (const sd of [1, 2]) e += -episode(th, 777 + sd, [tgtFrom(r, a), tgtFrom(r, a)]); out.push(Math.round(e / 10 * 100)); } return out.join('/') + ' cm'; }
let th = th0.slice(), champ = th0.slice(); const t0 = Date.now();
console.log(n, start, 'seed', seed, 'lr', LR, 'start test (cm at 0.4/0.8/1.2/1.45 m):', test(th));
for (let g = 1; g <= GENS; g++) {
  const grad = new Array(th.length).fill(0), es = (rnd() * 1e9) | 0;
  for (let p = 0; p < 4; p++) { const eps = th.map(() => gauss()); const a = episode(th.map((v, i) => v + 0.03 * eps[i]), es + p), b = episode(th.map((v, i) => v - 0.03 * eps[i]), es + p);
    for (let i = 0; i < th.length; i++) grad[i] += (a - b) * eps[i]; }
  th = th.map((v, i) => v + LR * grad[i] / (8 * 0.03));
  if (g % 20 === 0) { const ss = s, a = practice(th); s = ss; const b = practice(champ); if (a > b + 0.01) champ = th.slice(); else th = champ.slice();
    if (g % 100 === 0) console.log('gen', g, 'champion test:', test(champ), ((Date.now() - t0) / 1000).toFixed(0) + ' s'); }
}
fs.writeFileSync(`rdream_${n}_${start}_${seed}.json`, JSON.stringify(champ));
