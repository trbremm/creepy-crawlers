// The terrain arena's engine: a valley with height and water, shared by volume bugs built from shelf parts. No drawing, so the same
// file runs in the page and under node (docs/terrain/run_node.js). Needs ../arena/parts.js (Sim, VBUG, SEEBUG, LIBBUG), ../arena/arena.js
// (genome helpers) and adders.js (the arrow adder, shelf sum_avg_s1..3, copied from docs/fly/fly_parts.js by build.py) loaded first.
//
// The world (a 60 m square, walled by cliffs; the person asked for "bridges, ridges, canals", 2026-12-08):
//   river   a meandering river from north to south, 3.6 m wide, flowing south; a canal joins it from the east. Water carries a bug
//           downstream and slows it to a third; a bug whose body centre stays in water 3 s drowns (out for the rest of the season).
//   bridges two over the river, one over the canal, 4 m wide (a bug is 0.8 m per segment, 2.6 m wide with its legs).
//   ridge   a cliff ridge across the west bank, from the wall to the river, with one pass; slopes steeper than GMAX block a bug, gentler slopes slow it uphill.
//   hill    a round hill in the south-east with berries on top (food grows there more often).
//   bloom   new food appears mostly in one of the four quarters (north-west, south-west, north-east, south-east), and the bloom moves every 750 ticks (15 s; a season is 3000 ticks, 60 s),
//           so a bug that stays on its bank starves part of the season: crossing pays.
// The new sense, built only from shelf parts and two geometric operations (no new training):
//   shore   a second eye ring, the same trained bearing part, that sees DANGER (water and cliff edges within 4 m) instead of food;
//           its arrow goes through a HALF-TURN seam (away from the danger) and the shelf ARROW ADDER adds it to the food arrow
//           before the steer part:  steer( adder( food arrow, seam(gain x danger arrow) ) ).
(function (root) {
const V = root.VBUG, LB = root.LIBBUG, SB = root.SEEBUG, AR = root.ARENA, AD = root.ADDERS;

// ---------------------------------------------------------------- the valley
const W = { JOIN: 0.3, L: 60, CELL: 0.25, RIV_W: 1.8, CAN_W: 1.6, BR_W: 2.0, GMAX: 0.9, SEE_D: 4.0, CUR: 0.25, SWIM: 0.35, DROWN: 150,
  RIDGE: { a: [-31, -9], b: [-2, 23], h: 4.0, w: 2.0, pass: 0.5, passW: 3.0 }, HILL: { c: [16, -15], h: 2.4, s: 4.5 }, CANAL_Y: 7, BLOOM: 750 };
const riverX = y => 3 * Math.sin(2 * Math.PI * (y + 4) / 34);
const BRIDGES = [{ axis: 'y', at: -19 }, { axis: 'y', at: 17 }, { axis: 'x', at: 19 }];   // river bridges at y = -19, 17; canal bridge at x = 19

function heightAt(x, y) {
  const L = W.L / 2, R = W.RIDGE; let h = 0;
  const edge = Math.max(Math.abs(x), Math.abs(y)) - (L - 1.5); if (edge > 0) h += 6 * edge;                      // the cliff wall round the valley
  const dx = R.b[0] - R.a[0], dy = R.b[1] - R.a[1], len = Math.hypot(dx, dy), s = ((x - R.a[0]) * dx + (y - R.a[1]) * dy) / (len * len);
  if (s > -0.05 && s < 1.05) { const d = Math.abs((x - R.a[0]) * dy - (y - R.a[1]) * dx) / len, sl = Math.min(1, Math.min(s + 0.05, 1.05 - s) / 0.1);
    const amp = R.h * sl * (1 - 0.92 * Math.exp(-((((s - R.pass) * len) / R.passW) ** 2))); h += amp * Math.exp(-((d / R.w) ** 2)); }
  const H = W.HILL; h += H.h * Math.exp(-((x - H.c[0]) ** 2 + (y - H.c[1]) ** 2) / (H.s * H.s));
  return h;
}
function onBridge(x, y) {
  for (const b of BRIDGES) { if (b.axis === 'y' && Math.abs(y - b.at) < W.BR_W && Math.abs(x - riverX(y)) < W.RIV_W + 1.2) return true;
    if (b.axis === 'x' && Math.abs(x - b.at) < W.BR_W && Math.abs(y - W.CANAL_Y) < W.CAN_W + 1.2) return true; }
  return false;
}
function onBridgeNear(x, y) {                     // within 6 m of a bridge (for the drowning record)
  for (const b of BRIDGES) { if (b.axis === 'y' && Math.abs(y - b.at) < W.BR_W + 6 && Math.abs(x - riverX(y)) < W.RIV_W + 6) return true;
    if (b.axis === 'x' && Math.abs(x - b.at) < W.BR_W + 6 && Math.abs(y - W.CANAL_Y) < W.CAN_W + 6) return true; }
  return false;
}
function waterAt(x, y) {                          // 0 dry, 1 river, 2 canal
  if (onBridge(x, y)) return 0;
  if (Math.abs(x - riverX(y)) < W.RIV_W && Math.abs(y) < W.L / 2) return 1;
  if (Math.abs(y - W.CANAL_Y) < W.CAN_W && x > riverX(y) && x < W.L / 2) return 2;
  return 0;
}
function ridgeSide(x, y) { const R = W.RIDGE; return (x - R.a[0]) * (R.b[1] - R.a[1]) - (y - R.a[1]) * (R.b[0] - R.a[0]) < 0 ? 1 : 0; }   // 1 = north-west of the ridge
function regionOf(x, y) { return x < riverX(y) ? (ridgeSide(x, y) ? 0 : 1) : (y > W.CANAL_Y ? 2 : 3); }
const REGION_NAMES = ['north-west', 'south-west', 'north-east', 'south-east'];   // behind the ridge, below it, across the river, across the canal

class Valley {                                    // the valley rasterised once: height, slope, water, danger points for the shore eye
  constructor() {
    const L = W.L, C = W.CELL, n = Math.round(L / C); this.n = n; this.H = new Float32Array(n * n); this.wet = new Uint8Array(n * n); this.cliff = new Uint8Array(n * n);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = -L / 2 + (i + 0.5) * C, y = -L / 2 + (j + 0.5) * C; this.H[j * n + i] = heightAt(x, y); this.wet[j * n + i] = waterAt(x, y); }
    for (let j = 1; j < n - 1; j++) for (let i = 1; i < n - 1; i++) { const k = j * n + i, gx = (this.H[k + 1] - this.H[k - 1]) / (2 * C), gy = (this.H[k + n] - this.H[k - n]) / (2 * C);
      this.cliff[k] = Math.hypot(gx, gy) > W.GMAX ? 1 : 0; }
    for (let i = 0; i < n; i++) { this.cliff[i] = this.cliff[(n - 1) * n + i] = this.cliff[i * n] = this.cliff[i * n + n - 1] = 1; }
    // danger points: bad cells (water or cliff) next to a good cell, thinned to a 0.5 m lattice, in 2 m buckets
    this.pts = []; this.B = 2; this.nb = Math.ceil(L / this.B); this.buckets = Array.from({ length: this.nb * this.nb }, () => []);
    const bad = k => this.wet[k] || this.cliff[k];
    for (let j = 1; j < n - 1; j += 2) for (let i = 1; i < n - 1; i += 2) { const k = j * n + i; if (!bad(k)) continue;
      let edge = false; for (let dj = -2; dj <= 2 && !edge; dj++) for (let di = -2; di <= 2; di++) { const jj = j + dj, ii = i + di; if (jj >= 0 && jj < n && ii >= 0 && ii < n && !bad(jj * n + ii)) { edge = true; break; } }
      if (!edge) continue; const p = [-L / 2 + (i + 0.5) * C, -L / 2 + (j + 0.5) * C, this.wet[k] ? 1 : 2]; this.pts.push(p);
      this.buckets[this.bucket(p[0], p[1])].push(p); }
  }
  idx(x, y) { const n = this.n, i = Math.floor((x + W.L / 2) / W.CELL), j = Math.floor((y + W.L / 2) / W.CELL); return (i < 0 || j < 0 || i >= n || j >= n) ? -1 : j * n + i; }
  h(x, y) { const k = this.idx(x, y); return k < 0 ? 99 : this.H[k]; }
  water(x, y) { const k = this.idx(x, y); return k < 0 ? 0 : this.wet[k]; }
  steep(x, y) { const k = this.idx(x, y); return k < 0 ? 1 : this.cliff[k]; }
  land(x, y) { const k = this.idx(x, y); return k >= 0 && !this.wet[k] && !this.cliff[k]; }
  bucket(x, y) { const nb = this.nb, i = Math.max(0, Math.min(nb - 1, Math.floor((x + W.L / 2) / this.B))), j = Math.max(0, Math.min(nb - 1, Math.floor((y + W.L / 2) / this.B))); return j * nb + i; }
  near(x, y, r) { const out = [], nb = this.nb, i0 = Math.floor((x + W.L / 2) / this.B), j0 = Math.floor((y + W.L / 2) / this.B), k = Math.ceil(r / this.B);
    for (let j = Math.max(0, j0 - k); j <= Math.min(nb - 1, j0 + k); j++) for (let i = Math.max(0, i0 - k); i <= Math.min(nb - 1, i0 + k); i++)
      for (const p of this.buckets[j * nb + i]) if (Math.hypot(p[0] - x, p[1] - y) < r) out.push(p);
    return out; }
}
let VALLEY = null; const valley = () => VALLEY || (VALLEY = new Valley());

function ringEyesR(head, th, pts, N, see) {       // vision.ring_eyes with its own range (SEEBUG.ringEyes uses the food range, 15 m)
  const acc = 0.5 * 2 * Math.PI / N, out = new Array(N).fill(0);
  for (const f of pts) { const dx = f[0] - head[0], dy = f[1] - head[1], near = Math.max(0, 1 - Math.hypot(dx, dy) / see), ang = Math.atan2(dy, dx) - th; if (!near) continue;
    for (let k = 0; k < N; k++) { let dd = 2 * Math.PI * k / N - ang + Math.PI; dd = ((dd % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; out[k] = Math.max(out[k], near * Math.exp(-dd * dd / (2 * acc * acc))); } }
  return out;
}

// ---------------------------------------------------------------- the shore sense: shelf parts and two operations
class Adder {                                     // library/density.DenseStrip [field a, sum part, field b], averaged links (as docs/fly)
  constructor(a) { this.a = a; this.n = a.n; this.i = Int32Array.from(a.W.i); this.j = Int32Array.from(a.W.j); this.w = Float64Array.from(a.W.w); this.h = new Float64Array(a.n); this.tmp = new Float64Array(a.n); }
  step(x, y) {
    const a = this.a, h = this.h, t = this.tmp, AL = AD.ALPHA; t.fill(0); for (let k = 0; k < this.w.length; k++) t[this.i[k]] += this.w[k] * h[this.j[k]];
    for (let k = 0; k < a.n; k++) { if (a.isf[k]) h[k] = x[0] * a.fa[k][0] + x[1] * a.fa[k][1] + y[0] * a.fb[k][0] + y[1] * a.fb[k][1];
      else h[k] = (1 - AL) * h[k] + AL * Math.tanh(a.A[k] * h[k] + t[k] + a.base[k]); }
    let ox = 0, oy = 0; for (let k = 0; k < a.n; k++) if (a.sl[k] === 1) { ox += h[k] * a.rd[k][0]; oy += h[k] * a.rd[k][1]; }
    return [ox, oy];
  }
}
class ExactAdder { constructor() { this.o = [0, 0]; } step(x, y) { const o = this.o; this.o = [x[0] + y[0], x[1] + y[1]]; return o; } }   // one tick late, as the part
function addShore(brain, adderSeed, gain) {       // turn the seer of a library brain into food + seam(danger) -> steer
  const s = brain.seer; if (!s) return false;
  s.add = adderSeed === 'exact' ? new ExactAdder() : new Adder(AD.seeds[adderSeed]); s.gw = gain;
  s.he2 = s.eye.state(); s.hm2 = s.eye.state(); s.mw = [0, 0]; s.mIn = [0, 0]; s.danger = new Array(s.N).fill(0);
  s.step = function (b) {
    const N = this.N, ring = (h1, h2, x) => { const oa = this.eye.step(h1, x.map(v => [v])), ob = this.eye.step(h2, this.mi.map(i => [x[i]]));
      let mx = 0, my = 0; const o = []; for (let i = 0; i < N; i++) { o.push(0.5 * (oa[i][0] + ob[this.mi[i]][0])); const ph = 2 * Math.PI * i / N; mx += o[i] * Math.cos(ph); my += o[i] * Math.sin(ph); }
      return [o, [mx * 2 / N, my * 2 / N]]; };
    // the half-turn seam on the danger join; the joins scale arrows by JOIN into the adder's trained range (|arrow| < 0.5) and back out
    const k = W.JOIN, o2 = this.add.step([k * this.m[0], k * this.m[1]], [-k * this.gw * this.mw[0], -k * this.gw * this.mw[1]]);
    this.mIn = [o2[0] / k, o2[1] / k];
    const st = this.st.step(this.hs, [this.mIn, this.mIn])[1][0];
    const [o, m] = ring(this.he, this.hm, b), [, mw] = ring(this.he2, this.hm2, this.danger); this.o = o; this.m = m; this.mw = mw;
    return st;
  };
  return true;
}

// ---------------------------------------------------------------- genomes: the arena's six slots plus the shore slot
const SLOTS = AR.SLOTS.concat(['shore']), OPTS = Object.assign({}, AR.OPTS, { shore: [null, 1, 2, 3] }), NOPT = SLOTS.map(k => OPTS[k].length);
const DEF = Object.assign({}, AR.DEF, { pop: 24, food: 36, season: 3000, berries: 0.12, bloomShare: 0.6, sGw: 0.15, pShore: 0.08, startShore: 0.25,
  allSeer: 0, shoreAll: undefined, fixed: null, wgain0: 1.5, dangerCliff: 0, seeD: 4 });
let nextId = 1;
const seesWith = gm => OPTS.sense[gm.seeds[2] - 1].seer != null;
function speciesOf(gm) { const s = gm.seeds.slice(); if (s[4] <= 2) s[5] = 1; if (!seesWith(gm)) s[6] = 1; return s.join(''); }   // a shore ring needs the eye ring
function randomGenome(rnd, o) {
  const seeds = NOPT.map(n => 1 + Math.floor(rnd() * n));
  if (o.allSeer) seeds[2] = 4 + Math.floor(rnd() * 3);
  seeds[6] = rnd() < o.startShore ? 2 + Math.floor(rnd() * 3) : 1;
  return { id: nextId++, seeds, ns: 3 + Math.floor(rnd() * 6), gain: 1, wgain: o.wgain0, parent: 0, born: 0, food: null };
}
const copyGenome = g => ({ id: g.id, seeds: g.seeds.slice(), ns: g.ns, gain: g.gain, wgain: g.wgain, parent: g.parent, born: g.born, food: g.food });
function cross(a, b, rnd) { const c = copyGenome(a); for (let i = 0; i < SLOTS.length; i++) if (rnd() < 0.5) c.seeds[i] = b.seeds[i];
  if (rnd() < 0.5) c.ns = b.ns; if (rnd() < 0.5) c.gain = b.gain; if (rnd() < 0.5) c.wgain = b.wgain; return c; }
function mutate(g, rnd, gauss, o) {
  for (let i = 0; i < SLOTS.length; i++) if (rnd() < (i === 6 ? o.pShore : o.pSeed)) { const n = NOPT[i], s = g.seeds[i]; g.seeds[i] = 1 + ((s - 1 + 1 + Math.floor(rnd() * (n - 1))) % n); }
  if (o.allSeer && g.seeds[2] < 4) g.seeds[2] = 4 + (g.seeds[2] - 1) % 3;
  if (rnd() < o.pNs) g.ns = Math.max(3, Math.min(10, g.ns + (rnd() < 0.5 ? -1 : 1)));
  g.gain = Math.max(0.3, Math.min(3, g.gain * Math.exp(o.sGain * gauss()))); g.wgain = Math.max(0.2, Math.min(4, g.wgain * Math.exp(o.sGw * gauss())));
  return g;
}
function specOf(gm) { const o = k => OPTS[k][gm.seeds[SLOTS.indexOf(k)] - 1], sense = o('sense'), legs = o('legs');
  return Object.assign({ name: speciesOf(gm), clock: o('clock'), wave: [o('wave')], cord: [o('cord')], legs, twist: typeof legs === 'string' ? null : o('twist') }, sense); }
function makeBrain(gm, shoreOverride) {
  const b = new LB.Brain(specOf(gm), gm.ns), sh = shoreOverride !== undefined ? shoreOverride : OPTS.shore[gm.seeds[6] - 1];
  b.shoreOn = sh != null && addShore(b, sh, gm.wgain); return b;
}

// ---------------------------------------------------------------- the island in the valley
function rngOf(seed) { return AR.rngOf(seed); }
function gaussOf(rnd) { return () => { let u = 0, v = 0; while (u === 0) u = rnd(); while (v === 0) v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }; }

class Valleyland {
  // opts.fixed: a list of genomes to run unchanged every season (trials); else evolution as in the arena
  constructor(opts = {}) {
    this.o = Object.assign({}, DEF, opts); this.seed = this.o.seed ?? (Math.random() * 1e9 | 0); this.V = valley();
    this.rnd = rngOf(this.seed); this.gauss = gaussOf(this.rnd); this.gen = 0; this.history = []; this.best = null; this.firstSeen = {};
    this.genomes = this.o.fixed ? this.o.fixed.map(copyGenome) : Array.from({ length: this.o.pop }, () => randomGenome(this.rnd, this.o));
    this.startSeason();
  }
  landPoint(test) { for (let k = 0; k < 2000; k++) { const L = W.L - 4, p = [(this.rnd() - 0.5) * L, (this.rnd() - 0.5) * L]; if (this.V.land(p[0], p[1]) && (!test || test(p))) return p; } return [W.L / 4, 0]; }
  bloomRegion() { return Math.floor(this.t / W.BLOOM) % 4; }
  placeFood() {
    const r = this.rnd(), H = W.HILL;
    if (r < this.o.berries) { const p = this.landPoint(q => Math.hypot(q[0] - H.c[0], q[1] - H.c[1]) < 3.2); return p.concat(['berry']); }
    if (r < this.o.berries + this.o.bloomShare) { const g = this.bloomRegion(); return this.landPoint(q => regionOf(q[0], q[1]) === g).concat(['bloom']); }
    return this.landPoint().concat(['grass']);
  }
  startSeason() {
    const o = this.o; this.t = 0;
    for (const g of this.genomes) { const k = speciesOf(g); if (!(k in this.firstSeen)) this.firstSeen[k] = this.gen; }
    this.bugs = this.genomes.map(g => {
      const e = new V.VMilli(g.ns); e.reset(); e.pos = this.landPoint(p => this.V.land(p[0] + 2, p[1]) && this.V.land(p[0] - 2, p[1]) && this.V.land(p[0], p[1] + 2) && this.V.land(p[0], p[1] - 2));
      e.th = this.rnd() * 2 * Math.PI; const b = makeBrain(g, o.shoreAll);
      return { g, e, b, food: 0, dead: false, wet: 0, drownedAt: null, region: regionOf(...e.pos), cross: 0, bridge: 0, swam: 0, blocked: 0, climb: 0, berries: 0, path: [] };
    });
    this.food = Array.from({ length: o.food }, () => this.placeFood());
  }
  step() {
    const o = this.o, V0 = this.V, dt = 0.02;
    for (const B of this.bugs) {
      if (B.dead) continue;
      const e = B.e, h = e.head(), eye = SB.ringEyes(h, e.th, this.food, B.b.seer ? B.b.seer.N : 12);
      if (B.b.shoreOn) { const r = o.seeD || W.SEE_D; let pts = V0.near(h[0], h[1], r); if (o.dangerCliff === 0) pts = pts.filter(p => p[2] === 1); B.b.seer.danger = ringEyesR(h, e.th, pts, B.b.seer.N, r); }
      const ey = B.b.seer ? eye : this.twoEyes(h, e.th);
      const old = e.pos.slice(), h0 = V0.h(old[0], old[1]);
      e.step(B.b.step(ey.map(v => v * B.g.gain), e.a, e.h));
      let d = [e.pos[0] - old[0], e.pos[1] - old[1]]; const len = Math.hypot(d[0], d[1]);
      const inW = V0.water(old[0], old[1]);
      if (inW) { d = [d[0] * W.SWIM, d[1] * W.SWIM]; const c = inW === 1 ? [0, -W.CUR] : [-W.CUR, 0]; d[0] += c[0] * dt; d[1] += c[1] * dt; }
      let nx = old[0] + d[0], ny = old[1] + d[1];
      if (len > 1e-9 && !inW) { const g = (V0.h(nx, ny) - h0) / len;
        if (g > 0 && V0.steep(nx, ny)) { nx = old[0]; ny = old[1]; B.blocked++; }                       // a cliff: the step does not happen
        else { const f = g > 0 ? Math.max(0.15, 1 - g / W.GMAX) : Math.min(1.3, 1 - 0.5 * g); nx = old[0] + f * d[0]; ny = old[1] + f * d[1]; if (g > 0.15) B.climb++; } }
      e.pos = [nx, ny];
      if (V0.water(nx, ny)) { B.wet++; B.swam++; if (B.wet >= W.DROWN) { B.dead = true; B.drownedAt = this.t; B.drownPos = [nx, ny]; B.drownNear = onBridgeNear(nx, ny); continue; } } else B.wet = 0;
      if (V0.water(nx, ny) === 0) { const r = regionOf(nx, ny); if (r !== B.region) { B.cross++; if (onBridge(nx, ny) || onBridge(old[0], old[1])) B.bridge++; B.region = r; } }
      const h2 = e.head();
      for (let i = 0; i < this.food.length; i++) { const f = this.food[i];
        if (Math.hypot(f[0] - h2[0], f[1] - h2[1]) < o.eat) { B.food++; if (f[2] === 'berry') B.berries++; this.food[i] = this.placeFood(); B.ate = this.t; } }
      if (this.t % 25 === 0) { B.path.push(e.pos.slice()); if (B.path.length > 24) B.path.shift(); }
    }
    this.t++;
    if (this.t >= o.season) { this.endSeason(); return true; }
    return false;
  }
  twoEyes(head, th) { const K = V.parts.consts, out = [0, 0];
    for (const f of this.food) { const dx = f[0] - head[0], dy = f[1] - head[1], d = Math.hypot(dx, dy); if (d >= K.SEE) continue; const a = Math.atan2(dy, dx) - th;
      for (let q = 0; q < 2; q++) out[q] = Math.max(out[q], (1 - d / K.SEE) * Math.max(0, Math.cos(a - K.EYES[q]))); }
    return out; }
  endSeason() {
    const o = this.o, bugs = this.bugs.slice(); for (const B of bugs) B.g.food = B.food;
    const stat = k => bugs.reduce((a, B) => a + (typeof k === 'function' ? k(B) : B[k]), 0);
    const shoreOn = bugs.filter(B => B.b.shoreOn), shoreOff = bugs.filter(B => !B.b.shoreOn), mean = (L, k) => L.length ? L.reduce((a, B) => a + (typeof k === 'function' ? k(B) : B[k]), 0) / L.length : null;
    bugs.sort((a, b) => b.food - a.food || a.g.id - b.g.id);
    const foods = bugs.map(B => B.food), species = {}; for (const B of bugs) { const k = speciesOf(B.g); species[k] = (species[k] || 0) + 1; }
    const champ = copyGenome(bugs[0].g);
    this.history.push({ gen: this.gen, best: foods[0], mean: stat('food') / bugs.length, median: foods[foods.length >> 1], worst: foods[foods.length - 1], species, champ,
      meanNs: stat(B => B.g.ns) / bugs.length, drowned: stat(B => B.dead ? 1 : 0), cross: stat('cross'), bridge: stat('bridge'), swamTicks: stat('swam'), blocked: stat('blocked'), berries: stat('berries'),
      shoreShare: shoreOn.length / bugs.length, seerShare: bugs.filter(B => B.b.seer).length / bugs.length, meanWgain: mean(shoreOn, B => B.g.wgain),
      foodShore: mean(shoreOn, 'food'), foodNo: mean(shoreOff, 'food'), drownShore: mean(shoreOn, B => B.dead ? 1 : 0), drownNo: mean(shoreOff, B => B.dead ? 1 : 0),
      perBug: o.fixed ? bugs.map(B => ({ id: B.g.id, food: B.food, dead: B.dead, drownPos: B.drownPos, drownNear: B.drownNear, cross: B.cross, bridge: B.bridge, swam: B.swam, blocked: B.blocked, berries: B.berries })) : undefined });
    if (!this.best || champ.food > this.best.food) this.best = Object.assign(champ, { gen: this.gen });
    if (o.fixed) { this.gen++; this.startSeason(); return; }
    const ranked = bugs.map(B => B.g), next = ranked.slice(0, o.elite).map(copyGenome);
    const pick = () => { let w = null; for (let i = 0; i < o.tour; i++) { const c = ranked[Math.floor(this.rnd() * ranked.length)]; if (!w || c.food > w.food) w = c; } return w; };
    while (next.length < o.pop) { const a = pick(); let c = this.rnd() < o.cross ? cross(a, pick(), this.rnd) : copyGenome(a);
      c = mutate(c, this.rnd, this.gauss, o); c.parent = a.id; c.id = nextId++; c.born = this.gen + 1; c.food = null; next.push(c); }
    this.genomes = next; this.gen++; this.startSeason();
  }
}

const TERRAIN = { W, BRIDGES, riverX, heightAt, waterAt, onBridge, regionOf, REGION_NAMES, valley, Valleyland, makeBrain, addShore, speciesOf, specOf, randomGenome, copyGenome, SLOTS, OPTS, NOPT, DEF, ringEyesR, Adder };
root.TERRAIN = TERRAIN;
if (typeof module !== 'undefined') module.exports = TERRAIN;
})(typeof window !== 'undefined' ? window : globalThis);
