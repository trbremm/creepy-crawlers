import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json')), F = JSON.parse(fs.readFileSync('ref.json'));
// 1) parity of the follow path against the Python reference (seed 3)
for (const n of [8, 16]) { const X = F.runs[n], S = makeSim(mj, R, n, 'seed3', 'follow'); for (let k = 0; k < n; k++) { S.d.qpos[k] = X.q0[k]; S.d.qvel[k] = X.v0[k]; } mj.mj_forward(S.m, S.d);
  let md = 0; for (let t = 0; t < 300; t++) { S.tgt = X.targets[Math.min(2, Math.floor(t * 0.02 / 2))]; S.step(); md = Math.max(md, Math.hypot(S.P[n][0] - X.tips[t][0], S.P[n][1] - X.tips[t][1])); } console.log('parity', n, md.toExponential(1)); S.free(); }
// 2) hunting: 3 balls at reachable spots, refill when eaten, 60 s
function spot(r) { for (;;) { const x = (r() * 2 - 1) * 1.1, z = 0.75 + r() * 1.1; if (Math.hypot(x, z - 2.2) < 1.45 && Math.hypot(x, z - 2.2) > 0.5) return [x, z]; } }
const OUT = {};
for (const n of [8, 16]) for (const brain of ['seed1', 'seed2', 'seed3', 'hand', 'limp']) { const res = []; let E = 0, C = 0;
  for (const seed of [1, 2, 3, 4, 5]) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
    const S = makeSim(mj, R, n, brain, 'hunt'); S.kick(seed); for (let i = 0; i < 3; i++) S.dropBall(...spot(r)); let touched = 0, lost = 0, ph = -1;
    for (let t = 0; t < 3000; t++) { S.step(); if (S.held >= 0 && ph < 0) touched++; ph = S.held; if (S.ball.filter(b => b.on).length < 3) { if (S.eaten < 99) S.dropBall(...spot(r)); } }
    res.push(`${S.eaten}/${touched}`); E += S.eaten; C += touched; S.free(); }
  const key = brain.replace('seed', ''); (OUT[key] ??= {})[n] = `${E} / ${C}`;
  console.log(n, brain.padEnd(5), 'eaten/caught per 60 s:', res.join('  ')); }

fs.writeFileSync('hunt.json', JSON.stringify(OUT));
