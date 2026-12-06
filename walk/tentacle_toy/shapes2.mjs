import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const [makeSim, KINDS2] = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';[makeSim, KINDS2]');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const n = +process.argv[2]; let E = 0, P = 0, Lo = 0; const by = {}, sp = {}; const W = KINDS2.reduce((a, k) => a + k.w, 0);
for (let seed = 101; seed < 121; seed++) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const S = makeSim(mj, R, n, 'hand', 'hunt', 'musc24', { selfCollide: true, shapes: true }); S.kpost = 0.03; S.twoMouths = false; S.kick(seed); let last = -9;
  for (let t = 0; t < 3000; t++) { if (S.ball.filter(b => b.on).length < 3 && S.t - last > 2) { let u = r() * W, kd = KINDS2[0]; for (const k of KINDS2) { if (u < k.w) { kd = k; break; } u -= k.w; }
      const side = r() < 0.5 ? -1 : 1; if (S.dropBall(side * 1.95, 0.8 + r() * 1.1, -side * 0.3, kd.k, r() * 6.28) >= 0) sp[kd.k] = (sp[kd.k] || 0) + 1; last = S.t; } S.step(); }
  E += S.eaten; P += S.points; Lo += S.lost; for (const [k, v] of Object.entries(S.eatenBy)) by[k] = (by[k] || 0) + v; S.free(); }
console.log(JSON.stringify({ n, eaten: E, points: P, lost: Lo, by, sp }));
