import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json')); const OUT = {};
const tgtFrom = (r, a) => [r * Math.sin(a), Math.min(2.05, 2.2 - r * Math.cos(a))];
for (const b of ['seed1', 'seed2', 'seed3', 'seed1d', 'seed3d', 'hand']) { const S = makeSim(mj, R, 8, b, 'follow'); const row = [];
  for (const r of [0.4, 0.8, 1.2, 1.45]) { let e = 0; for (const a of [-1.2, -0.6, 0, 0.6, 1.2]) for (const sd of [11, 12, 13]) { S.reset(sd); let sum = 0, c = 0; for (let j = 0; j < 2; j++) { S.tgt = tgtFrom(r, a); for (let k = 0; k < 75; k++) { S.step(); if (k >= 25) { sum += S.dist; c++; } } } e += sum / c; }
    row.push(Math.round(e / 15 * 100)); }
  OUT[b] = row; console.log(b.padEnd(7), row.join(' / '), 'cm'); S.free(); }
fs.writeFileSync('neartab.json', JSON.stringify(OUT));
