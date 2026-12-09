// The volume bug in the browser: a JavaScript port of bug/vol.py (Ribbon), bug/bug.py (Clock, Brain), bug/seek.py (eyes) and the
// body of walk/milli.py (Millipede, without a world). The parts are the frozen trained numbers exported by bug/export_js.py
// (vbug_parts.json); the link weights are rebuilt from them here exactly as vol.weights does, so any number of segments works
// with the same parts (no retraining). Checked against Python by vbug_test.js (bug/results/js_ref_*.json).
// Needs Sim (sim.js) loaded first only for VMilli, which borrows the Bug drawing geometry; VBUG.Ribbon and VBUG.Brain stand alone.
(function (root) {
let P = null, KC = null;                   // parts and constants, set by load()
const clip = (x, a, b) => Math.min(b, Math.max(a, x));

// ---------- the volume: rows of slices, 16 points per slice, links from distance bands with the listener's curves ----------
function pairs(S, loop, K) {               // vol.pairs: every point hears every other point within two slices (once per pair)
  const out = [];
  for (let i = 0; i < S * K; i++) { const sl = Math.floor(i / K), seen = new Set();
    for (let off = -2; off <= 2; off++) { let sj = sl + off; if (!loop && (sj < 0 || sj >= S)) continue; sj = ((sj % S) + S) % S;
      for (let k = 0; k < K; k++) { const j = sj * K + k; if (j !== i && !seen.has(j)) { seen.add(j); out.push([i, j]); } } } }
  return out;
}
class Ribbon {
  // parts: list of part objects (r, th, z, B, G, A, bias, gin [K][C] or [K], ro [K][O] or [K], c); owner: part index per slice
  constructor(parts, owner, loop = false) {
    const K = KC.K, S = owner.length, N = S * K; this.S = S; this.N = N; this.K = K;
    const g2 = (m, i) => Array.isArray(m[i]) ? m[i] : [m[i]];
    this.C = Math.max(...parts.map(p => g2(p.gin, 0).length)); this.O = Math.max(...parts.map(p => g2(p.ro, 0).length));
    const ow = n => parts[owner[Math.floor(n / K)]], pt = n => n % K;
    this.gin = new Float64Array(N * this.C); this.ro = new Float64Array(N * this.O); this.bias = new Float64Array(N); this.A = new Float64Array(N);
    for (let n = 0; n < N; n++) { const p = ow(n), k = pt(n), gi = g2(p.gin, k), r = g2(p.ro, k);
      for (let c = 0; c < gi.length; c++) this.gin[n * this.C + c] = gi[c]; for (let o = 0; o < r.length; o++) this.ro[n * this.O + o] = r[o];
      this.bias[n] = p.bias[k]; this.A[n] = p.A; }
    this.c = owner.map(o => { const c = Array.isArray(parts[o].c) ? parts[o].c : [parts[o].c]; return Array.from({ length: this.O }, (_, i) => c[i] || 0); });
    // vol.weights: listener I, speaker J; distance bands, the listener's curves B (any direction) and G (times the axis direction)
    const s = n => Math.floor(n / K) + ow(n).z[pt(n)], R = n => ow(n).r[pt(n)], T = n => ow(n).th[pt(n)];
    const I = [], J = [], Wv = [];
    for (const [i, j] of pairs(S, loop, K)) {
      let dz = s(j) - s(i); if (loop) dz = (((dz + S / 2) % S) + S) % S - S / 2;
      const dx = R(j) * Math.cos(T(j)) - R(i) * Math.cos(T(i)), dy = R(j) * Math.sin(T(j)) - R(i) * Math.sin(T(i));
      const d = Math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9), win = Math.max(0, 1 - (d / KC.REACH) ** 2) ** 2, p = ow(i);
      let w = 0; for (let c = 0; c < 4; c++) { const bd = win * Math.exp(-(((d - KC.CENTRES[c]) / KC.BW) ** 2)); w += bd * p.B[c] + bd * p.G[c] * dz / d; }
      I.push(i); J.push(j); Wv.push(w); }
    this.I = Int32Array.from(I); this.J = Int32Array.from(J); this.Wv = Float64Array.from(Wv);
    this.tmp = new Float64Array(N);
  }
  state() { return new Float64Array(this.N); }
  // one tick: h (state, changed in place), x [S][C] inputs per slice -> read-outs [S][O]
  step(h, x) {
    const N = this.N, K = this.K, C = this.C, a = KC.ALPHA, u = this.tmp;
    for (let n = 0; n < N; n++) { const xs = x[Math.floor(n / K)]; let dr = this.bias[n]; for (let c = 0; c < C; c++) dr += (xs[c] || 0) * this.gin[n * C + c]; u[n] = this.A[n] * h[n] + dr; }
    for (let e = 0; e < this.I.length; e++) u[this.I[e]] += this.Wv[e] * h[this.J[e]];
    for (let n = 0; n < N; n++) h[n] = (1 - a) * h[n] + a * Math.tanh(u[n]);
    const out = [];
    for (let s = 0; s < this.S; s++) { const o = this.c[s].slice(); for (let k = 0; k < K; k++) { const n = s * K + k; for (let q = 0; q < this.O; q++) o[q] += h[n] * this.ro[n * this.O + q]; } out.push(o); }
    return out;
  }
}
function reflect(p) { const q = Object.assign({}, p); q.gin = p.gin.map(g => g.map((v, c) => c < 2 ? -v : v)); return q; }   // leg.reflect: the right legs' part

// ---------- the bug's wiring (bug.py) ----------
class Clock {                              // the wave part closed into a ring of n slices, kicked once at birth with a half sine
  constructor(p, n) { this.R = new Ribbon([p], new Array(n).fill(0), true); this.h = this.R.state(); this.n = n; this.t = 0; }
  kick(t) { return t < this.n ? Math.sin(Math.PI * t / this.n) : 0; }
  step() { const x = Array.from({ length: this.n }, () => [0, 1]); x[0][0] = this.kick(this.t); this.t++; return this.R.step(this.h, x)[0][0]; }
}
class Brain {
  // bug: a string of four seeds (wave + clock, cord, leg, seek), e.g. '2222'; ns: segments
  constructor(bug = '2222', ns = 4) {
    const [w, c, l, s] = bug.split(''); this.bug = bug; this.kind = 'vbug';
    this.parts = { wave: P.wave[w], cord: P.cord[c], leg: P.leg[l], seek: P.seek[s] };
    this.clock = new Clock(this.parts.wave, KC.RING); this.seekR = new Ribbon([this.parts.seek], new Array(KC.SEEK_NSLICE).fill(0)); this.hs = this.seekR.state();
    this.legL = new Ribbon([this.parts.leg], new Array(KC.LEG_NSLICE).fill(0)); this.legR = new Ribbon([reflect(this.parts.leg)], new Array(KC.LEG_NSLICE).fill(0));
    this.c_out = 0; this.s_out = 0; this.t = 0; this.resize(ns);
  }
  reset() {}                               // the toy calls this after a leg is pulled off: the parts keep their state
  // a new body length: the wave chain and the cord are rebuilt for it (same parts, new layout); the clock keeps running, and the legs
  // of segments that stay keep their state. Nothing is retrained.
  resize(ns) {
    const split = Math.max(1, ns >> 1); this.ns = ns;
    this.owner = new Array(split).fill(1).concat(new Array(KC.PW).fill(0), new Array(ns - split).fill(1));
    this.seg = []; for (let i = 0; i < split; i++) this.seg.push(i); for (let i = split + KC.PW; i < this.owner.length; i++) this.seg.push(i);
    this.wave = new Ribbon([P.port, this.parts.wave], this.owner); this.hw = this.wave.state();
    this.cord = new Ribbon([this.parts.cord], new Array(ns).fill(0)); this.hc = this.cord.state();
    const old = this.hl || []; this.hl = Array.from({ length: 2 * ns }, (_, i) => old[i] || this.legL.state());
    this.y = new Array(ns).fill(0); this.sseg = new Array(ns).fill(0);
  }
  // eyes [L, R]; a, h: leg angles and lifts (2 ns, left legs even) -> leg commands [2 ns][swing, lift]
  step(eye, a, h) {
    this.t++;
    const s0 = this.seekR.step(this.hs, Array.from({ length: KC.SEEK_NSLICE }, () => [eye[0], eye[1]]))[KC.SEEK_NSLICE - 1][0];
    const xc = Array.from({ length: this.ns }, () => [0, 1]); xc[0][0] = this.s_out; const sseg = this.cord.step(this.hc, xc).map(o => o[0]); this.s_out = s0;
    const c = this.clock.step();
    const xw = Array.from({ length: this.owner.length }, () => [0, 1]); xw[0][0] = this.c_out; const yall = this.wave.step(this.hw, xw); this.c_out = c;
    const y = this.seg.map(i => yall[i][0]); this.y = y; this.sseg = sseg; this.s0 = s0; this.clockV = c;
    const act = [];
    for (let i = 0; i < 2 * this.ns; i++) { const k = i >> 1, x = [y[k], sseg[k], a[i] / KC.AMAX, 2 * h[i] - 1], R = i % 2 ? this.legR : this.legL;
      act.push(R.step(this.hl[i], [x, x])[KC.LEG_NSLICE - 1].slice(0, 2)); }
    return act;
  }
}
function eyes(head, th, food) {            // seek.eyes: brightness of the left and right eye (45 degrees out, 15 m)
  return KC.EYES.map(e => { let m = 0; for (const f of food) { const dx = f[0] - head[0], dy = f[1] - head[1], d = Math.hypot(dx, dy), ang = Math.atan2(dy, dx) - th;
    m = Math.max(m, Math.max(0, 1 - d / KC.SEE) * Math.max(0, Math.cos(ang - e))); } return m; });
}

// ---------- the body (walk/milli.py Millipede, no world): one leg pair per segment, rigid unless bent ----------
const MC = { DT: 0.02, AMAX: 0.6, VA: 6.0, VH: 10.0, LEG: 1.0, SEG: 0.8, WIDTH: 0.6, BMAX: 0.5, VB: 3.0, BELLY_SEG: 10.0 };
function solve3(A, b) { const M = A.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < 3; c++) { let p = c; for (let r = c + 1; r < 3; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r; [M[c], M[p]] = [M[p], M[c]];
    for (let r = c + 1; r < 3; r++) { const f = M[r][c] / M[c][c]; for (let k = c; k < 4; k++) M[r][k] -= f * M[c][k]; } }
  const x = [0, 0, 0]; for (let r = 2; r >= 0; r--) { let s = M[r][3]; for (let k = r + 1; k < 3; k++) s -= M[r][k] * x[k]; x[r] = s / M[r][r]; } return x; }
function se2(pos, th, v, dt) { const w = v[2] * dt; let s, c1; if (Math.abs(w) < 1e-9) { s = 1; c1 = 0; } else { s = Math.sin(w) / w; c1 = (1 - Math.cos(w)) / w; }
  const dx = dt * (s * v[0] - c1 * v[1]), dy = dt * (c1 * v[0] + s * v[1]), cs = Math.cos(th), sn = Math.sin(th); return [[pos[0] + cs * dx - sn * dy, pos[1] + sn * dx + cs * dy], th + w]; }
function makeVMilli(Base) {
  return class VMilli extends Base {
    constructor(ns) {
      super(new Array(ns).fill(1)); this.ns = ns;
      // the Python body's geometry: segments 0.8 long, 0.6 wide, legs 1 m from the hips at the side, no fan-out
      this.segs = Array.from({ length: ns }, () => ({ m: 1, L: MC.SEG, W: MC.WIDTH })); this.legSeg = []; this.legX = []; this.splay = []; this.lens = [];
      for (let i = 0; i < 2 * ns; i++) { this.legSeg.push(i >> 1); this.legX.push(0); this.splay.push(0); this.lens.push(1); }
      this.P = ns; this.q = new Array(ns - 1).fill(0); this.SP = MC.SEG; this.len = ns * MC.SEG; this.IZ = this.len * this.len / 12; this.vol = true;
    }
    support(w) {                           // a segment is held up if a left and a right foot grip on it or its two neighbours
      const ns = this.ns, L = new Array(ns).fill(false), R = new Array(ns).fill(false);
      for (let i = 0; i < 2 * ns; i++) if (w[i] > 0.5) (i % 2 ? R : L)[i >> 1] = true;
      const win = x => x.map((v, k) => v || (k > 0 && x[k - 1]) || (k < ns - 1 && x[k + 1]));
      const l = win(L), r = win(R); return l.map((v, k) => v && r[k]);
    }
    step(act, bact) {                      // milli.Millipede.step with no world; bact: bend velocities in [-1, 1] (null: stiff body)
      const n = this.n, a2 = [], h2 = [], b2 = this.q.map((q, k) => bact ? clip(q + MC.VB * clip(bact[k], -1, 1) * MC.DT, -MC.BMAX, MC.BMAX) : q);
      for (let i = 0; i < n; i++) { a2.push(clip(this.a[i] + MC.VA * clip(act[i][0], -1, 1) * MC.DT, -MC.AMAX, MC.AMAX)); h2.push(clip(this.h[i] + MC.VH * clip(act[i][1], -1, 1) * MC.DT, 0, 1)); }
      const f0 = this.feetAt(this.q, this.a), f1 = this.feetAt(b2, a2), w = this.grip();
      const am = this.a.map((v, i) => (v + a2[i]) / 2), bm = this.q.map((v, k) => (v + b2[k]) / 2), p = this.feetAt(bm, am), [c] = this.shape(bm), [c0] = this.shape(this.q), [c1] = this.shape(b2);
      const held = this.support(w), Pp = [], U = [], Wt = [];
      for (let i = 0; i < n; i++) { Pp.push(p[i]); U.push([(f1[i][0] - f0[i][0]) / MC.DT, (f1[i][1] - f0[i][1]) / MC.DT]); Wt.push(w[i]); }
      for (let k = 0; k < this.ns; k++) { Pp.push(c[k]); U.push([(c1[k][0] - c0[k][0]) / MC.DT, (c1[k][1] - c0[k][1]) / MC.DT]); Wt.push(held[k] ? 0 : MC.BELLY_SEG * this.segs[k].L * this.segs[k].W / (MC.SEG * MC.WIDTH)); }
      const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
      for (let i = 0; i < Pp.length; i++) { const J = [-Pp[i][1], Pp[i][0]], wi = Wt[i];
        A[0][0] += wi; A[1][1] += wi; A[0][2] += wi * J[0]; A[1][2] += wi * J[1]; A[2][2] += wi * (J[0] * J[0] + J[1] * J[1]);
        b[0] -= wi * U[i][0]; b[1] -= wi * U[i][1]; b[2] -= wi * (J[0] * U[i][0] + J[1] * U[i][1]); }
      A[2][0] = A[0][2]; A[2][1] = A[1][2]; for (let k = 0; k < 3; k++) A[k][k] += 1e-6;
      const v = solve3(A, b); [this.pos, this.th] = se2(this.pos, this.th, v, MC.DT);
      this.a = a2; this.h = h2; this.q = b2; this.t++; const nb = held.filter(x => !x).length; this.belly = nb > this.ns / 2; this.bellyShare = nb / this.ns; this.vlast = v[0];
      return this.obs(v, this.belly);
    }
    head() { return this.world([MC.SEG / 2, 0]); }
    lead(rev) {                            // the leading end and the way it faces (library/bendsteer.py lead_pose): the head, or walking backwards the tail end facing back
      if (!rev) return [this.head(), this.th]; const [c, psi] = this.shape(this.q), k = c.length - 1;
      return [this.world([c[k][0] - MC.SEG / 2 * Math.cos(psi[k]), c[k][1] - MC.SEG / 2 * Math.sin(psi[k])]), this.th + psi[k] + Math.PI]; }
  };
}
let VMilli = null;
function load(parts) { P = parts; KC = parts.consts; if (root.Sim && root.Sim.Bug) VMilli = makeVMilli(root.Sim.Bug); root.VBUG.VMilli = VMilli; }
root.VBUG = { load, Ribbon, Brain, Clock, eyes, reflect, MC, get parts() { return P; }, VMilli: null };
if (typeof module !== 'undefined') module.exports = root.VBUG;
})(typeof window !== 'undefined' ? window : globalThis);
