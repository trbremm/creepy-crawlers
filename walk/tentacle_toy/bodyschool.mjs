// Body school in imagination: the segment cell learns what a 2-number command means, with no target at all.
// Command (on the nerve socket): lean in [-1, 1] -> base joint 1.1 * lean rad; curl in [-1, 1] -> every other joint 0.9 * curl rad.
// The base cell is told it is the base (loc = [1, 0]; others [0, 0]). Episode: 2 commands x 1.5 s; score = - mean |q - q*| (rad) over the
// last 1 s of each. From a fresh random cell. ES 4 antithetic pairs, sigma 0.05, lr 0.05; keep-if-better every 20 gens on 16 fresh runs.
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const n = 8, seed = +process.argv[2], GENS = +process.argv[3], SIG = 0.05, LR = 0.05;
let s = seed * 4093 + 7; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd());
const NI = 20, H = 12, NO = 8; const th0 = [...Array.from({ length: NI * H }, () => gauss() * 0.4), ...new Array(H).fill(0), ...Array.from({ length: NO * H }, () => gauss() * 0.3), ...new Array(NO).fill(0)];
const S = makeSim(mj, { ...R, theta: { ...R.theta, x: th0 } }, n, 'x', 'follow');
const want = (c, k) => k === 0 ? 1.1 * c[0] : 0.9 * c[1];
function episode(th, es, C) {
  let z = es >>> 0; const rr = () => { z = (z * 1664525 + 1013904223) >>> 0; return z / 4294967296; };
  const cs = C || [0, 1].map(() => [rr() * 2 - 1, rr() * 2 - 1]);
  S.setTheta(th); S.reset(es); let sum = 0, c = 0;
  for (const cm of cs) { S.cmd = cm; for (let k = 0; k < 75; k++) { S.step(); if (k >= 25) { let e = 0; for (let j = 0; j < n; j++) e += Math.abs(S.d.qpos[j] - want(cm, j)); sum += e / n; c++; } } }
  return -sum / c;
}
function practice(th) { let sc = 0; for (let k = 0; k < 16; k++) sc += episode(th, 200000 + ((rnd() * 1e9) | 0) % 100000); return sc / 16; }
function test(th) { let e = 0, c = 0; for (const l of [-0.8, 0, 0.8]) for (const cu of [-0.9, -0.4, 0, 0.4, 0.9]) { e += -episode(th, 55 + c, [[l, cu], [l, cu]]); c++; } return (e / c).toFixed(3) + ' rad'; }
let th = th0.slice(), champ = th0.slice(); const t0 = Date.now(); console.log('body school seed', seed, 'start test (mean joint error):', test(th));
for (let g = 1; g <= GENS; g++) {
  const grad = new Array(th.length).fill(0), es = (rnd() * 1e9) | 0;
  for (let p = 0; p < 4; p++) { const eps = th.map(() => gauss()); const a = episode(th.map((v, i) => v + SIG * eps[i]), es + p), b = episode(th.map((v, i) => v - SIG * eps[i]), es + p);
    for (let i = 0; i < th.length; i++) grad[i] += (a - b) * eps[i]; }
  th = th.map((v, i) => v + LR * grad[i] / (8 * SIG));
  if (g % 20 === 0) { const ss = s, a = practice(th); s = ss; const b = practice(champ); if (a > b + 0.005) champ = th.slice(); else th = champ.slice();
    if (g % 100 === 0) { console.log('gen', g, 'champion test:', test(champ), ((Date.now() - t0) / 1000).toFixed(0) + ' s'); fs.writeFileSync(`body_${seed}.json`, JSON.stringify(champ)); } }
}
fs.writeFileSync(`body_${seed}.json`, JSON.stringify(champ));
