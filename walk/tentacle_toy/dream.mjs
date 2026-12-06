// Offline check of "imagination" for the tentacle: ES on imagined copies, starting from reach cell seed 3, lesson = carry a ball stuck
// to the tip up to the mouth (grip reflex on, as in the toy). Budget like a browser: POP 8 (4 antithetic pairs), 1 episode of 4 s each.
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const n = +(process.argv[2] || 8), seed = +(process.argv[3] || 1), GENS = +(process.argv[4] || 60), POP = 8, SIG = 0.03, LR = 0.02, TMAX = 12;
let s = seed * 104729; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }, gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(6.2832 * rnd());
const R2 = { ...R, theta: { ...R.theta, dream: R.theta.seed3.slice() } }, S = makeSim(mj, R2, n, 'dream', 'hunt'), th0 = R.theta.seed3.slice();
function episode(th, es) {   // score = best moment: closest the ball came to the mouth (m, negative), +1 if eaten
  S.setTheta(th); S.reset(es); S.stickBall(); let best = -9;
  for (let t = 0; t < 200; t++) { S.step(); if (S.eaten) return 1; const b = S.ball.find(b => b.on); if (!b || S.held < 0) break; best = Math.max(best, -Math.hypot(b.x - S.MOUTH[0], b.z - S.MOUTH[1])); }
  return best;
}
function practice(th) { let sc = 0; for (let k = 0; k < 16; k++) sc += episode(th, 500000 + ((rnd() * 1e9) | 0) % 100000); return sc / 16; }
function test(th) { let sc = 0, e = 0; for (let k = 0; k < 20; k++) { const v = episode(th, 900000 + k); sc += v; e += v === 1; } return [(sc / 20).toFixed(3), e]; }
let th = th0.slice(), champ = th0.slice(), champS = -9; const t0 = Date.now(); console.log('start', n, 'segments, seed', seed, 'test (mean best score, eaten of 20):', test(th).join(' '));
for (let g = 1; g <= GENS; g++) {
  const grad = new Array(th.length).fill(0), es = (rnd() * 1e9) | 0;
  for (let p = 0; p < POP / 2; p++) { const eps = th.map(() => gauss()); const plus = episode(th.map((v, i) => v + SIG * eps[i]), es + p), minus = episode(th.map((v, i) => v - SIG * eps[i]), es + p);
    for (let i = 0; i < th.length; i++) grad[i] += (plus - minus) * eps[i]; }
  let cand = th.map((v, i) => v + LR * grad[i] / (POP * SIG));
  th = cand;
  if (g % 20 == 0) {   // keep a change only if it does better on fresh practice runs (both judged on the same fresh runs)
    const ss = s, a = practice(th); s = ss; const b = practice(champ);
    if (a > b + 0.02) { champ = th.slice(); champS = a; } else th = champ.slice();
    if (g % 100 == 0) console.log('gen', g, 'champion test:', test(champ).join(' '), ((Date.now() - t0) / 1000).toFixed(0) + ' s');
  }
}
fs.writeFileSync(`dream_${n}_${seed}.json`, JSON.stringify(champ));
