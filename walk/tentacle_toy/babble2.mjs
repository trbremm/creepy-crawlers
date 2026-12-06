// Babble v2: each command is tried 3 times, each time arriving from a different random earlier shape, and its tip is the average over
// 0.5-1.5 s (as in the test). Aiming: look up the command for an aim point; every 0.2 s move the aim point by the remaining tip error
// (aim += 0.5 * (target - tip)), so the lookup corrects itself on the live body.
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const body = JSON.parse(fs.readFileSync(process.argv[2])), G = 20, S = makeSim(mj, { ...R, theta: { ...R.theta, b: body } }, 8, 'b', 'follow');
let s = 99; const rnd = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
const map = []; let spread = 0;
for (let i = 0; i <= G; i++) for (let j = 0; j <= G; j++) { const cm = [-1 + 2 * i / G, -1 + 2 * j / G], pts = [];
  for (let r = 0; r < 3; r++) { S.reset(7 + r); S.cmd = [rnd() * 2 - 1, rnd() * 2 - 1]; for (let t = 0; t < 50; t++) S.step(); S.cmd = cm; let x = 0, z = 0;
    for (let t = 0; t < 75; t++) { S.step(); if (t >= 25) { x += S.P[8][0] / 50; z += S.P[8][1] / 50; } } pts.push([x, z]); }
  const mx = pts.reduce((a, p) => a + p[0], 0) / 3, mz = pts.reduce((a, p) => a + p[1], 0) / 3; spread += pts.reduce((a, p) => a + Math.hypot(p[0] - mx, p[1] - mz), 0) / 3;
  map.push([cm, [mx, mz]]); }
console.log(process.argv[2], 'same command, different history: tip lands', (spread / map.length * 100).toFixed(0), 'cm from its average');
const near = t => map.reduce((b, e) => Math.hypot(e[1][0] - t[0], e[1][1] - t[1]) < Math.hypot(b[1][0] - t[0], b[1][1] - t[1]) ? e : b)[0];
const tgtFrom = (r, a) => [r * Math.sin(a), Math.min(2.05, 2.2 - r * Math.cos(a))];
for (const corr of [0, 0.5]) { const row = [];
  for (const r of [0.4, 0.8, 1.2, 1.45]) { let e = 0; for (const a of [-1.2, -0.6, 0, 0.6, 1.2]) for (const sd of [11, 12, 13]) { S.reset(sd); let sum = 0, c = 0;
    for (let j = 0; j < 2; j++) { const t = tgtFrom(r, a); S.tgt = t; let aimP = t.slice(); S.cmd = near(aimP);
      for (let k = 0; k < 75; k++) { S.step(); if (corr && k % 10 === 9) { aimP = [aimP[0] + corr * (t[0] - S.P[8][0]), aimP[1] + corr * (t[1] - S.P[8][1])]; S.cmd = near(aimP); } if (k >= 25) { sum += S.dist; c++; } } } e += sum / c; }
    row.push(Math.round(e / 15 * 100)); }
  console.log('  aim', corr ? 'lookup + correction' : 'lookup only      ', 'hold error at 0.4/0.8/1.2/1.45 m:', row.join('/'), 'cm'); }
