// The four-arm game in Node: games of 60 s, the page's stream. node multi/run4.mjs <variant> <games> [seed]
//   variants: both | reflect | anchor | none (operations on the reach cell) | duo (the old roof + floor mode, for reference)
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const VAR = process.argv[2] || 'both', G = +(process.argv[3] || 5), SEED = +(process.argv[4] || 1), N = +(process.env.NSEG || 16), SUCK = process.env.SUCK;
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(new URL('../web/tent.json', import.meta.url))), C = JSON.parse(fs.readFileSync(new URL('./cell.json', import.meta.url)));
const TM = process.env.TOUCH || 'reflex', FD = JSON.parse(fs.readFileSync(new URL('../web/feel.json', import.meta.url))), FL = new Function(fs.readFileSync(new URL('../feel.js', import.meta.url), 'utf8') + '\nreturn makeFeel;')()(mj, FD);
const TS = { n: 0, side: 0, near: 0, exact: 0, noskin: 0 };
const mk = new Function(fs.readFileSync(new URL(VAR === 'duo' ? './core2ref.js' : './core4.js', import.meta.url), 'utf8') + `\nreturn ${VAR === 'duo' ? 'makeTwo' : 'makeHoles'};`)();
const HOLES = [[-0.95, 1.9], [0.95, 1.9], [-0.95, 0.78], [0.95, 0.78]], cell = { p: Float64Array.from(C.p), v: C.v };
let rs = SEED * 2654435761 >>> 0; const rnd = () => { rs = (rs * 1664525 + 1013904223) >>> 0; return rs / 4294967296; };
const tot = { eaten: 0, points: 0, lost: 0, passed: 0, faded: 0, dropped: 0, catches: 0, slipped: 0, slipD: 0 }, per = []; const t0 = performance.now();
for (let g = 0; g < G; g++) {
  const S = VAR === 'duo' ? mk(mj, R, 8, { armSpec: [{ x: 0, z: 2.2, up: false, brain: 'cell', w: 0 }, { x: 0, z: 0.4, up: true, brain: 'cell', w: 0.25 }], water: true, shapes: true, selfCollide: true, policy: 'claim', mouth: [0.75, 1.3], cell })
    : mk(mj, R, N, { armSpec: HOLES.map(h => ({ x: h[0], z: h[1], brain: 'cell' })), water: true, shapes: true, policy: 'claim', mouth: [0, 1.33], cell, ops: { reflect: VAR === 'both' || VAR === 'reflect', anchor: VAR === 'both' || VAR === 'anchor' }, feel: TM === 'reflex' ? null : FL, touch: TM });
  let lastSpawn = -9;
  for (let t = 0; t < 3000; t++) {
    if (S.ball.filter(b => b.on).length < 3 && S.t - lastSpawn > 2) { const side = rnd() < 0.5 ? -1 : 1, KS = S.kinds, Wt = KS.reduce((a, k) => a + k.w, 0); let u = rnd() * Wt, kd = KS[0]; for (const k of KS) { if (u < k.w) { kd = k; break; } u -= k.w; } S.dropBall(side * 1.95, 0.7 + rnd() * 1.3, -side * 0.3, kd.k, rnd() * 6.28); lastSpawn = S.t; }
    S.step();
  }
  for (const k of ['eaten', 'points', 'lost', 'passed', 'faded', 'dropped', 'slipped', 'slipD']) tot[k] += S[k] || 0; tot.catches += S.arms.reduce((a, A) => a + A.catches, 0); per.push(S.points - 2 * S.lost); if (S.touchStat) for (const k in TS) TS[k] += S.touchStat[k]; S.free();
}
const f = k => (tot[k] / G).toFixed(1);
if (TS.n) console.log(`touch cells at ${TS.n} catches: side right ${(100 * TS.side / Math.max(1, TS.n - TS.noskin)).toFixed(0)}%, segment within one ${(100 * TS.near / Math.max(1, TS.n - TS.noskin)).toFixed(0)}%, exact ${(100 * TS.exact / Math.max(1, TS.n - TS.noskin)).toFixed(0)}%, no skin reading ${TS.noskin}`);
console.log(`${VAR} ${TM} (${G} games of 60 s, seed ${SEED}): eaten ${f('eaten')} (${f('points')} pts), knocked away ${f('lost')}, drifted past ${f('passed')}, left alone ${f('faded')}, let go ${f('dropped')}, catches ${f('catches')}, slipped off ${f('slipped')} (mean ${(tot.slipD / Math.max(1, tot.slipped)).toFixed(2)} m from the mouth) | score per game ${per.join(', ')} | ${((performance.now() - t0) / 1000).toFixed(0)} s`);
