import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), B = JSON.parse(fs.readFileSync('web/tent.json')), PR = JSON.parse(fs.readFileSync('prof.json'));
function spot(r) { for (;;) { const x = (r() * 2 - 1) * 1.1, z = 0.75 + r() * 1.1; if (Math.hypot(x, z - 2.2) < 1.45 && Math.hypot(x, z - 2.2) > 0.5) return [x, z]; } }
function play(R, n, kp, kd, seeds) { let E = 0; for (const seed of seeds) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const S = makeSim(mj, R, n, 'hand', 'hunt'); S.kp = kp; S.kd = kd; S.kick(seed); for (let i = 0; i < 3; i++) S.dropBall(...spot(r));
  for (let t = 0; t < 3000; t++) { S.step(); if (S.ball.filter(b => b.on).length < 3) S.dropBall(...spot(r)); } E += S.eaten; S.free(); } return E; }
for (const prof of [process.argv[2]]) for (const n of [+process.argv[3]]) { const R = { ...B, xml: PR[prof] }; let best = null;
  for (const kp of [5, 10, 20, 40]) for (const kd of [1, 3, 10]) { const e = play(R, n, kp, kd, [11, 12]); if (!best || e > best[0]) best = [e, kp, kd]; }
  console.log(prof.padEnd(10), n, 'best gains', best.slice(1).join('/'), '-> eaten in 5 fresh games:', play(R, n, best[1], best[2], [1, 2, 3, 4, 5])); }
