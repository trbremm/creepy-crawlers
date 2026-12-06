import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
let MX = 0.32, MZ = 1.88; function spot(r) { for (;;) { const x = (r() * 2 - 1) * 1.1, z = 0.75 + r() * 1.1; if (Math.hypot(Math.abs(x) - MX, z - MZ) > 0.35 && Math.hypot(x, z - 2.2) < 1.45 && Math.hypot(x, z - 2.2) > 0.5) return [x, z]; } }
const n = +process.argv[2], rule = process.argv[3], mx = +(process.argv[4] || 0.32), mz = +(process.argv[5] || 1.88); let drops = 0; MX = mx; MZ = mz; let E = 0, C = 0, side = [0, 0], sideE = [0, 0];
const s0 = +(process.argv[6] || 1); for (let seed = s0; seed < s0 + 10; seed++) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const S = makeSim(mj, R, n, 'hand', 'hunt', 'musc24'); S.crossFix = true; S.twoMouths = rule !== 'right'; S.mouthRule = rule; S.MOUTHS = [[mx, mz], [-mx, mz]]; S.MOUTH = S.MOUTHS[0]; S.kick(seed); for (let i = 0; i < 3; i++) S.dropBall(...spot(r)); let ph = -1, pe = 0, cs = 0;
  for (let t = 0; t < 3000; t++) { S.step(); if (S.held >= 0 && ph < 0) { C++; cs = S.ball[S.held].x > 0 ? 0 : 1; side[cs]++; } if (S.eaten > pe) { sideE[cs]++; pe = S.eaten; } if (ph >= 0 && S.held < 0 && S.eaten === pe) drops++; ph = S.held; if (S.ball.filter(b => b.on).length < 3) S.dropBall(...spot(r)); } E += S.eaten; S.free(); }
console.log(`${n} seg, ${rule}, mouths at ±${mx},${mz}: dropped ${drops}; eaten ${E} / caught ${C}; caught on right ${side[0]} (eaten ${sideE[0]}), on left ${side[1]} (eaten ${sideE[1]})`);
