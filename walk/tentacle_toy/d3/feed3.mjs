// node d3/feed3.mjs <n>: 20 games x 60 s of the 3-D streaming feeding game
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim3 = (0, eval)(fs.readFileSync('core3.js', 'utf8') + ';makeSim3');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const n = +process.argv[2], DEPTH = +(process.env.DEPTH ?? 0.8); let E = 0, Lo = 0, C = 0, Pa = 0, Fa = 0, Dr = 0, X = 0; const t0 = Date.now();
for (let seed = 101; seed < 121; seed++) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const S = makeSim3(mj, R, n); S.kick(seed); let last = -9;
  for (let t = 0; t < 3000; t++) { if (S.ball.filter(b => b.on).length < 3 && S.t - last > 2) { const side = r() < 0.5 ? -1 : 1; const z = 0.8 + r() * 1.1; S.dropBall(side * 1.95, (r() * 2 - 1) * DEPTH, z, -side * 0.3); last = S.t; } S.step(); }
  E += S.eaten; Lo += S.lost; C += S.catches; Pa += S.passed; Fa += S.faded; Dr += S.dropped; X += S.crossT; S.free(); }
console.log(JSON.stringify({ n, depth: DEPTH, eaten: E, lost: Lo, score: E - 2 * Lo, caught: C, passed: Pa, faded: Fa, dropped: Dr, selfTouchPct: +(100 * X / 60000).toFixed(1), secPerGame: +((Date.now() - t0) / 20000).toFixed(2) }));
