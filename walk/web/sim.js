// JavaScript port of walk/crawl.py (Crawler), walk/crawl_es.py (LegRule: leg / leg3) and walk/chain.py (Chain, SegRule).
// Same equations, same constants; checked step by step against the Python originals (see test.js).
(function (root) {
const C = { DT: 0.02, AMAX: 0.6, VA: 6.0, VH: 10.0, LEG: 1.0, BELLY: 30.0 };
const clip = (x, a, b) => Math.min(b, Math.max(a, x));

function solve3(A, b) {           // Gaussian elimination with partial pivoting, 3x3
  const M = A.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < 3; c++) {
    let p = c; for (let r = c + 1; r < 3; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
    [M[c], M[p]] = [M[p], M[c]];
    for (let r = c + 1; r < 3; r++) { const f = M[r][c] / M[c][c]; for (let k = c; k < 4; k++) M[r][k] -= f * M[c][k]; }
  }
  const x = [0, 0, 0];
  for (let r = 2; r >= 0; r--) { let s = M[r][3]; for (let k = r + 1; k < 3; k++) s -= M[r][k] * x[k]; x[r] = s / M[r][r]; }
  return x;
}

class Crawler {
  constructor(n = 6, width = 0.6) {
    this.n = n; const P = n / 2, length = 0.8 * (P - 1);
    this.side = []; this.hip = []; this.alive = [];
    for (let i = 0; i < n; i++) {
      const s = i % 2 === 0 ? 1 : -1, pr = Math.floor(i / 2);
      const hx = P === 1 ? 0 : length / 2 - pr * length / (P - 1);
      this.side.push(s); this.hip.push([hx, s * width / 2]); this.alive.push(true);
    }
    this.reset();
  }
  reset(a0) { this.pos = [0, 0]; this.th = 0; this.a = a0 ? a0.slice() : new Array(this.n).fill(0); this.h = new Array(this.n).fill(0); this.t = 0; this.belly = false; return this.obs([0, 0, 0], false); }
  feet() { return this.hip.map((p, i) => [p[0] + C.LEG * Math.sin(this.a[i]), p[1] + this.side[i] * C.LEG * Math.cos(this.a[i])]); }
  grip() { return this.h.map((h, i) => this.alive[i] ? clip((0.5 - h) / 0.2, 0, 1) : 0); }
  obs(v, belly) { const g = this.grip(); return { leg: this.a.map((a, i) => [a / C.AMAX, this.h[i] * 2 - 1, g[i]]), body: [v[0], v[1], v[2], belly ? 1 : 0] }; }
  step(act) {
    const n = this.n, a2 = [], h2 = [], u = [];
    const p = this.feet(), w = this.grip();
    for (let i = 0; i < n; i++) {
      const sa = clip(act[i][0], -1, 1), sh = clip(act[i][1], -1, 1);
      a2.push(clip(this.a[i] + C.VA * sa * C.DT, -C.AMAX, C.AMAX)); h2.push(clip(this.h[i] + C.VH * sh * C.DT, 0, 1));
      const adot = (a2[i] - this.a[i]) / C.DT;
      u.push([C.LEG * adot * Math.cos(this.a[i]), -this.side[i] * C.LEG * adot * Math.sin(this.a[i])]);
    }
    const st = p.filter((_, i) => w[i] > 0.5); let belly = true;
    if (st.length >= 3) {
      const ang = st.map(q => Math.atan2(q[1], q[0])).sort((x, y) => x - y); let g = 0;
      for (let k = 0; k < ang.length; k++) g = Math.max(g, (k + 1 < ang.length ? ang[k + 1] : ang[0] + 2 * Math.PI) - ang[k]);
      belly = g >= Math.PI;
    }
    const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
    for (let i = 0; i < n; i++) {
      const J = [-p[i][1], p[i][0]], wi = w[i];
      A[0][0] += wi; A[1][1] += wi; A[0][2] += wi * J[0]; A[1][2] += wi * J[1]; A[2][2] += wi * (J[0] * J[0] + J[1] * J[1]);
      b[0] -= wi * u[i][0]; b[1] -= wi * u[i][1]; b[2] -= wi * (J[0] * u[i][0] + J[1] * u[i][1]);
    }
    A[2][0] = A[0][2]; A[2][1] = A[1][2];
    for (let k = 0; k < 3; k++) A[k][k] += 1e-6 + (belly ? C.BELLY * (this.bscale ? this.n / 6 : 1) : 0);   // bscale: belly drag grows with leg count (laptop BELLYSCALE=1)
    const v = solve3(A, b), c = Math.cos(this.th), s = Math.sin(this.th);
    this.pos = [this.pos[0] + C.DT * (c * v[0] - s * v[1]), this.pos[1] + C.DT * (s * v[0] + c * v[1])];
    this.th += C.DT * v[2]; this.a = a2; this.h = h2; this.t++; this.belly = belly;
    return this.obs(v, belly);
  }
}

// Millipede: a crawler whose body is a chain of leg pairs with bendable joints (NEW, browser only, not trained).
// Legs run the learned leg rule. The joints follow a hand-written follow-the-leader rule: the head joint bends towards
// the command, and each bend travels backwards along the body as it walks. Contact physics as in Crawler (least squares
// over all gripping feet, including the feet's motion from bending), belly drag scaled with size (BELLY * n / 6).
class Milli extends Crawler {
  constructor(n = 40, width = 0.6) { super(n, width); this.w = width; this.P = n / 2; this.q = new Array(this.P - 1).fill(0); this.SP = 0.8; this.QMAX = 0.45; this.QV = 1.5; this.QTOT = +(globalThis.QTOT || 1e9); this.HEAD = +(globalThis.HEAD || 2); }
  reset(a0) { const o = super.reset(a0); if (this.q) this.q.fill(0); return o; }
  shape(q) {                       // pair centres and headings in the head frame
    const c = [[0, 0]], psi = [0];
    for (let k = 1; k < this.P; k++) { const p = psi[k - 1] + q[k - 1]; c.push([c[k - 1][0] - this.SP * Math.cos(psi[k - 1] + q[k - 1] / 2), c[k - 1][1] - this.SP * Math.sin(psi[k - 1] + q[k - 1] / 2)]); psi.push(p); }
    return [c, psi];
  }
  feetAt(q, a) {
    const [c, psi] = this.shape(q);
    return a.map((ai, i) => { const k = i >> 1, s = this.side[i], lx = C.LEG * Math.sin(ai), ly = s * (this.w / 2 + C.LEG * Math.cos(ai)), cs = Math.cos(psi[k]), sn = Math.sin(psi[k]);
      return [c[k][0] + cs * lx - sn * ly, c[k][1] + sn * lx + cs * ly]; });
  }
  feet() { return this.feetAt(this.q, this.a); }
  hips() { const [c, psi] = this.shape(this.q); return this.side.map((s, i) => { const k = i >> 1; return [c[k][0] - Math.sin(psi[k]) * s * this.w / 2, c[k][1] + Math.cos(psi[k]) * s * this.w / 2]; }); }
  step(act, steer = 0) {
    const n = this.n, a2 = [], h2 = [];
    for (let i = 0; i < n; i++) {
      a2.push(clip(this.a[i] + C.VA * clip(act[i][0], -1, 1) * C.DT, -C.AMAX, C.AMAX)); h2.push(clip(this.h[i] + C.VH * clip(act[i][1], -1, 1) * C.DT, 0, 1));
    }
    const vf = Math.max(0, this.vlast || 0), q2 = this.q.slice();
    let tq = -steer * this.QMAX; const tot = this.q.reduce((a, x) => a + x, 0);
    if (tq * tot > 0 && Math.abs(tot) > this.QTOT) tq = 0;       // anti-coil: no more bending once the body already curls by QTOT
    q2[0] = clip(this.q[0] + clip(tq * this.HEAD - this.q[0], -this.QV * C.DT, this.QV * C.DT), -this.QMAX * this.HEAD, this.QMAX * this.HEAD);   // the head joint can bend further than the body
    const r = Math.min(1, vf * C.DT / this.SP);
    for (let k = 1; k < this.q.length; k++) q2[k] = clip(this.q[k] + r * (this.q[k - 1] - this.q[k]), -this.QMAX, this.QMAX);
    const p = this.feet(), p2 = this.feetAt(q2, a2), w = this.grip();
    const [c] = this.shape(this.q); let cx = 0, cy = 0; c.forEach(z => { cx += z[0] / c.length; cy += z[1] / c.length; });
    const st = p.filter((_, i) => w[i] > 0.5); let belly = true;
    if (st.length >= 3) {
      const ang = st.map(z => Math.atan2(z[1] - cy, z[0] - cx)).sort((x, y) => x - y); let g = 0;
      for (let k = 0; k < ang.length; k++) g = Math.max(g, (k + 1 < ang.length ? ang[k + 1] : ang[0] + 2 * Math.PI) - ang[k]);
      belly = g >= Math.PI;
    }
    const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
    for (let i = 0; i < n; i++) {
      const u = [(p2[i][0] - p[i][0]) / C.DT, (p2[i][1] - p[i][1]) / C.DT], J = [-p[i][1], p[i][0]], wi = w[i];
      A[0][0] += wi; A[1][1] += wi; A[0][2] += wi * J[0]; A[1][2] += wi * J[1]; A[2][2] += wi * (J[0] * J[0] + J[1] * J[1]);
      b[0] -= wi * u[0]; b[1] -= wi * u[1]; b[2] -= wi * (J[0] * u[0] + J[1] * u[1]);
    }
    A[2][0] = A[0][2]; A[2][1] = A[1][2];
    const B = belly ? C.BELLY * n / 6 : 0;          // belly drag acts at the body's middle
    A[0][0] += 1e-6 + B; A[1][1] += 1e-6 + B; A[0][2] += B * -cy; A[2][0] += B * -cy; A[1][2] += B * cx; A[2][1] += B * cx; A[2][2] += 1e-6 + B * (cx * cx + cy * cy + this.P * this.SP * this.SP / 12);
    const v = solve3(A, b), cs = Math.cos(this.th), sn = Math.sin(this.th);
    this.pos = [this.pos[0] + C.DT * (cs * v[0] - sn * v[1]), this.pos[1] + C.DT * (sn * v[0] + cs * v[1])];
    this.th += C.DT * v[2]; this.a = a2; this.h = h2; this.q = q2; this.t++; this.belly = belly; this.vlast = v[0];
    return this.obs(v, belly);
  }
  localCmd(T) {                    // bearing of a world point T seen from each leg pair's own heading, per leg, as clip(b / 90 deg)
    const [c, psi] = this.shape(this.q), out = [];
    for (let i = 0; i < this.n; i++) { const k = i >> 1, w = this.world(c[k]); let b = Math.atan2(T[1] - w[1], T[0] - w[0]) - this.th - psi[k];
      b = ((b + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; out.push(clip(b / (Math.PI / 2), -1, 1)); }
    return out;
  }
  world(pt) { const cs = Math.cos(this.th), sn = Math.sin(this.th); return [this.pos[0] + cs * pt[0] - sn * pt[1], this.pos[1] + sn * pt[0] + cs * pt[1]]; }
}

// Steering brain trained on a dot body (laptop, walk/brain.py): 2 target eyes + 3 antennae -> 6 tanh -> 1 turn command.
const BR = { EYES: [Math.PI / 4, -Math.PI / 4], ANT: [25, 0, -25].map(d => d * Math.PI / 180), ANTL: 6.0, RB: 1.0 };
function brainSenses(pos, th, T, obs, ant = true) {
  const b = Math.atan2(T[1] - pos[1], T[0] - pos[0]) - th, x = [(1 + Math.cos(b - BR.EYES[0])) / 2, (1 + Math.cos(b - BR.EYES[1])) / 2, 0, 0, 0];
  if (ant) for (let k = 0; k < 3; k++) {
    const ux = Math.cos(th + BR.ANT[k]), uy = Math.sin(th + BR.ANT[k]); let best = Infinity;
    for (const o of obs) { const wx = o[0] - pos[0], wy = o[1] - pos[1], rr = o[2] + 0.8 * BR.RB, pr = wx * ux + wy * uy, disc = rr * rr - (wx * wx + wy * wy) + pr * pr;
      if (disc >= 0) { const sq = Math.sqrt(disc); if (pr + sq > 0) best = Math.min(best, Math.max(pr - sq, 0)); } }
    x[2 + k] = clip(1 - best / BR.ANTL, 0, 1);
  }
  return x;
}
class Brain {
  constructor(theta, H = 6) { this.th = theta; this.H = H; }
  act(x) { const H = this.H, t = this.th; let s = t[t.length - 1];
    for (let i = 0; i < H; i++) { let z = t[H * 5 + i]; for (let j = 0; j < 5; j++) z += t[i * 5 + j] * x[j]; s += t[H * 6 + i] * Math.tanh(z); }
    return Math.tanh(s); }
}
function pushOut(pos, obs) {
  if (!obs.length) return [pos, false];
  let j = -1, bd = Infinity; for (let i = 0; i < obs.length; i++) { const d = Math.hypot(pos[0] - obs[i][0], pos[1] - obs[i][1]) - obs[i][2]; if (d < bd) { bd = d; j = i; } }
  const o = obs[j], vx = pos[0] - o[0], vy = pos[1] - o[1], d = Math.hypot(vx, vy);
  if (d < o[2] + BR.RB) return [[o[0] + vx / Math.max(d, 1e-9) * (o[2] + BR.RB), o[1] + vy / Math.max(d, 1e-9) * (o[2] + BR.RB)], true];
  return [pos, false];
}

class LegRule {                                  // kinds 'leg' (26 numbers), 'leg3' (32), 'legg' (28, steering), 'legf' (38, steering + threat)
  constructor(theta, kind, opt = {}) { this.th = theta; this.kind = kind; this.gAt = opt.gAt ?? (kind === 'legg' || kind === 'legf' ? 26 : null); this.qAt = opt.qAt ?? (kind === 'legf' ? 28 : null); }
  reset(env, phi0) {
    const th = this.th, n = env.n; this.side = env.side;
    this.w0 = 2 * Math.PI * 1.5 * Math.exp(th[0]); this.Fp = th.slice(1, 6);
    this.W = [th.slice(12, 19), th.slice(19, 26)];
    this.nb = []; this.ok = []; this.cw = []; this.cpsi = [];
    for (let i = 0; i < n; i++) {
      const nb = [i ^ 1, i - 2, i + 2], okr = [], nbr = [];
      for (let k = 0; k < 3; k++) { const inr = nb[k] >= 0 && nb[k] < n, j = inr ? nb[k] : 0; nbr.push(j); okr.push(inr && env.alive[j]); }
      this.nb.push(nbr); this.ok.push(okr);
    }
    const mid = this.ok.map(r => r.filter(Boolean).length === 3);
    for (let i = 0; i < n; i++) {
      const cwr = [], cpr = [];
      for (let k = 0; k < 3; k++) {
        const m = this.kind === 'leg3' && (mid[i] || mid[this.nb[i][k]]) ? 1 : 0;
        cwr.push(th[6 + k] + (this.kind === 'leg3' ? th[26 + k] * m : 0)); cpr.push(th[9 + k] + (this.kind === 'leg3' ? th[29 + k] * m : 0));
      }
      this.cw.push(cwr); this.cpsi.push(cpr);
    }
    this.G = this.gAt != null ? [th[this.gAt], th[this.gAt + 1]] : [0, 0];                // the command scales the swing/lift oscillation (legg)
    this.Q = this.qAt != null ? [th.slice(this.qAt, this.qAt + 5), th.slice(this.qAt + 5, this.qAt + 10)] : null;   // per threat number [phase rate, 2 joint outputs, 2 oscillation sizes] (legf)
    this.phi = phi0 ? phi0.slice() : Array.from({ length: n }, () => (Math.random() * 2 - 1) * Math.PI);
  }
  act(o, cmd = 0, threat = null) {
    const n = o.leg.length, out = [], old = this.phi.slice(), Q = this.Q;
    for (let i = 0; i < n; i++) {
      const c = (Array.isArray(cmd) ? cmd[i] : cmd) * this.side[i], L = o.leg[i], t = Q && threat ? [threat[0] * this.side[i], threat[1]] : [0, 0];
      const f = [L[0], L[1], L[2], o.body[3], c]; let fp = 0; for (let k = 0; k < 5; k++) fp += f[k] * this.Fp[k];
      if (Q) fp += t[0] * Q[0][0] + t[1] * Q[1][0];
      let coup = 0; for (let k = 0; k < 3; k++) if (this.ok[i][k]) coup += this.cw[i][k] * Math.sin(old[this.nb[i][k]] - old[i] - this.cpsi[i][k]);
      this.phi[i] = old[i] + (this.w0 * (1 + Math.tanh(fp)) + 2 * Math.PI * coup) * C.DT;
      const x = [Math.cos(this.phi[i]), Math.sin(this.phi[i]), L[0], L[1], L[2], c, 1];
      out.push(this.W.map((r, j) => Math.tanh((r[0] * x[0] + r[1] * x[1]) * (1 + c * this.G[j] + (Q ? t[0] * Q[0][3 + j] + t[1] * Q[1][3 + j] : 0)) + r.slice(2).reduce((s, wk, k) => s + wk * x[k + 2], 0) + (Q ? t[0] * Q[0][1 + j] + t[1] * Q[1][1 + j] : 0))));
    }
    return out;
  }
}

const K = { L0: 0.5, BMAX: 0.9, SMAX: 0.4, VB: 5.0, VS: 3.0 };
const BODIES = { snake: { bend: 1, stretch: 0, ct: 1, cn: 10, anchor: 0 }, worm: { bend: 0, stretch: 1, ct: 1, cn: 3, anchor: 6 }, eel: { bend: 1, stretch: 1, ct: 1, cn: 10, anchor: 6 } };

class Chain {
  constructor(n = 12, body = 'snake') { this.n = n; this.body = body; Object.assign(this, BODIES[body]); this.reset(); }
  reset(b0) { this.pos = [0, 0]; this.th = 0; this.t = 0; this.b = b0 ? b0.slice() : new Array(this.n).fill(0); this.b[0] = 0; this.s = new Array(this.n).fill(0); this.x0 = this.centre(); return this.obs(); }
  shape(b = this.b, s = this.s) {
    const n = this.n, nodes = [[0, 0]], al = []; let a = 0, x = 0, y = 0;
    for (let i = 0; i < n; i++) { a += b[i]; al.push(a); const l = K.L0 * (1 + s[i]); x -= l * Math.cos(a); y -= l * Math.sin(a); nodes.push([x, y]); }
    const mids = []; for (let i = 0; i < n; i++) mids.push([(nodes[i][0] + nodes[i + 1][0]) / 2, (nodes[i][1] + nodes[i + 1][1]) / 2]);
    return [nodes, mids, al];
  }
  world() { const c = Math.cos(this.th), s = Math.sin(this.th); return this.shape()[0].map(p => [this.pos[0] + c * p[0] - s * p[1], this.pos[1] + s * p[0] + c * p[1]]); }
  centre() { const w = this.world(); return [w.reduce((a, p) => a + p[0], 0) / w.length, w.reduce((a, p) => a + p[1], 0) / w.length]; }
  obs() { const n = this.n; return this.b.map((bi, i) => [bi / K.BMAX, (i + 1 < n ? this.b[i + 1] : 0) / K.BMAX, this.s[i] / K.SMAX]); }
  step(act) {
    const n = this.n, b2 = [], s2 = [];
    for (let i = 0; i < n; i++) {
      b2.push(clip(this.b[i] + K.VB * clip(act[i][0], -1, 1) * C.DT, -K.BMAX, K.BMAX) * (this.bendMask ? this.bendMask[i] : this.bend));   // bendMask (browser only): e.g. a worm that can swing its head
      s2.push(clip(this.s[i] + K.VS * clip(act[i][1], -1, 1) * C.DT, -K.SMAX, K.SMAX) * this.stretch);
    }
    b2[0] = 0;
    const [, m0, al] = this.shape(), [, m1] = this.shape(b2, s2);
    const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], r = [0, 0, 0];
    for (let i = 0; i < n; i++) {
      const u = [(m1[i][0] - m0[i][0]) / C.DT, (m1[i][1] - m0[i][1]) / C.DT];
      const k = K.L0 * (1 + this.s[i]) * Math.pow(1 / (1 + this.s[i]), this.anchor);
      const t = [Math.cos(al[i]), Math.sin(al[i])], q = [-t[1], t[0]];
      const KK = [[k * (this.ct * t[0] * t[0] + this.cn * q[0] * q[0]), k * (this.ct * t[0] * t[1] + this.cn * q[0] * q[1])],
                  [k * (this.ct * t[1] * t[0] + this.cn * q[1] * q[0]), k * (this.ct * t[1] * t[1] + this.cn * q[1] * q[1])]];
      const B = [[1, 0, -m0[i][1]], [0, 1, m0[i][0]]];
      const KB = [0, 1].map(a => [0, 1, 2].map(c => KK[a][0] * B[0][c] + KK[a][1] * B[1][c]));
      const Ku = [KK[0][0] * u[0] + KK[0][1] * u[1], KK[1][0] * u[0] + KK[1][1] * u[1]];
      for (let a = 0; a < 3; a++) { for (let c = 0; c < 3; c++) A[a][c] += B[0][a] * KB[0][c] + B[1][a] * KB[1][c]; r[a] -= B[0][a] * Ku[0] + B[1][a] * Ku[1]; }
    }
    for (let a = 0; a < 3; a++) A[a][a] += 1e-9;
    const v = solve3(A, r), c = Math.cos(this.th), s = Math.sin(this.th);
    this.pos = [this.pos[0] + C.DT * (c * v[0] - s * v[1]), this.pos[1] + C.DT * (s * v[0] + c * v[1])];
    this.th += C.DT * v[2]; this.b = b2; this.s = s2; this.t++;
    return this.obs();
  }
}

class SegRule {                                  // 20 numbers; optional 6 more (browser only, start at 0): command and threat inputs
  constructor(theta) { this.th = theta; this.E = theta.length >= 26 ? theta.slice(20, 26) : null; }
  reset(env, phi0) {
    const th = this.th, n = env.n; this.w0 = 2 * Math.PI * Math.exp(th[0]); this.Fp = th.slice(1, 4); this.cw = th.slice(4, 6); this.cpsi = th.slice(6, 8);
    this.W = [th.slice(8, 14), th.slice(14, 20)];
    this.phi = phi0 ? phi0.slice() : Array.from({ length: n }, () => (Math.random() * 2 - 1) * Math.PI);
  }
  act(o, cmd = 0, threat = null) {
    const n = o.length, old = this.phi.slice(), out = [], E = this.E, t = threat || [0, 0];
    for (let i = 0; i < n; i++) {
      let coup = 0; const nb = [i - 1, i + 1];
      for (let k = 0; k < 2; k++) if (nb[k] >= 0 && nb[k] < n) coup += this.cw[k] * Math.sin(old[nb[k]] - old[i] - this.cpsi[k]);
      let fp = o[i][0] * this.Fp[0] + o[i][1] * this.Fp[1] + o[i][2] * this.Fp[2];
      if (E) fp += E[2] * cmd + E[5] * t[1];
      this.phi[i] = old[i] + (this.w0 * (1 + Math.tanh(fp)) + 2 * Math.PI * coup) * C.DT;
      const x = [Math.cos(this.phi[i]), Math.sin(this.phi[i]), o[i][0], o[i][1], o[i][2], 1];
      const extra = E ? [E[0] * cmd + E[1] * cmd * i / Math.max(1, n - 1) + E[3] * t[0] + E[4] * t[1], 0] : [0, 0];
      out.push(this.W.map((r, j) => Math.tanh((j === 0 && this.bendExtOnly ? 0 : r.reduce((s, wk, k) => s + wk * x[k], 0)) + extra[j])));
    }
    return out;
  }
}

root.Sim = { C, K, Crawler, Milli, LegRule, Chain, SegRule, Brain, brainSenses, pushOut };
if (typeof module !== 'undefined') module.exports = root.Sim;
})(typeof window !== 'undefined' ? window : globalThis);
