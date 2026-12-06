// node two/tworun.mjs <policy one|blind|claim|imagine|central> <n> <seed0> [games]
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeTwo = (0, eval)(fs.readFileSync(new URL('./core2.js', import.meta.url), 'utf8') + ';makeTwo');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(new URL('../web/tent.json', import.meta.url)));
const [pol, n, s0, NG] = [process.argv[2], +process.argv[3], +(process.argv[4] || 1), +(process.argv[5] || 10)];
let E = 0, Lo = 0, Cl = 0, Pa = 0, Fa = 0, Dr = 0, IS = 0; const t0 = Date.now(), per = [];
for (let seed = s0; seed < s0 + NG; seed++) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const S = makeTwo(mj, R, n, pol === 'one' ? { arms: [0], policy: 'blind' } : pol === 'one-imagine' ? { arms: [0], policy: 'imagine' } : { policy: pol }); let last = -9;
  for (let t = 0; t < 3000; t++) { if (S.ball.filter(b => b.on).length < 3 && S.t - last > 2) { const side = r() < 0.5 ? -1 : 1; S.dropBall(side * 1.95, 0.8 + r() * 1.1, -side * 0.3); last = S.t; } S.step(); }
  E += S.eaten; Lo += S.lost; Cl += S.clash; Pa += S.passed; Fa += S.faded; Dr += S.dropped; IS += S.imagSteps; per.push(S.eaten - 2 * S.lost); S.free(); }
console.log(JSON.stringify({ pol, n, s0, games: NG, eaten: E, lost: Lo, score: E - 2 * Lo, clashS: +(Cl * 0.02).toFixed(1), passed: Pa, faded: Fa, dropped: Dr, imagStepsPerGame: Math.round(IS / NG), per, secPerGame: +((Date.now() - t0) / 1000 / NG).toFixed(1) }));
