// The unified feeding game (docs/tentacle/index.html, makeHoles: arms from holes in the back wall, learned or hand-written brains) with the
// page's own code, headless, with the page's default settings: objects or the prey fish of tfish.js.
//   node fish/holesfish.mjs <games> <seed> <prey: objects|fish|flee> <arms> [cell|hand]   env: TSIM (s, default 120), GAIN (default 3)
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs'; import { createRequire } from 'module';
const require = createRequire(import.meta.url), W0 = '../../web/';
const G = +(process.argv[2] || 4), SEED = +(process.argv[3] || 1), PREY = process.argv[4] || 'flee', NA = +(process.argv[5] || 4), BR = process.argv[6] || 'cell', TSIM = +(process.env.TSIM || 120);
const V = require(W0 + 'vbug.js'); V.load(require(W0 + 'vbug_parts.json')); globalThis.VBUG = V;
const SB = require(W0 + 'seebug.js'); SB.load(require(W0 + 'seebug_parts.json')); globalThis.SEEBUG = SB;
globalThis.LIBBUG = require(W0 + 'libbug.js'); globalThis.ADDERS = require('../../../docs/terrain/adders.js');
const WA = require('../../../water/web/water.js'); WA.load(require('../../../water/web/water_parts.json')); globalThis.WATER = WA;
const TFISH = require('../tfish.js');
const page = fs.readFileSync(new URL('../../../docs/tentacle/index.html', import.meta.url), 'utf8');
const cut = (a, b) => { const i = page.indexOf(a), j = page.indexOf(b, i); if (i < 0 || j < 0) throw new Error('page changed: ' + a); return page.slice(i, j); };
const lib = cut('var CELL_NIN', '\nconst $ = id =>'), sq = cut('const SQUISH_ATTR =', ';') + ';';
const env = new Function(lib + '\n' + sq + '\nfunction squishXml(xml) { return xml.replace(/<geom name="([A-H]?g\\d+)"/g, `<geom name="$1" ${SQUISH_ATTR}`); }\nreturn { makeHoles, makeFeel, CELL, CELL_STRETCH };')();
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(new URL('../../../docs/tentacle/tent.json', import.meta.url))), FD = JSON.parse(fs.readFileSync(new URL('../../../docs/tentacle/feel.json', import.meta.url)));
const FL = env.makeFeel(mj, FD), HOLES = [[-0.95, 1.9], [0.95, 1.9], [-0.95, 0.78], [0.95, 0.78], [-1.5, 1.34], [1.5, 1.34], [0, 2.05], [0, 0.6]];
let rs = SEED * 2654435761 >>> 0; const rnd = () => { rs = (rs * 1664525 + 1013904223) >>> 0; return rs / 4294967296; };
const fish = PREY !== 'objects', tot = { eaten: 0, points: 0, lost: 0, passed: 0, faded: 0, escaped: 0, fishTouched: 0, dropped: 0 }, per = []; const t0 = performance.now();
for (let g = 0; g < G; g++) {
  const S = env.makeHoles(mj, R, 16, { armSpec: HOLES.slice(0, NA).map(h => ({ x: h[0], z: h[1], brain: BR })), water: true, shapes: true, policy: 'claim', mouth: [0, 1.33], cell: { p: Float64Array.from(env.CELL_STRETCH.p), v: env.CELL.v }, feel: FL, touch: 'wrap', skin: 0.025, selfSolid: true, reachR: 1.6, tipGrip: 40, ops: { reflect: true, anchor: true },
    fish: fish ? TFISH : null, fishGain: +(process.env.GAIN || 3), rnd });
  if (S.kick) S.kick((rnd() * 1e9) | 0); let lastSpawn = -9;
  while (S.t < TSIM) {
    if (S.ball.filter(b => b.on).length < 3 && S.t - lastSpawn > 2) { const side = rnd() < 0.5 ? -1 : 1;
      if (fish) S.dropFish(side * 1.95, 0.7 + rnd() * 1.3, -side, 0.7 + rnd() * 1.3, 1 + ((rnd() * 3) | 0), PREY === 'flee');
      else { const KS = S.kinds, Wt = KS.reduce((a, k) => a + k.w, 0); let u = rnd() * Wt, kd = KS[0]; for (const k of KS) { if (u < k.w) { kd = k; break; } u -= k.w; } S.dropBall(side * 1.95, 0.7 + rnd() * 1.3, -side * 0.3, kd.k, rnd() * 6.28); }
      lastSpawn = S.t; }
    S.step();
  }
  for (const k in tot) tot[k] += S[k] || 0; per.push(S.eaten); if (S.free) S.free();
}
console.log(JSON.stringify({ prey: PREY, arms: NA, brain: BR, games: G, seed: SEED, tsim: TSIM, per, ...Object.fromEntries(Object.entries(tot).map(([k, v]) => [k, +(v / G).toFixed(2)])), secs: +((performance.now() - t0) / 1000).toFixed(0) }));
