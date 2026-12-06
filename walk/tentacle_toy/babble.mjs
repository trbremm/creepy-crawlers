// Aiming by imagination of its own body: babble (try 21 x 21 commands on the imagined copy, remember where the tip ended up), then to aim,
// pick the remembered command whose tip lands nearest the target. Same test as the other aimers (hold error, 5 directions x 3 starts).
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const body = JSON.parse(fs.readFileSync(process.argv[2])), G = +(process.argv[3] || 20), S = makeSim(mj, { ...R, theta: { ...R.theta, b: body } }, 8, 'b', 'follow');
const map = []; const t0 = Date.now();
for (let i = 0; i <= G; i++) for (let j = 0; j <= G; j++) { const cm = [-1 + 2 * i / G, -1 + 2 * j / G]; S.reset(5); S.cmd = cm; let x = 0, z = 0;
  for (let t = 0; t < 100; t++) { S.step(); if (t >= 75) { x += S.P[8][0] / 25; z += S.P[8][1] / 25; } } map.push([cm, [x, z]]); }
const babbleTicks = map.length * 100;
const aim = t => map.reduce((b, e) => Math.hypot(e[1][0] - t[0], e[1][1] - t[1]) < Math.hypot(b[1][0] - t[0], b[1][1] - t[1]) ? e : b)[0];
const tgtFrom = (r, a) => [r * Math.sin(a), Math.min(2.05, 2.2 - r * Math.cos(a))]; const row = [];
for (const r of [0.4, 0.8, 1.2, 1.45]) { let e = 0; for (const a of [-1.2, -0.6, 0, 0.6, 1.2]) for (const sd of [11, 12, 13]) { S.reset(sd); let sum = 0, c = 0;
  for (let j = 0; j < 2; j++) { const t = tgtFrom(r, a); S.tgt = t; S.cmd = aim(t); for (let k = 0; k < 75; k++) { S.step(); if (k >= 25) { sum += S.dist; c++; } } } e += sum / c; }
  row.push(Math.round(e / 15 * 100)); }
console.log(process.argv[2], 'babble grid', G + 1, 'x', G + 1, `(${(babbleTicks * 0.02 / 60).toFixed(0)} imagined minutes, ${((Date.now() - t0) / 1000).toFixed(0)} s here)`, 'hold error at 0.4/0.8/1.2/1.45 m:', row.join('/'), 'cm');
fs.writeFileSync(process.argv[2].replace('.json', '_map.json'), JSON.stringify(map));
