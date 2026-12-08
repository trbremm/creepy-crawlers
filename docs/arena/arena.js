// The evolution arena's engine: no drawing, so the same file runs in the page and under node (docs/arena/run_node.js).
// Needs parts.js (Sim + VBUG, copied from the critters toy by build.py) loaded first.
//
// Every bug is the critters toy's Volume bug: a body of `ns` segments with one leg pair each, run only by trained volume
// parts joined at ports (clock ring -> wave chain, eyes -> seek -> cord, both -> one leg part per leg). Nothing here is
// trained by gradient. Evolution only chooses among the parts that already exist and nudges them:
//   - which trained seed fills each of the four slots (wave, cord, leg, seek: 3 seeds each, 81 combinations),
//   - the number of segments (3 to 10),
//   - a small shift added to the 16 point biases of the seek part and of the leg part,
//   - the gain on the two eyes.
// A generation is one season in a shared world (a square that wraps round, so there are no walls the bugs cannot sense):
// food is shared and taken by whoever reaches it first; the score is food eaten. Then the next generation is bred from
// the best (elites kept, tournament picks, crossover per slot, mutation).
//
// Built as one Island so migration can be added later: island.emigrants(k) hands out the best genomes as plain JSON,
// island.immigrate(list) takes genomes in and they replace the worst at the next breeding.
(function (root) {
const V = root.VBUG;
const KC = () => V.parts.consts;

function rngOf(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function gaussOf(rnd) { return () => { let u = 0, v = 0; while (u === 0) u = rnd(); while (v === 0) v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }; }

const SLOTS = ['wave', 'cord', 'leg', 'seek'];
const NS_MIN = 3, NS_MAX = 10;
const DEF = { pop: 24, food: 36, size: 60, season: 2000, eat: 0.9, elite: 2, tour: 3, cross: 0.5,
  pSeed: 0.08, pNs: 0.25, pBias: 0.5, sBias: 0.06, sGain: 0.12, spiders: 0, spiderV: 0.9, spiderSee: 10 };

// ---------- genomes (plain JSON, so they can travel between islands later) ----------
let nextId = 1;
function speciesOf(gm) { return gm.seeds.join(''); }
function randomGenome(rnd) {
  return { id: nextId++, seeds: SLOTS.map(() => 1 + Math.floor(rnd() * 3)), ns: 3 + Math.floor(rnd() * 6), gain: 1,
    dSeek: new Array(16).fill(0), dLeg: new Array(16).fill(0), parent: 0, born: 0, food: null };
}
function copyGenome(g) { return { id: g.id, seeds: g.seeds.slice(), ns: g.ns, gain: g.gain, dSeek: g.dSeek.slice(), dLeg: g.dLeg.slice(), parent: g.parent, born: g.born, food: g.food }; }
function cross(a, b, rnd) {
  const c = copyGenome(a);
  for (let i = 0; i < 4; i++) if (rnd() < 0.5) c.seeds[i] = b.seeds[i];
  if (rnd() < 0.5) c.ns = b.ns; if (rnd() < 0.5) c.gain = b.gain;
  if (rnd() < 0.5) c.dSeek = b.dSeek.slice(); if (rnd() < 0.5) c.dLeg = b.dLeg.slice();
  return c;
}
function mutate(g, rnd, gauss, o) {
  for (let i = 0; i < 4; i++) if (rnd() < o.pSeed) { const s = g.seeds[i]; g.seeds[i] = 1 + ((s - 1 + 1 + Math.floor(rnd() * 2)) % 3); }   // another of the 3 trained seeds
  if (rnd() < o.pNs) g.ns = Math.max(NS_MIN, Math.min(NS_MAX, g.ns + (rnd() < 0.5 ? -1 : 1)));
  if (rnd() < o.pBias) g.dSeek = g.dSeek.map(v => Math.max(-1, Math.min(1, v + o.sBias * gauss())));
  if (rnd() < o.pBias) g.dLeg = g.dLeg.map(v => Math.max(-1, Math.min(1, v + o.sBias * gauss())));
  g.gain = Math.max(0.3, Math.min(3, g.gain * Math.exp(o.sGain * gauss())));
  return g;
}
function shifted(part, d) { if (!d.some(v => v)) return part; return Object.assign({}, part, { bias: part.bias.map((b, k) => b + d[k]) }); }

// A brain from a genome: the toy's VBUG.Brain with the chosen parts (bias-shifted copies), built the same way.
function makeBrain(gm) {
  const P = V.parts, K = KC(), [w, c, l, s] = gm.seeds.map(String);
  const b = Object.create(V.Brain.prototype);
  b.bug = gm.seeds.join(''); b.kind = 'vbug';
  b.parts = { wave: P.wave[w], cord: P.cord[c], leg: shifted(P.leg[l], gm.dLeg), seek: shifted(P.seek[s], gm.dSeek) };
  b.clock = new V.Clock(b.parts.wave, K.RING);
  b.seekR = new V.Ribbon([b.parts.seek], new Array(K.SEEK_NSLICE).fill(0)); b.hs = b.seekR.state();
  b.legL = new V.Ribbon([b.parts.leg], new Array(K.LEG_NSLICE).fill(0)); b.legR = new V.Ribbon([V.reflect(b.parts.leg)], new Array(K.LEG_NSLICE).fill(0));
  b.c_out = 0; b.s_out = 0; b.t = 0; b.resize(gm.ns);
  return b;
}

// ---------- the island: one population, one world ----------
class Island {
  constructor(opts = {}) {
    this.o = Object.assign({}, DEF, opts); this.seed = this.o.seed ?? (Math.random() * 1e9 | 0);
    this.rnd = rngOf(this.seed); this.gauss = gaussOf(this.rnd);
    this.gen = 0; this.history = []; this.best = null; this.incoming = []; this.firstSeen = {};
    this.genomes = Array.from({ length: this.o.pop }, () => randomGenome(this.rnd));
    this.startSeason();
  }
  wrap(d) { const L = this.o.size; return d - L * Math.round(d / L); }            // shortest way round the square
  place() { const L = this.o.size; return [(this.rnd() - 0.5) * L, (this.rnd() - 0.5) * L]; }
  startSeason() {
    const o = this.o;
    for (const g of this.genomes) { const k = speciesOf(g); if (!(k in this.firstSeen)) this.firstSeen[k] = this.gen; }
    this.bugs = this.genomes.map(g => {
      const e = new V.VMilli(g.ns); e.reset(); e.pos = this.place(); e.th = this.rnd() * 2 * Math.PI;
      return { g, e, b: makeBrain(g), food: 0, dead: false, path: [] };
    });
    this.food = Array.from({ length: o.food }, () => this.place());
    this.spiders = Array.from({ length: o.spiders }, () => ({ p: this.place(), th: this.rnd() * 6.28, rest: 0 }));
    this.t = 0;
  }
  eyes(head, th) {                                  // seek.eyes on the wrapped square: brightness of the left and right eye
    const K = KC(), out = [0, 0];
    for (const f of this.food) { const dx = this.wrap(f[0] - head[0]), dy = this.wrap(f[1] - head[1]), d = Math.hypot(dx, dy); if (d >= K.SEE) continue;
      const a = Math.atan2(dy, dx) - th;
      for (let q = 0; q < 2; q++) out[q] = Math.max(out[q], (1 - d / K.SEE) * Math.max(0, Math.cos(a - K.EYES[q]))); }
    return out;
  }
  // one tick (0.02 s) for every bug; returns true when the season just ended
  step() {
    const o = this.o, L = o.size;
    for (const B of this.bugs) {
      if (B.dead) continue;
      const e = B.e, h = e.head(), ey = this.eyes(h, e.th);
      e.step(B.b.step([ey[0] * B.g.gain, ey[1] * B.g.gain], e.a, e.h));
      if (Math.abs(e.pos[0]) > L / 2) e.pos[0] -= L * Math.sign(e.pos[0]);
      if (Math.abs(e.pos[1]) > L / 2) e.pos[1] -= L * Math.sign(e.pos[1]);
      const h2 = e.head();
      for (let i = 0; i < this.food.length; i++) { const f = this.food[i];
        if (Math.hypot(this.wrap(f[0] - h2[0]), this.wrap(f[1] - h2[1])) < o.eat) { B.food++; this.food[i] = this.place(); B.ate = this.t; } }
      if (this.t % 25 === 0) { B.path.push(e.pos.slice()); if (B.path.length > 24) B.path.shift(); }
    }
    for (const S of this.spiders) this.spiderStep(S);
    this.t++;
    if (this.t >= o.season) { this.endSeason(); return true; }
    return false;
  }
  spiderStep(S) {                                   // a hand-written hunter (not a volume): walks to the nearest live bug it can see
    const o = this.o, L = o.size, dt = 0.02;
    if (S.rest > 0) { S.rest--; return; }
    let best = null, bd = o.spiderSee;
    for (const B of this.bugs) { if (B.dead) continue; const d = Math.hypot(this.wrap(B.e.pos[0] - S.p[0]), this.wrap(B.e.pos[1] - S.p[1])); if (d < bd) { bd = d; best = B; } }
    if (best) { const want = Math.atan2(this.wrap(best.e.pos[1] - S.p[1]), this.wrap(best.e.pos[0] - S.p[0])); let dth = want - S.th; dth = Math.atan2(Math.sin(dth), Math.cos(dth)); S.th += Math.max(-0.08, Math.min(0.08, dth)); }
    else S.th += 0.05 * (this.rnd() - 0.5);
    S.p[0] += o.spiderV * dt * Math.cos(S.th); S.p[1] += o.spiderV * dt * Math.sin(S.th);
    for (let k = 0; k < 2; k++) if (Math.abs(S.p[k]) > L / 2) S.p[k] -= L * Math.sign(S.p[k]);
    if (best && bd < 0.9) { best.dead = true; best.deadAt = this.t; S.rest = 150; }
  }
  // score, record, breed
  endSeason() {
    const o = this.o, bugs = this.bugs.slice();
    for (const B of bugs) B.g.food = B.food;
    bugs.sort((a, b) => b.food - a.food || a.g.id - b.g.id);
    const foods = bugs.map(B => B.food), mean = foods.reduce((a, b) => a + b, 0) / foods.length;
    const species = {}; for (const B of bugs) { const k = speciesOf(B.g); species[k] = (species[k] || 0) + 1; }
    const champ = copyGenome(bugs[0].g);
    this.history.push({ gen: this.gen, best: foods[0], mean, median: foods[foods.length >> 1], worst: foods[foods.length - 1], species, champ,
      meanNs: bugs.reduce((a, B) => a + B.g.ns, 0) / bugs.length, caught: bugs.filter(B => B.dead).length });
    if (!this.best || champ.food > this.best.food) this.best = Object.assign(champ, { gen: this.gen });
    // breed: elites as they are, the rest from tournaments; migrants (if any) take the last places
    const ranked = bugs.map(B => B.g), next = ranked.slice(0, o.elite).map(copyGenome);
    const pick = () => { let w = null; for (let i = 0; i < o.tour; i++) { const c = ranked[Math.floor(this.rnd() * ranked.length)]; if (!w || c.food > w.food) w = c; } return w; };
    const room = o.pop - Math.min(this.incoming.length, o.pop - o.elite);
    while (next.length < room) {
      const a = pick(); let c = this.rnd() < o.cross ? cross(a, pick(), this.rnd) : copyGenome(a);
      c = mutate(c, this.rnd, this.gauss, o); c.parent = a.id; c.id = nextId++; c.born = this.gen + 1; c.food = null; next.push(c);
    }
    for (const m of this.incoming.splice(0)) if (next.length < o.pop) next.push(Object.assign(copyGenome(m), { id: nextId++, born: this.gen + 1, food: null }));
    this.genomes = next; this.gen++; this.startSeason();
  }
  // ---------- hooks for island migration (not used yet) ----------
  emigrants(k = 2) { return this.genomes.slice(0, k).map(copyGenome); }   // after breeding the elites come first
  immigrate(list) { for (const g of list) this.incoming.push(copyGenome(g)); }
}

const ARENA = { Island, makeBrain, speciesOf, randomGenome, mutate, cross, SLOTS, DEF, rngOf };
root.ARENA = ARENA;
if (typeof module !== 'undefined') module.exports = ARENA;
})(typeof window !== 'undefined' ? window : globalThis);
