// The seeing bug in the browser (library/arena.py stage VC, LOG 2026-12-08 13:14): a JavaScript port of library/port.py (Strip, the
// standard field port), library/compose.py (Chain, Ring, Brain with a seer and old legs) and library/vision.py (ring_eyes, Seer).
// Parts: seebug_parts.json (library/export_js.py); the old legs and the Ribbon runner come from vbug.js (load that first).
// Checked against Python by seebug_test.js (library/results/js_ref_seer_*.json).
(function (root) {
const V = root.VBUG || (typeof require !== 'undefined' ? require('./vbug.js') : null);
let P = null, KS = null;
const KC = () => V.parts.consts;

// ---------- a strip: part slices and field slices, links from distances as port.Strip ----------
function stripPairs(S, loop, K) {
  const out = [];
  for (let i = 0; i < S * K; i++) { const sl = Math.floor(i / K), seen = new Set();
    for (let off = -2; off <= 2; off++) { if (loop && S < 5 && (off === -2 || off === 2)) continue; let sj = sl + off; if (!loop && (sj < 0 || sj >= S)) continue; sj = ((sj % S) + S) % S;
      for (let k = 0; k < K; k++) { const j = sj * K + k; if (j !== i && !seen.has(j)) { seen.add(j); out.push([i, j]); } } } }
  return out;
}
class Strip {
  constructor(slots, loop = false) {                 // slots: part objects (r, th, z, B, G, A, base) or null for a field slice
    const c = KC(), K = c.K, S = slots.length, N = S * K; this.K = K; this.S = S; this.N = N;
    const FTH = Array.from({ length: K }, (_, k) => 2 * Math.PI * k / K), first = slots.find(p => p);
    this.isF = slots.map(p => !p); this.fidx = []; slots.forEach((p, i) => { if (!p) this.fidx.push(i); });
    const r = new Float64Array(N), th = new Float64Array(N), z = new Float64Array(N); this.A = new Float64Array(N); this.base = new Float64Array(N);
    for (let n = 0; n < N; n++) { const s = Math.floor(n / K), k = n % K, p = slots[s];
      if (p) { r[n] = p.r[k]; th[n] = p.th[k]; z[n] = p.z[k]; this.A[n] = p.A; this.base[n] = p.base[k]; } else { r[n] = KS.FIELD_R; th[n] = FTH[k]; z[n] = KS.FIELD_Z; } }
    const I = [], J = [], Wv = [];
    for (const [i, j] of stripPairs(S, loop, K)) {
      let dz = (Math.floor(j / K) + z[j]) - (Math.floor(i / K) + z[i]); if (loop) dz = (((dz + S / 2) % S) + S) % S - S / 2;
      const dx = r[j] * Math.cos(th[j]) - r[i] * Math.cos(th[i]), dy = r[j] * Math.sin(th[j]) - r[i] * Math.sin(th[i]);
      const d = Math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9), win = Math.max(0, 1 - (d / c.REACH) ** 2) ** 2, p = slots[Math.floor(i / K)] || first;
      let w = 0; for (let q = 0; q < 4; q++) { const bd = win * Math.exp(-(((d - c.CENTRES[q]) / c.BW) ** 2)); w += bd * p.B[q] + bd * p.G[q] * dz / d; }
      I.push(i); J.push(j); Wv.push(w); }
    this.I = Int32Array.from(I); this.J = Int32Array.from(J); this.Wv = Float64Array.from(Wv); this.cos = Float64Array.from(th, Math.cos); this.sin = Float64Array.from(th, Math.sin);
    this.FTH = FTH; this.u = new Float64Array(N);
  }
  state() { return new Float64Array(this.N); }
  step(h, fields) {                                  // fields: [[mx, my]] per field slice, in order -> arrows [S][2] of the new state
    const N = this.N, K = this.K, a = KC().ALPHA, u = this.u;
    for (let n = 0; n < N; n++) u[n] = this.A[n] * h[n] + this.base[n];
    if (this.materialSlots) globalThis.HyperBench?.clock(h,u,this.materialSlots);
    for (let e = 0; e < this.I.length; e++) u[this.I[e]] += this.Wv[e] * h[this.J[e]];
    for (let n = 0; n < N; n++) h[n] = (1 - a) * h[n] + a * Math.tanh(u[n]);
    this.fidx.forEach((s, j) => { const f = fields[j] || [0, 0]; for (let k = 0; k < K; k++) h[s * K + k] = f[0] * Math.cos(this.FTH[k]) + f[1] * Math.sin(this.FTH[k]); });
    const ar = []; for (let s = 0; s < this.S; s++) { let x = 0, y = 0; for (let k = 0; k < K; k++) { const n = s * K + k; x += h[n] * this.cos[n]; y += h[n] * this.sin[n]; } ar.push([x * 2 / K, y * 2 / K]); }
    return ar;
  }
}
class Chain {                                        // compose.Chain: [field] piece [field] piece ...; joins copy the slice before, one tick late
  constructor(pieces) { const slots = [null]; this.seg = [];
    pieces.forEach(([name, n], i) => { if (i) slots.push(null); for (let k = 0; k < n; k++) { this.seg.push(slots.length); slots.push(P.parts[name]); } });
    this.st = new Strip(slots); this.h = this.st.state(); this.prev = slots.map(() => [0, 0]); this.joins = this.st.fidx.filter(i => i > 0); }
  step(head) { const f = [head].concat(this.joins.map(i => this.prev[i - 1])); this.prev = this.st.step(this.h, f); return this.seg.map(i => this.prev[i][0]); }
}
class Ring {                                         // compose.Ring: n slices of an invert part closed with one field slice, kicked for n + 1 ticks
  constructor(name, n) { const slots = [null, ...Array(n).fill(P.parts[name])]; this.st = new Strip(slots, true); this.st.materialSlots = slots; this.n = n; this.L = n + 1; this.h = this.st.state(); this.prev = new Array(n + 1).fill([0, 0]); this.t = 0; }
  step() { const f = this.t < this.L ? [Math.sin(Math.PI * this.t / this.L), 0] : this.prev[this.n]; this.t++; this.prev = this.st.step(this.h, [f]); return this.prev[0][0]; }
}
function ringEyes(head, th, food, N) {               // vision.ring_eyes: N ommatidia round the head
  const acc = 0.5 * 2 * Math.PI / N, out = new Array(N).fill(0);
  for (const f of food) { const dx = f[0] - head[0], dy = f[1] - head[1], near = Math.max(0, 1 - Math.hypot(dx, dy) / KS.SEE), ang = Math.atan2(dy, dx) - th; if (!near) continue;
    for (let k = 0; k < N; k++) { let dd = 2 * Math.PI * k / N - ang + Math.PI; dd = ((dd % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; out[k] = Math.max(out[k], near * Math.exp(-dd * dd / (2 * acc * acc))); } }
  return out;
}
class Seer {                                         // vision.Seer: brightness ring -> bearing ring (and its mirror image) -> arrow -> steer
  constructor(bearing, steer, N) { const p = P.parts[bearing], q = P.parts[steer]; this.N = N; this.mi = Array.from({ length: N }, (_, i) => (N - i) % N);
    this.eye = new V.Ribbon([p], new Array(N).fill(0), true); this.he = this.eye.state(); this.hm = this.eye.state(); this.st = new V.Ribbon([q], [0, 0]); this.hs = this.st.state(); this.m = [0, 0]; this.o = new Array(N).fill(0); }
  step(b) { const N = this.N, oa = this.eye.step(this.he, b.map(v => [v])), ob = this.eye.step(this.hm, this.mi.map(i => [b[i]]));
    const o = Array.from({ length: N }, (_, i) => 0.5 * (oa[i][0] + ob[this.mi[i]][0])); this.o = o;
    const s = this.st.step(this.hs, [this.m, this.m])[1][0];
    let mx = 0, my = 0; for (let i = 0; i < N; i++) { const ph = 2 * Math.PI * i / N; mx += o[i] * Math.cos(ph); my += o[i] * Math.sin(ph); } this.m = [mx * 2 / N, my * 2 / N]; return s; }
}
class Brain {
  constructor(bug = 'A', ns = 4) { this.bug = bug; this.kind = 'seebug'; const d = P.bugs[bug]; this.d = d; this.t = 0;
    this.clock = new Ring(d.clock, KS.CLOCK_N); this.seer = new Seer(d.bearing, d.steer, KS.N_EYE); this.c_prev = [0, 0]; this.s_prev = [0, 0];
    const leg = V.parts.leg[d.legs]; this.legL = new V.Ribbon([leg], new Array(KC().LEG_NSLICE).fill(0)); this.legR = new V.Ribbon([V.reflect(leg)], new Array(KC().LEG_NSLICE).fill(0));
    this.resize(ns); }
  resize(ns) {                                       // chains cut into pieces of 4 slices (the last piece shorter), parts used in turn; the clock and the eye keep running
    const cuts = []; for (let i = 0; i < Math.floor(ns / KS.PIECE); i++) cuts.push(KS.PIECE); if (ns % KS.PIECE) cuts.push(ns % KS.PIECE); this.ns = ns;
    this.wave = new Chain(cuts.map((n, i) => [this.d.wave[i % this.d.wave.length], n])); this.cord = new Chain(cuts.map((n, i) => [this.d.cord[i % this.d.cord.length], n]));
    const old = this.hl || []; this.hl = Array.from({ length: 2 * ns }, (_, i) => old[i] || this.legL.state()); }
  reset() {}
  eyes(head, th, food) { return ringEyes(head, th, food, KS.N_EYE); }
  step(eye, a, h, recall = 0) {
    this.t++; this.eyeIn = eye; const s0 = this.seer.step(eye); const sseg = this.cord.step(this.s_prev); this.s_prev = [s0 + recall, 0];
    const c = this.clock.step(); const y = this.wave.step(this.c_prev); this.c_prev = [c, 0];
    this.s0 = s0; this.clockV = c; this.y = y; this.sseg = sseg; const act = [];
    for (let i = 0; i < 2 * this.ns; i++) { const k = i >> 1, x = [y[k], sseg[k], a[i] / KC().AMAX, 2 * h[i] - 1], R = i % 2 ? this.legR : this.legL; act.push(R.step(this.hl[i], [x, x])[KC().LEG_NSLICE - 1].slice(0, 2)); }
    return act;
  }
}
function load(parts) { P = parts; KS = parts.consts; }
root.SEEBUG = { load, Strip, Chain, Ring, Seer, Brain, ringEyes, get parts() { return P; } };
if (typeof module !== 'undefined') module.exports = root.SEEBUG;
})(typeof window !== 'undefined' ? window : globalThis);
