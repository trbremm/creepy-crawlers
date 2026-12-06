// What can the body cell's vocabulary reach? Sweep commands, record the held tip; for each test target, the best command (an oracle aimer).
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const body = JSON.parse(fs.readFileSync(process.argv[2])), S = makeSim(mj, { ...R, theta: { ...R.theta, b: body } }, 8, 'b', 'follow');
const tips = [], ideal = [];
for (let i = 0; i <= 20; i++) for (let j = 0; j <= 20; j++) { const cm = [-1 + i / 10, -1 + j / 10]; S.reset(5); S.cmd = cm; let x = 0, z = 0;
  for (let t = 0; t < 100; t++) { S.step(); if (t >= 75) { x += S.P[8][0] / 25; z += S.P[8][1] / 25; } } tips.push([x, z]);
  let a = 0, px = 0, pz = 2.2; for (let k = 0; k < 8; k++) { a += k === 0 ? 1.1 * cm[0] : 0.9 * cm[1]; px -= 0.2 * Math.sin(a); pz -= 0.2 * Math.cos(a); } ideal.push([px, pz]); }
const tgtFrom = (r, a) => [r * Math.sin(a), Math.min(2.05, 2.2 - r * Math.cos(a))];
for (const [name, P] of [['body cell', tips], ['ideal shapes', ideal]]) { const row = [];
  for (const r of [0.4, 0.8, 1.2, 1.45]) { let e = 0; for (const a of [-1.2, -0.6, 0, 0.6, 1.2]) { const t = tgtFrom(r, a); e += Math.min(...P.map(p => Math.hypot(p[0] - t[0], p[1] - t[1]))); } row.push(Math.round(e / 5 * 100)); }
  console.log(name.padEnd(13), 'best reachable error at 0.4/0.8/1.2/1.45 m:', row.join('/'), 'cm'); }
const rs = tips.map(p => Math.hypot(p[0], p[1] - 2.2)); console.log('body cell held-tip distance from base: min', Math.min(...rs).toFixed(2), 'max', Math.max(...rs).toFixed(2));
