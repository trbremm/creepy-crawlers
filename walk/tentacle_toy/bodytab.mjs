import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const tgtFrom = (r, a) => [r * Math.sin(a), Math.min(2.05, 2.2 - r * Math.cos(a))];
for (const body of ['motor', 'musc06', 'musc24']) for (const [kp, kd] of [[40, 10], [20, 5], [80, 20]]) { const S = makeSim(mj, R, 8, 'hand', 'follow', body); S.kp = kp; S.kd = kd; const row = [], w10 = [];
  for (const r of [0.4, 0.8, 1.2, 1.45]) { let e = 0, ok = 0, c = 0; for (const a of [-1.2, -0.6, 0, 0.6, 1.2]) for (const sd of [11, 12, 13]) { S.reset(sd); S.tgt = tgtFrom(r, a); let sum = 0, n = 0; for (let k = 0; k < 150; k++) { S.step(); if (k >= 100) { sum += S.dist; n++; } } e += sum / n; ok += sum / n < 0.1; c++; }
    row.push(Math.round(e / c * 100)); w10.push(Math.round(ok / c * 100)); }
  console.log(body.padEnd(7), 'kp', kp, 'kd', kd, '| hold error cm at 0.4/0.8/1.2/1.45 m:', row.join('/'), '| within 10 cm %:', w10.join('/')); S.free(); }
