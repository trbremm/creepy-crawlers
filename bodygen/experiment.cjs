// What must a typed port carry? One brain design, 25 grown fish bodies, six ways to set the steer gain.
//   node bodygen/experiment.cjs            -> bodygen/results/effect.json      (env WORLDS=8, TUNE=4, OUT)
//   SHARD=i/n runs every n-th body (results/<OUT>.shard<i>.json); MERGE=n joins the shards. bodygen/run.sh does both.
// Design and predictions: log/2026-12-13/2219-procedural-bodies-from-the-genome-what-a-typed.md
const fs = require('fs'), path = require('path'), L = require('./lab.cjs'); const { WA, BG } = L;
const WORLDS = +(process.env.WORLDS || 8), TUNE = +(process.env.TUNE || 4), OUT = process.env.OUT || 'effect';
const card0 = L.json('autobrain/bodies/fish.body.json'), shape0 = L.json('bodygen/shapes/fish.shape.json');
const TYPED = card0.numbers.steer_gain, AMP = card0.numbers.wave_amp, GRID = [0.125, 0.25, 0.5, 0.75, 1, 1.5, 2, 3].map(k => k * TYPED);

// the family: the hand fish first, then 24 draws from the shape space (seeded)
function genome(pieces, L_, fin, head, axis = 'plain') {
  const card = JSON.parse(JSON.stringify(card0)); card.body.segments = pieces; card.actions.bends.size = pieces;
  const shape = JSON.parse(JSON.stringify(shape0)); shape.head = { length: head, width: head / 2 }; shape.spine = { piece_length: L_, tail_fin: fin, axis };
  return { card, shape, pieces, piece_length: L_, tail_fin: fin, head };
}
const rnd = L.mulberry32(20261213), r2 = x => Math.round(x * 100) / 100, pick = a => a[Math.floor(rnd() * a.length)];
const family = [genome(12, 0.25, 3, 0.5)];
for (let k = 0; k < 24; k++) family.push(genome(pick([6, 8, 10, 12, 14, 16, 20, 24]), r2(0.15 + 0.25 * rnd()), r2(1 + 4 * rnd()), r2(0.3 + 0.6 * rnd())));
if (process.env.NB) family.length = +process.env.NB;      // smoke tests only

const make = (g, mix, gain, axis) => { const shape = axis ? Object.assign({}, g.shape, { spine: Object.assign({}, g.shape.spine, { axis }) }) : g.shape;
  return [BG.waterBody(BG.grow(g.card, shape), WA), new L.GenomeBrain(g.card, L.mixOf(mix), { amp: AMP, gain })]; };
const food = (g, mix, gain, seeds, axis) => { let e = 0, c = 0; for (const w of seeds) { const [b, br] = make(g, mix, gain, axis), r = L.day(b, br, w); e += r.eaten; c += r.cord || 0; } return { eaten: e / seeds.length, cord: c / seeds.length }; };
const TEST = Array.from({ length: WORLDS }, (_, i) => 5000 + i), TUNEW = Array.from({ length: TUNE }, (_, i) => 7000 + i);

const [SH, NSH] = (process.env.SHARD || '0/1').split('/').map(Number), mine = k => k % NSH === SH;
const t0 = Date.now(), ref = L.probe(() => make(family[0], 1, TYPED)), rows = [];
console.log(`reference (hand fish, typed gain ${TYPED}): one unit of steer turns ${ref.rate.toFixed(3)} rad/s, ${ref.curve.toFixed(3)} rad/m, speed ${ref.speed.toFixed(2)} m/s`);
family.forEach((g, k) => {
  if (process.env.MERGE) return;
  const plan = BG.grow(g.card, g.shape); if (plan.problems.length) throw new Error(plan.problems.join(';'));
  const refused = k && g.pieces !== 12 ? BG.match(plan.ports, { senses: card0.senses, actions: card0.actions }).length > 0 : null;
  const first = L.probe(() => make(g, 1, TYPED));
  const cr = L.calibrate(gn => make(g, 1, gn), TYPED, 'rate', ref.rate), cc = L.calibrate(gn => make(g, 1, gn), TYPED, 'curve', ref.curve);
  const mfirst = L.probe(() => make(g, 1, TYPED, 'mirrored')), mcc = L.calibrate(gn => make(g, 1, gn, 'mirrored'), TYPED, 'curve', ref.curve);
  const tune = mine(k) ? GRID.map(gn => food(g, 1, gn, TUNEW).eaten) : [0], tuned = GRID[tune.indexOf(Math.max(...tune))];
  const gains = { typed: TYPED, rule: TYPED * 12 / g.pieces, rate: cr.gain, curve: cc.gain, tuned };
  if (process.env.VERBOSE) console.error('calibrated', k, ((Date.now() - t0) / 1000).toFixed(0) + 's');
  rows.push({ k, pieces: g.pieces, piece_length: g.piece_length, tail_fin: g.tail_fin, head: g.head, refused_12_joint_brain: refused, first, mirrored_first: mfirst, gains, mirrored_gain: mcc.gain, tune, calib: { rate: cr.log, curve: cc.log }, arms: {} });
});
if (!process.env.MERGE) rows.forEach((r, k) => { r.gains.shuffled = rows[(k + 7) % rows.length].gains.curve; });
if (process.env.MERGE) { for (let i = 0; i < +process.env.MERGE; i++) for (const r of JSON.parse(fs.readFileSync(path.join(__dirname, 'results', `${OUT}.shard${i}.json`))).bodies) rows[r.k] = r; }
else rows.forEach((r, k) => {
  if (!mine(k)) return;
  const g = family[k];
  for (const arm of ['typed', 'rule', 'rate', 'curve', 'shuffled', 'tuned']) r.arms[arm] = [1, 2, 3].map(i => food(g, i, r.gains[arm], TEST));
  r.arms.mirror_typed = [1, 2, 3].map(i => food(g, i, TYPED, TEST, 'mirrored'));
  r.arms.mirror_curve = [1, 2, 3].map(i => food(g, i, r.mirrored_gain, TEST, 'mirrored'));
  const m = a => (r.arms[a].reduce((s, x) => s + x.eaten, 0) / 3).toFixed(1);
  console.log(`${String(k).padStart(2)} n${String(r.pieces).padStart(2)} L${r.piece_length.toFixed(2)} fin${r.tail_fin.toFixed(1)} head${r.head.toFixed(2)} | gain typed ${TYPED} rule ${r.gains.rule.toFixed(3)} rate ${r.gains.rate.toFixed(3)} curve ${r.gains.curve.toFixed(3)} tuned ${r.gains.tuned.toFixed(3)} | food typed ${m('typed')} rule ${m('rule')} rate ${m('rate')} curve ${m('curve')} shuf ${m('shuffled')} tuned ${m('tuned')} | mirror typed ${m('mirror_typed')} curve ${m('mirror_curve')} | cord ${r.arms.typed[0].cord.toFixed(2)} [${((Date.now() - t0) / 1000).toFixed(0)}s]`);
});
if (NSH > 1) { fs.writeFileSync(path.join(__dirname, 'results', `${OUT}.shard${SH}.json`), JSON.stringify({ bodies: rows.filter((r, k) => mine(k)) })); process.exit(0); }
const arms = Object.keys(rows[0].arms), mean = a => rows.reduce((s, r) => s + r.arms[a].reduce((q, x) => q + x.eaten, 0) / 3, 0) / rows.length;
const byMix = a => [0, 1, 2].map(i => rows.reduce((s, r) => s + r.arms[a][i].eaten, 0) / rows.length);
const summary = {}; for (const a of arms) summary[a] = { mean: +mean(a).toFixed(2), by_mix: byMix(a).map(v => +v.toFixed(2)), bodies_at_least_typed: rows.filter(r => r.arms[a].reduce((q, x) => q + x.eaten, 0) >= r.arms.typed.reduce((q, x) => q + x.eaten, 0)).length };
console.log(JSON.stringify(summary, null, 1));
fs.writeFileSync(path.join(__dirname, 'results', OUT + '.json'), JSON.stringify({ made_by: 'bodygen/experiment.cjs', worlds: TEST, tune_worlds: TUNEW, mixes: [1, 2, 3], typed: TYPED, amp: AMP, grid: GRID, reference: ref, summary, bodies: rows }, null, 1));
