// Shared by the bodygen probes: the runtime (shelf parts in JS), a fish brain built from the genome, a day in the
// water, and the birth probe. Nothing is trained here.
const path = require('path'), fs = require('fs');
const ROOT = path.join(__dirname, '..'), W0 = path.join(ROOT, 'walk/web/');
const S = require(W0 + 'sim.js'); globalThis.Sim = S;
const V = require(W0 + 'vbug.js'); V.load(require(W0 + 'vbug_parts.json')); globalThis.VBUG = V;
const SB = require(W0 + 'seebug.js'); SB.load(require(W0 + 'seebug_parts.json')); globalThis.SEEBUG = SB;
const LB = require(W0 + 'libbug.js'); globalThis.LIBBUG = LB;
const WA = require(path.join(ROOT, 'water/web/water.js')); WA.load(require(path.join(ROOT, 'water/web/water_parts.json')));
const BG = require(path.join(ROOT, 'docs/bodygen/grow.js'));
const { GenomeBrain, probe, calibrate, mulberry32, newFood } = require(path.join(ROOT, 'docs/bodygen/brain.js'));
const json = p => JSON.parse(fs.readFileSync(path.join(ROOT, p), 'utf8'));

// one 60 s day (water/twowant.py day): 10 food in a 20 m disc, eaten within 1.5 m of the nose
function day(body, brain, seed, secs = 60, trace = null) {
  const rnd = mulberry32(seed), WC = WA.WC; body.reset(0, 0, rnd() * 2 * Math.PI); let food = newFood(rnd, WC.NFOOD, WC.R_ARENA), eaten = 0, sTail = 0, sHead = 0;
  const T = Math.round(secs / WC.DT);
  for (let t = 0; t < T; t++) {
    const eye = SB.ringEyes(body.noseWorld(), body.th, food, brain.neye); body.step([brain.step(eye)]);
    sHead += Math.abs(brain.s0); sTail += Math.abs(brain.s[brain.s.length - 1]);
    const n = body.noseWorld();
    for (let i = 0; i < food.length; i++) if (Math.hypot(food[i][0] - n[0], food[i][1] - n[1]) < WC.EAT) { eaten++; food[i] = newFood(rnd, 1, WC.R_ARENA)[0]; }
    const r = Math.hypot(body.x, body.y); if (r > WC.R_ARENA) { body.x *= WC.R_ARENA / r; body.y *= WC.R_ARENA / r; }
    if (trace) trace.push([body.x, body.y, body.th]);
  }
  return { eaten, dist: body.dist, cord: sHead > 0 ? sTail / sHead : null };
}
const mixOf = i => ({ clock: ['wave_invert_s2', 'wave_invert_s3', 'wave_invert_s2'][i - 1], wave: 'wave_body_avg_s2', cord: 'relay_avg_s3', bearing: `bearing_s${i}`, steer: `steer_s${i}` });
module.exports = { ROOT, WA, SB, LB, BG, GenomeBrain, probe, calibrate, mulberry32, newFood, day, mixOf, json };
