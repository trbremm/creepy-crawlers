import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), B = JSON.parse(fs.readFileSync('web/tent.json')), PR = JSON.parse(fs.readFileSync('prof.json'));
function spot(r) { for (;;) { const x = (r() * 2 - 1) * 1.1, z = 0.75 + r() * 1.1; if (Math.hypot(x, z - 2.2) < 1.45 && Math.hypot(x, z - 2.2) > 0.5) return [x, z]; } }
const OUT = {};
for (const prof of Object.keys(PR)) { const R = { ...B, xml: PR[prof] };
 for (const n of [8, 16]) for (const brain of ['seed1', 'seed2', 'seed3', 'hand']) { let E = 0, C = 0, sat = new Array(n).fill(0), T = 0, lift = [];
  for (const seed of [1, 2, 3, 4, 5]) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
    const S = makeSim(mj, R, n, brain, 'hunt'); S.kick(seed); for (let i = 0; i < 3; i++) S.dropBall(...spot(r)); let ph = -1, z0 = 0, zmax = 0;
    for (let t = 0; t < 3000; t++) { S.step(); if (S.held >= 0 && ph < 0) { C++; z0 = S.ball[S.held].z; zmax = z0; } if (S.held >= 0) zmax = Math.max(zmax, S.ball[S.held].z); if (S.held < 0 && ph >= 0) lift.push(zmax - z0); ph = S.held;
      if (S.held >= 0) { T++; for (let k = 0; k < n; k++) if (Math.abs(S.tq[k]) > 0.98) sat[k]++; }
      if (S.ball.filter(b => b.on).length < 3) S.dropBall(...spot(r)); }
    E += S.eaten; S.free(); }
  const key = `${prof} ${n} ${brain}`; OUT[key] = { E, C, lift: lift.length ? +(lift.reduce((a, b) => a + b, 0) / lift.length * 100).toFixed(0) : null, satBase: T ? +(sat[0] / T).toFixed(2) : null, satMid: T ? +(sat[n >> 1] / T).toFixed(2) : null, satTip: T ? +(sat[n - 1] / T).toFixed(2) : null };
  console.log(key.padEnd(22), JSON.stringify(OUT[key])); } }
fs.writeFileSync('profhunt.json', JSON.stringify(OUT));
