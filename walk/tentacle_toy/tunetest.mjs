// node tunetest.mjs <n> <seed> <minutes>: live tuning on the stream, then the champion's knobs
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const [makeSim, makeTuner] = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';[makeSim, makeTuner]');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const [n, seed, mins] = [+process.argv[2], +process.argv[3], +process.argv[4]];
let s = seed * 104729; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
const S = makeSim(mj, R, n, 'hand', 'hunt', 'musc24'); S.twoMouths = false; S.kick(seed); const T = makeTuner(seed, 2, 30, process.env.MODE || 'plain'); T.start(S); let last = -9;
for (let t = 0; t < mins * 3000; t++) {
  if (S.ball.filter(b => b.on).length < 3 && S.t - last > 2) { const side = r() < 0.5 ? -1 : 1; S.dropBall(side * 1.95, 0.8 + r() * 1.1, -side * 0.3); last = S.t; }
  S.step(); T.tick(S); }
const c = T.champ; const H = T.hist, half = H.length >> 1, avg = (a, k) => +(a.reduce((x, e) => x + e[k], 0) / a.length).toFixed(2);
console.log(JSON.stringify({ mode: T.MODE, n, seed, mins, eatEarly: avg(H.slice(0, half), 'eat'), eatLate: avg(H.slice(half), 'eat'), gripEarly: avg(H.slice(0, half), 'grip'), gripLate: avg(H.slice(half), 'grip'), kept: T.kept, tried: T.tried, eaten: S.eaten, lost: S.lost, champ: Object.fromEntries(Object.entries(c).map(([k, v]) => [k, +v.toFixed(3)])) }));
