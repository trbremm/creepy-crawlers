// node two/duo.mjs <setup> : 10 games x 60 s in water with mixed objects, 8 segments, mouth at (0.75, 1.3)
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const [makeTwo, KINDS_D] = (0, eval)(fs.readFileSync(new URL('./core2.js', import.meta.url), 'utf8') + ';[makeTwo, KINDS_D]');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(new URL('../web/tent.json', import.meta.url)));
const st = JSON.parse(fs.readFileSync(new URL('../mirror/state_single_2.json', import.meta.url))), V = JSON.parse(fs.readFileSync(new URL('../mirror/v_2.json', import.meta.url)));
const cell = { p: Float64Array.from(st.best), v: V.v }, setup = process.argv[2], NG = +(process.env.NG || 10);
const ROOF = (brain, w = 0) => ({ x: 0, z: 2.2, up: false, brain, w }), FLOOR = (brain, w = 0) => ({ x: 0, z: 0.4, up: true, brain, w });
const SPECS = { 'hand-roof': [ROOF('hand')], 'cell-roof': [ROOF('cell')], 'hand-duo': [ROOF('hand'), FLOOR('hand')], 'cell-duo-w0': [ROOF('cell'), FLOOR('cell', 0)], 'cell-duo-w0.5': [ROOF('cell'), FLOOR('cell', 0.5)], 'cell-duo-w0.25': [ROOF('cell'), FLOOR('cell', 0.25)] };
let E = 0, P = 0, Lo = 0, Cl = 0; const by = {}, catches = [0, 0]; const W = KINDS_D.reduce((a, k) => a + k.w, 0), t0 = Date.now();
for (let seed = 101; seed < 101 + NG; seed++) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const S = makeTwo(mj, R, 8, { armSpec: SPECS[setup], water: true, shapes: true, selfCollide: true, policy: 'claim', mouth: [0.75, 1.3], cell }); let last = -9;
  for (let t = 0; t < 3000; t++) { if (S.ball.filter(b => b.on).length < 3 && S.t - last > 2) { let u = r() * W, kd = KINDS_D[0]; for (const k of KINDS_D) { if (u < k.w) { kd = k; break; } u -= k.w; }
      const side = r() < 0.5 ? -1 : 1; S.dropBall(side * 1.95, 0.7 + r() * 1.3, -side * 0.3, kd.k, r() * 6.28); last = S.t; } S.step(); }
  E += S.eaten; P += S.points; Lo += S.lost; Cl += S.clash; S.arms.forEach((A, i) => { catches[i] += A.catches; }); for (const [k, v] of Object.entries(S.eatenBy)) by[k] = (by[k] || 0) + v; S.free(); }
console.log(JSON.stringify({ setup, games: NG, eaten: E, points: P, lost: Lo, clashS: +(Cl * 0.02).toFixed(1), catchesByArm: catches, by, secPerGame: +((Date.now() - t0) / 1000 / NG).toFixed(1) }));
