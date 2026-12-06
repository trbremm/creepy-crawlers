// Aiming school in imagination: a small lobe (7 -> 8 -> 2, 82 numbers) turns the target into the body cell's command; body cell frozen.
// Inputs: target from the base (x/L, z/L), tip minus target (x/L, z/L), its own last command (2), 1. Same reach lesson and test as reachdream.
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const bodyFile = process.argv[2], seed = +process.argv[3], GENS = +process.argv[4], SIG = 0.05, LR = 0.05, L = 1.6;
let s = seed * 6007 + 3; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd());
const body = JSON.parse(fs.readFileSync(bodyFile)), S = makeSim(mj, { ...R, theta: { ...R.theta, b: body } }, 8, 'b', 'follow');
const HI = 7, HH = 8; const lob0 = [...Array.from({ length: HI * HH }, () => gauss() * 0.4), ...new Array(HH).fill(0), ...Array.from({ length: 2 * HH }, () => gauss() * 0.3), 0, 0];
function lobe(w, X) { const h = []; for (let a = 0; a < HH; a++) { let v = w[HI * HH + a]; for (let k = 0; k < HI; k++) v += w[a * HI + k] * X[k]; h.push(Math.tanh(v)); }
  const o = []; const j = HI * HH + HH; for (let b = 0; b < 2; b++) { let v = w[j + 2 * HH + b]; for (let a = 0; a < HH; a++) v += w[j + b * HH + a] * h[a]; o.push(Math.tanh(v)); } return o; }
const tgtFrom = (r, a) => [r * Math.sin(a), Math.min(2.05, 2.2 - r * Math.cos(a))];
function episode(w, es, T) {
  let z = es >>> 0; const rr = () => { z = (z * 1664525 + 1013904223) >>> 0; return z / 4294967296; };
  const tg = T || [0, 1].map(() => tgtFrom(0.3 + 1.25 * rr(), (rr() * 2 - 1) * 1.4));
  S.reset(es); let sum = 0, c = 0, cmd = [0, 0];
  for (const t of tg) { S.tgt = t; for (let k = 0; k < 75; k++) { const tip = S.P[8]; cmd = lobe(w, [t[0] / L, (t[1] - 2.2) / L, (tip[0] - t[0]) / L, (tip[1] - t[1]) / L, cmd[0], cmd[1], 1]); S.cmd = cmd; S.step(); if (k >= 25) { sum += S.dist; c++; } } }
  return -sum / c;
}
function practice(w) { let sc = 0; for (let k = 0; k < 16; k++) sc += episode(w, 300000 + ((rnd() * 1e9) | 0) % 100000); return sc / 16; }
function test(w) { const out = []; for (const r of [0.4, 0.8, 1.2, 1.45]) { let e = 0; for (const a of [-1.2, -0.6, 0, 0.6, 1.2]) for (const sd of [11, 12, 13]) e += -episode(w, sd, [tgtFrom(r, a), tgtFrom(r, a)]); out.push(Math.round(e / 15 * 100)); } return out.join('/') + ' cm'; }
let w = lob0.slice(), champ = lob0.slice(); const t0 = Date.now(); console.log('aim school', bodyFile, 'seed', seed, 'start test:', test(w));
for (let g = 1; g <= GENS; g++) {
  const grad = new Array(w.length).fill(0), es = (rnd() * 1e9) | 0;
  for (let p = 0; p < 4; p++) { const eps = w.map(() => gauss()); const a = episode(w.map((v, i) => v + SIG * eps[i]), es + p), b = episode(w.map((v, i) => v - SIG * eps[i]), es + p);
    for (let i = 0; i < w.length; i++) grad[i] += (a - b) * eps[i]; }
  w = w.map((v, i) => v + LR * grad[i] / (8 * SIG));
  if (g % 20 === 0) { const ss = s, a = practice(w); s = ss; const b = practice(champ); if (a > b + 0.01) champ = w.slice(); else w = champ.slice();
    if (g % 100 === 0) { console.log('gen', g, 'champion test:', test(champ), ((Date.now() - t0) / 1000).toFixed(0) + ' s'); fs.writeFileSync(`aim_${bodyFile.replace('.json', '')}_${seed}.json`, JSON.stringify(champ)); } }
}
