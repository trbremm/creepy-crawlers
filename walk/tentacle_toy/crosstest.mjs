import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
function spot(r) { for (;;) { const x = (r() * 2 - 1) * 1.1, z = 0.75 + r() * 1.1; if (Math.hypot(x, z - 2.2) < 1.45 && Math.hypot(x, z - 2.2) > 0.5) return [x, z]; } }
for (const n of [+(process.argv[2] || 8)]) for (const fix of [false, true]) { let E = 0, C = 0;
  for (const seed of [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
    const S = makeSim(mj, R, n, 'hand', 'hunt', 'musc24'); S.crossFix = true; S.twoMouths = fix; S.kick(seed); for (let i = 0; i < 3; i++) S.dropBall(...spot(r)); let ph = -1;
    for (let t = 0; t < 3000; t++) { S.step(); if (S.held >= 0 && ph < 0) C++; ph = S.held; if (S.ball.filter(b => b.on).length < 3) S.dropBall(...spot(r)); } E += S.eaten; S.free(); }
  console.log(`redesigned muscles, ${n} seg, ${fix ? 'two mouths' : 'one mouth'}: eaten ${E} / caught ${C} in 10 x 60 s`); }
