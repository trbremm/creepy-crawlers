// Shared by the kraken probes: the shelf runtime in Node, the genome with its grown ring, a maker for [body, brain].
const path = require('path'), fs = require('fs');
const ROOT = path.join(__dirname, '..'), W0 = path.join(ROOT, 'walk/web/');
const S = require(W0 + 'sim.js'); globalThis.Sim = S;
const V = require(W0 + 'vbug.js'); V.load(require(W0 + 'vbug_parts.json')); globalThis.VBUG = V;
const SB = require(W0 + 'seebug.js'); SB.load(require(W0 + 'seebug_parts.json')); globalThis.SEEBUG = SB;
const LB = require(W0 + 'libbug.js'); globalThis.LIBBUG = LB;
const WA = require(path.join(ROOT, 'water/web/water.js')); WA.load(require(path.join(ROOT, 'water/web/water_parts.json')));
const K = require(path.join(ROOT, 'docs/kraken/kraken.js'));
const json = p => JSON.parse(fs.readFileSync(path.join(ROOT, p), 'utf8'));
const card = json('autobrain/bodies/kraken.body.json'), shape = json('kraken/kraken.shape.json');
const genome = json('kraken/genome.json');
genome.ring = json(path.join(genome.beat.grown, 'descriptor.json')).modules.ring.nodes;
const mixOf = i => ({ bearing: `bearing_s${i}`, steer: `steer_s${i}`, cord: genome.grip.cord });
function make({ mix = 1, axis = 'plain', inertia = true, cut = {}, belief = null, steerMeans = 1 } = {}) {
  const sh = JSON.parse(JSON.stringify(shape)); sh.funnel.axis = axis;
  const plan = K.grow(card, sh); if (plan.problems.length) throw new Error(plan.problems.join('; '));
  return [new K.Body(plan, { inertia, jetN: genome.jet.newtons, funnelMax: genome.funnel.max_rad }), new K.Brain(genome, plan, mixOf(mix), { cut, belief, steerMeans })];
}
module.exports = { ROOT, K, SB, LB, WA, card, shape, genome, make, mixOf, json };
