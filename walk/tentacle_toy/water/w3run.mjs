// node d3/shapes3.mjs <n>: 20 games x 60 s, mixed objects (small / ball / big / rod / box), 3-D
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const [makeSim3, KINDS3] = (0, eval)(fs.readFileSync(new URL('../core3.js', import.meta.url), 'utf8') + ';[makeSim3, KINDS3]');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(new URL('../web/tent.json', import.meta.url)));
const n = +process.argv[2]; let E = 0, P = 0, Lo = 0; const by = {}, spawned = {}; const t0 = Date.now();
const W = KINDS3.reduce((a, k) => a + k.w, 0);
for (let seed = 101; seed < 101 + (+process.env.NG || 20); seed++) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const S = makeSim3(mj, R, n, { water: !!+process.env.WATER }); S.kick(seed); let last = -9;
  for (let t = 0; t < 3000; t++) {
    if (S.ball.filter(b => b.on).length < 3 && S.t - last > 2) { let u = r() * W, kd = KINDS3[0]; for (const k of KINDS3) { if (u < k.w) { kd = k; break; } u -= k.w; }
      const side = r() < 0.5 ? -1 : 1; if (S.dropBall(side * 1.95, (r() * 2 - 1) * 0.8, 0.8 + r() * 1.1, -side * 0.3, kd.k, r() * 6.28) >= 0) spawned[kd.k] = (spawned[kd.k] || 0) + 1; last = S.t; }
    S.step(); }
  E += S.eaten; P += S.points; Lo += S.lost; for (const [k, v] of Object.entries(S.eatenBy)) by[k] = (by[k] || 0) + v; S.free(); }
console.log(JSON.stringify({ n, eaten: E, points: P, lost: Lo, eatenBy: by, spawned, secPerGame: +((Date.now() - t0) / 20000).toFixed(2) }));
