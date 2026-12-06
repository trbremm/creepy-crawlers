// node streamtest.mjs <n> [lead] [cc] [kp] [kd] [speed]: 10 games x 60 s of the streaming feeding game, hand brain, redesigned muscles
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const [n, lead, cc, kp, kd, spd] = [+process.argv[2], +(process.argv[3] ?? 0.4), +(process.argv[4] ?? 0.2), +(process.argv[5] ?? 40), +(process.argv[6] ?? 10), +(process.argv[7] ?? 0.3)];
let E = 0, Lo = 0, Pa = 0, C = 0, F = 0; const NG = +(process.env.NG || 10), s0 = +(process.env.S0 || 1);
for (let seed = s0; seed < s0 + NG; seed++) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const S = makeSim(mj, R, n, 'hand', 'hunt', 'musc24'); S.twoMouths = false; Object.assign(S, { lead, cc, kp, kd }); S.kick(seed); let last = -9, ph = -1;
  for (let t = 0; t < 3000; t++) {
    if (S.ball.filter(b => b.on).length < 3 && S.t - last > 2) { const side = r() < 0.5 ? -1 : 1; S.dropBall(side * 1.95, 0.8 + r() * 1.1, -side * spd); last = S.t; }
    S.step(); if (S.held >= 0 && ph < 0) C++; ph = S.held; }
  E += S.eaten; Lo += S.lost; Pa += S.passed; F += S.faded; S.free(); }
console.log(JSON.stringify({ n, lead, cc, kp, kd, spd, eaten: E, lost: Lo, passed: Pa, caught: C, faded: F }));
