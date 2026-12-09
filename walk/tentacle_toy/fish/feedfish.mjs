// The tentacle feeding game (docs/tentacle/index.html, makeSim, 16 segments, hand-written brain, squishy arms, one mouth) with the page's
// own code, headless: today's prey (objects streaming across) against the aquarium's fish (tfish.js), with and without the danger eye.
//   node fish/feedfish.mjs <games> <seed> <prey: objects|fish|flee> [air|water]   env: TSIM (s, default 120), GAIN, FISHF, FISHK, SPEED
import loadMujoco from '@mujoco/mujoco'; import fs from 'fs'; import { createRequire } from 'module';
const require = createRequire(import.meta.url), W0 = '../../web/';
const G = +(process.argv[2] || 4), SEED = +(process.argv[3] || 1), PREY = process.argv[4] || 'objects', MED = process.argv[5] || 'air', TSIM = +(process.env.TSIM || 120), SPEED = +(process.env.SPEED || 0.3);
const V = require(W0 + 'vbug.js'); V.load(require(W0 + 'vbug_parts.json')); globalThis.VBUG = V;
const SB = require(W0 + 'seebug.js'); SB.load(require(W0 + 'seebug_parts.json')); globalThis.SEEBUG = SB;
globalThis.LIBBUG = require(W0 + 'libbug.js'); globalThis.ADDERS = require('../../../docs/terrain/adders.js');
const WA = require('../../../water/web/water.js'); WA.load(require('../../../water/web/water_parts.json')); globalThis.WATER = WA;
const TFISH = require('../tfish.js');
const page = fs.readFileSync(new URL('../../../docs/tentacle/index.html', import.meta.url), 'utf8');
const cut = (a, b) => { const i = page.indexOf(a), j = page.indexOf(b, i); if (i < 0 || j < 0) throw new Error('page changed: ' + a); return page.slice(i, j); };
const lib = cut('const KINDS2 = [', '// Live tuning'), sq = cut('const SQUISH_ATTR =', ';') + ';';
const env = new Function(lib + '\n' + sq + '\nfunction squishXml(xml) { return xml.replace(/<geom name="([A-H]?g\\d+)"/g, `<geom name="$1" ${SQUISH_ATTR}`); }\nreturn { makeSim };')();
const mj = await loadMujoco(), R = JSON.parse(fs.readFileSync(new URL('../../../docs/tentacle/tent.json', import.meta.url)));
let rs = SEED * 2654435761 >>> 0; const rnd = () => { rs = (rs * 1664525 + 1013904223) >>> 0; return rs / 4294967296; };
const fish = PREY !== 'objects', tot = { eaten: 0, points: 0, lost: 0, passed: 0, faded: 0, escaped: 0, fishTouched: 0, dropped: 0, fishFear: 0, spawned: 0 }, per = [];
const t0 = performance.now(), slotEat = [0, 0, 0, 0, 0, 0], slotIn = [0, 0, 0, 0, 0, 0];
for (let g = 0; g < G; g++) {
  const S = env.makeSim(mj, R, 16, 'hand', 'hunt', 'musc24', { selfCollide: true, shapes: true, water: MED === 'water', fish: fish ? TFISH : null, fishGain: process.env.GAIN ? +process.env.GAIN : undefined, fishF: process.env.FISHF ? +process.env.FISHF : undefined, fishK: process.env.FISHK ? +process.env.FISHK : undefined, rnd, fishShapes: process.env.SAME ? [0, 1, 2, 3, 4, 5].map(() => ({ n: 8, scl: 0.06 })) : undefined });
  S.kpost = 0.03; S.twoMouths = false; S.kick((rnd() * 1e9) | 0); let lastSpawn = -9;
  while (S.t < TSIM) {
    if (S.ball.filter(b => b.on).length < 3 && S.t - lastSpawn > 2) { const side = rnd() < 0.5 ? -1 : 1;
      if (fish) S.dropFish(side * 1.95, 0.8 + rnd() * 1.1, -side, 0.8 + rnd() * 1.1, 1 + ((rnd() * 3) | 0), PREY === 'flee');
      else { const KS = S.kinds, Wt = KS.reduce((a, k) => a + k.w, 0); let u = rnd() * Wt, kd = KS[0]; for (const k of KS) { if (u < k.w) { kd = k; break; } u -= k.w; } S.dropBall(side * 1.95, 0.8 + rnd() * 1.1, -side * SPEED, kd.k, rnd() * 6.28); }
      lastSpawn = S.t; tot.spawned++; }
    const h0 = S.held, e0 = S.eaten; S.step(); if (fish && S.eaten > e0 && h0 >= 0) slotEat[h0]++;
    if (fish) S.ball.forEach((b, i) => { if (b.on && b.fish && b.seen !== b.fish) { b.seen = b.fish; slotIn[i]++; } });
  }
  for (const k in tot) if (k !== 'spawned') tot[k] += S[k] || 0; per.push(S.eaten); S.free();
}
const out = { prey: PREY, medium: MED, games: G, seed: SEED, tsim: TSIM, gain: process.env.GAIN || null, fishF: process.env.FISHF || null, per, slotIn, slotEat, same: !!process.env.SAME, ...Object.fromEntries(Object.entries(tot).map(([k, v]) => [k, +(v / G).toFixed(2)])), secs: +((performance.now() - t0) / 1000).toFixed(0) };
console.log(JSON.stringify(out));
