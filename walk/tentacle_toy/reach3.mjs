// node reach3.mjs <n>: hand brain in 3-D, hold targets around the arm for 3 s; mean tip error over the last 1 s
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim3 = (0, eval)(fs.readFileSync('core3.js', 'utf8') + ';makeSim3');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const n = +process.argv[2]; const S0 = makeSim3(mj, R, n);
const names = []; for (let i = 0; i < S0.m.nu; i++) names.push(mj.mj_id2name(S0.m, 19, i)); console.log('actuators', names.slice(0, 3).join(','), '...', names.slice(2 * n, 2 * n + 2).join(','), names.slice(3 * n, 3 * n + 2).join(','), names.slice(4 * n, 4 * n + 2).join(','), 'nv', S0.m.nv);
S0.free();
let s = 7; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
const bins = { '0.4-0.8': [], '0.8-1.2': [], '1.2-1.5': [] }; const t0 = Date.now();
for (let i = 0; i < 30; i++) {
  const rad = 0.4 + r() * 1.1, th = r() * 2 * Math.PI, el = 0.15 + r() * 1.25;   // el: angle from straight down
  const tgt = [Math.sin(el) * Math.cos(th) * rad, Math.sin(el) * Math.sin(th) * rad, 2.2 - Math.cos(el) * rad];
  if (tgt[2] > 2.0) { i--; continue; }
  const S = makeSim3(mj, R, n); S.kick(i + 1); S.reachR = -1;   // no balls: aim at our target
  let err = 0, cnt = 0;
  S.fixTgt = tgt; for (let t = 0; t < 150; t++) {
    S.step(); if (t >= 100) { const p = S.P[n]; err += Math.hypot(p[0] - tgt[0], p[1] - tgt[1], p[2] - tgt[2]); cnt++; } }
  bins[rad < 0.8 ? '0.4-0.8' : rad < 1.2 ? '0.8-1.2' : '1.2-1.5'].push(err / cnt); S.free();
}
for (const [k, v] of Object.entries(bins)) console.log(k, 'm from base:', v.length, 'targets, median error', (v.sort((a, b) => a - b)[v.length >> 1] * 100).toFixed(1), 'cm, within 10 cm', v.filter(e => e < 0.1).length);
console.log('sec', (Date.now() - t0) / 1000);
