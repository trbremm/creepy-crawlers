// node root/rootrun.mjs <n> <root fixed|arm|rail> <arena A|B> <seed0> -> eaten, caught, segments' share of tip movement
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs';
const makeSim = (0, eval)(fs.readFileSync('core.js', 'utf8') + ';makeSim');
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync('web/tent.json'));
const [n, root, arena, s0] = [+process.argv[2], process.argv[3], process.argv[4], +(process.argv[5] || 1)];
const MX = 0.75, MZ = 1.45;
function spot(r) { for (;;) {
  if (arena === 'A') { const x = (r() * 2 - 1) * 1.1, z = 0.75 + r() * 1.1, rr = Math.hypot(x, z - 2.2); if (rr < 1.45 && rr > 0.55 && Math.hypot(Math.abs(x) - MX, z - MZ) > 0.35) return [x, z]; }
  else { const x = (r() * 2 - 1) * 2.5, z = 0.75 + r() * 1.1; if (Math.hypot(x - MX, z - MZ) > 0.35) return [x, z]; } } }
let E = 0, C = 0, seg = 0, rt = 0;
const NG = +(process.env.NG || 10); for (let seed = s0; seed < s0 + NG; seed++) { let s = seed * 7919; const r = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const S = makeSim(mj, R, n, 'hand', 'hunt', 'musc24', { root, vmax: +(process.env.VMAX || 0.6), calm: !!process.env.CALM }); S.twoMouths = false; S.MOUTHS = [[MX, MZ], [-MX, MZ]]; S.MOUTH = S.MOUTHS[0];
  S.kick(seed); for (let i = 0; i < 3; i++) S.dropBall(...spot(r)); let ph = -1;
  for (let t = 0; t < 3000; t++) { S.step(); if (S.held >= 0 && ph < 0) C++; ph = S.held; if (S.ball.filter(b => b.on).length < 3) S.dropBall(...spot(r)); }
  E += S.eaten; seg += S.segMove; rt += S.rootMove; S.free(); }
console.log(JSON.stringify({ n, root, arena, s0, eaten: E, caught: C, vmax: +(process.env.VMAX || 0.6), calm: !!process.env.CALM, segShare: +(seg / (seg + rt + 1e-9)).toFixed(3) }));
