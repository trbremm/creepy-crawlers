// node knottest.mjs <n> <self 0|1> <kpost>: 20 games x 60 s, streaming feeding game; eaten, knocked away, % of time crossed over itself
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const [n, self, kpost] = [+process.argv[2], +process.argv[3], +process.argv[4]];
let E = 0, Lo = 0, X = 0, T = 0; const t0 = Date.now();
for (let seed = 101; seed < 121; seed++) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const S = makeSim(mj, R, n, 'hand', 'hunt', 'musc24', { selfCollide: !!self }); S.twoMouths = false; S.kpost = kpost; S.kick(seed); let last = -9;
  for (let t = 0; t < 3000; t++) { if (S.ball.filter(b => b.on).length < 3 && S.t - last > 2) { const side = r() < 0.5 ? -1 : 1; S.dropBall(side * 1.95, 0.8 + r() * 1.1, -side * 0.3); last = S.t; } S.step(); }
  E += S.eaten; Lo += S.lost; X += S.crossT; T += 3000; S.free(); }
console.log(JSON.stringify({ n, self, kpost, eaten: E, lost: Lo, score: E - 2 * Lo, crossedPct: +(100 * X / T).toFixed(1), sec: Math.round((Date.now() - t0) / 1000) }));
