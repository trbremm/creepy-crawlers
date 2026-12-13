'use strict';
/* Independent check of the "listen twice" lead
   (debt/pool/2026-12-13-bolt-can-use-two-listening-positions-to-resolve.md).

   Same bench as sphero/investigate.cjs (paths from rocking.py, attention reflex,
   principal horizontal axis, two-line intersection), opened up along the axes the
   lead did not vary:
     - ear: seven frozen tap ears (mix, hard 3 seeds each, easy s11), exported to
       sphero/results/listen-twice/ears.js; the lead used mix s11 only
     - placement: sphere seeds 716 (the lead's) and 3 fresh ones, 8 / 16 / 32 points
     - sensor level d: 0, .5, 1 of the tap twin (the lead used d = 1 noise, drift,
       tilt and rock size, with only the cadence changed)
     - fresh scene seeds (351000+)
   and three controls:
     - shuffled: the second listen comes from the neighbouring scene (same grip,
       source on the other side); the reader should be wrong as often as right
     - second only: the first axis is replaced by the assumed prealignment (0), to
       see what the first listen adds
     - mirrored: the same scene with the source on the other side; a reader that
       uses the evidence must flip its answer.

   node sphero/verify_listen_twice.cjs > sphero/results/listen-twice/verify.json
*/
const { execFileSync } = require('node:child_process');
const path = require('node:path');
const E = require('../docs/bolt/tapear.js');
const EARS = require('./results/listen-twice/ears.js');
const { attentionReflex } = require('./attention-reflex.cjs');

const paths = JSON.parse(execFileSync('python', [path.join(__dirname, 'rocking.py'), 'paths']));

// directional-taps.cjs recording('horizontal', ...) with the sensor level opened up.
function recording(interval, seed, side, d) {
  const a = side * Math.PI / 4, u = [Math.cos(a), Math.sin(a), 0];
  return E.record('single', d, seed, {
    interval,
    motion(j, s, A, ring, rock) { return j === 2 ? ring : -u[j] * rock; },
  });
}

function listen(rows, ear, dirs) {
  const { x, dt, quietCount } = E.ownUnits(rows);
  const p = E.hear(ear, x, dt, dirs);
  const reflex = attentionReflex();
  for (let i = quietCount; i < rows.length; i++) {
    const event = reflex(rows[i].t, p[i], x[i][0], x[i][1], true);
    if (!event) continue;
    let xx = 0, xy = 0, yy = 0;
    for (let j = i - 1; j >= quietCount && rows[j].t >= event.onset; j--) {
      const [a, b] = x[j]; xx += a * a; xy += a * b; yy += b * b;
    }
    return { request: event.request, axis: event.weak ? null : 0.5 * Math.atan2(2 * xy, xx - yy) };
  }
  return { request: false, axis: null };
}

function resolve(first, second, dy) {
  if (first == null || second == null || Math.abs(dy) < 0.001) return 0;
  const cross = Math.sin(second - first);
  if (Math.abs(cross) < Math.sin(Math.PI / 15)) return 0;
  return Math.sign(-dy * Math.cos(second) * Math.cos(first) / cross);
}

function scenes(base, n) {
  return Array.from({ length: n }, (_, i) => {
    const seed = base + i, rng = E.rng(seed + 772);
    const range = rng.uniform(0.25, 0.55), a = rng.uniform(-0.25, 0.25), side = i % 2 ? 1 : -1;
    return { seed, side, range, a, flip1: rng.uniform() < 0.5, flip2: rng.uniform() < 0.5, grip: i % 4 < 2 ? '0.45' : '0.025' };
  });
}

function sense(source, y, interval, seed, flip, d, ear, dirs) {
  const angle = Math.atan2(source[1] - y, source[0]);
  return listen(recording(interval, seed, angle * 4 / Math.PI + (flip ? 4 : 0), d).rows, ear, dirs);
}

// One condition: every scene at both cadences, move action only (wait and rock are
// unresolved by the 1 mm rule, as in the lead). Returns right / wrong / unresolved
// counts for the real pairing, the shuffled control and the mirrored control.
function condition({ ear, dirs, d, base, n }) {
  const out = { real: [0, 0, 0], shuffled: [0, 0, 0], secondOnly: [0, 0, 0], mirrorFlips: 0, mirrorPairs: 0, requests: 0, n: 0 };
  const tally = (t, guess, side) => t[!guess ? 2 : guess === side ? 0 : 1]++;
  for (const interval of [0.02, 0.1]) {
    const sc = scenes(base, n);
    const seen = sc.map((s) => {
      const res = {};
      for (const mirror of [1, -1]) {
        const side = s.side * mirror;
        const source = [side * s.range * Math.cos(s.a), side * s.range * Math.sin(s.a)];
        const first = sense(source, 0, interval, s.seed, s.flip1, d, ear, dirs);
        const y = first.request ? paths[s.grip].move.at(-1)[1] : 0;
        const second = sense(source, y, interval, s.seed + 1000, s.flip2, d, ear, dirs);
        res[mirror] = { first, second, y, side };
      }
      return res;
    });
    seen.forEach((r, i) => {
      const { first, second, y, side } = r[1];
      out.n++; out.requests += +first.request;
      const g = resolve(first.axis, second.axis, y);
      tally(out.real, g, side);
      // Shuffled: the second axis of the neighbouring scene (i^1: same grip, the
      // other side, since sides alternate with i). A reader that uses the second
      // listen must now be wrong about as often as it is right.
      const other = seen[i ^ 1][1];
      tally(out.shuffled, resolve(first.axis, other.second.axis, y), side);
      // Second listen only: the first axis replaced by the assumed prealignment (0).
      tally(out.secondOnly, first.axis == null ? 0 : resolve(0, second.axis, y), side);
      const gm = resolve(r[-1].first.axis, r[-1].second.axis, r[-1].y);
      if (g && gm) { out.mirrorPairs++; out.mirrorFlips += +(g === -gm); }
    });
  }
  return out;
}

if (require.main === module) {
  const n = +(process.env.N || 24);
  const runs = [];
  const add = (label, cfg) => {
    const r = condition(cfg);
    runs.push({ label, ...r });
    const [R, W, U] = r.real, [sr, sw] = r.shuffled, [or, ow] = r.secondOnly;
    console.error(`${label.padEnd(26)} right ${R} wrong ${W} unres ${U} of ${r.n} | shuffled right ${sr} wrong ${sw} | second only right ${or} wrong ${ow} | mirror flips ${r.mirrorFlips}/${r.mirrorPairs}`);
  };
  const sphere = (pts, seed) => E.sphere(pts, seed);
  // 1. The lead's ear and placement on fresh scenes, at three sensor levels.
  for (const d of [1, 0.5, 0]) add(`mix11 716x16 d=${d} fresh`, { ear: EARS.mix11, dirs: sphere(16, 716), d, base: 351000, n });
  // 2. Other ears, fresh placement, d = 1.
  for (const name of ['mix29', 'mix47', 'hard11', 'hard29', 'hard47', 'easy11']) add(`${name} 901x16 d=1 fresh`, { ear: EARS[name], dirs: sphere(16, 901), d: 1, base: 361000, n });
  // 3. Placements and point counts for mix11.
  for (const [pts, seed] of [[8, 902], [32, 903], [16, 904]]) add(`mix11 ${seed}x${pts} d=1 fresh`, { ear: EARS.mix11, dirs: sphere(pts, seed), d: 1, base: 371000, n });
  console.log(JSON.stringify({ n, note: 'counts are [right, wrong, unresolved]; move action; both cadences', runs }, null, 1));
}
module.exports = { condition, recording, resolve };
