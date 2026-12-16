// The spider's brain parts in the browser: a JavaScript port of library/port.py (Strip, the field port) for the KEEP cell, and of
// bug/vol.py (Ribbon) + library/vision.py (Seer) for the shelf eye and steer. Parts and constants come from parts.json
// (spider/export_js.py). Nothing is trained here; the link weights are rebuilt from the parts' learned point places, as in Python.
(function (root) {
let C = null;                                       // constants from parts.json
function pairs(S, loop, K, skip2) {                 // every point hears every point within two slices (once per pair)
  const out = [];
  for (let i = 0; i < S * K; i++) { const sl = Math.floor(i / K), seen = new Set();
    for (let off = -2; off <= 2; off++) { if (skip2 && loop && S < 5 && (off === -2 || off === 2)) continue; let sj = sl + off; if (!loop && (sj < 0 || sj >= S)) continue; sj = ((sj % S) + S) % S;
      for (let k = 0; k < K; k++) { const j = sj * K + k; if (j !== i && !seen.has(j)) { seen.add(j); out.push([i, j]); } } } }
  return out;
}
function link(d, dz, B, G) { const win = Math.max(0, 1 - (d / C.REACH) ** 2) ** 2; let w = 0;
  for (let q = 0; q < 4; q++) { const bd = win * Math.exp(-(((d - C.CENTRES[q]) / C.BW) ** 2)); w += bd * B[q] + bd * G[q] * dz / d; } return w; }

// ---------- port.Strip: part slices and field slices; arrows read from the points' places ----------
class Strip {
  constructor(slots, loop = false) {
    const K = C.K, S = slots.length, N = S * K; this.K = K; this.S = S; this.N = N;
    const FTH = Array.from({ length: K }, (_, k) => 2 * Math.PI * k / K), first = slots.find(p => p);
    this.fidx = []; slots.forEach((p, i) => { if (!p) this.fidx.push(i); });
    this.materialSlots = slots;
    const r = new Float64Array(N), th = new Float64Array(N), z = new Float64Array(N); this.A = new Float64Array(N); this.base = new Float64Array(N);
    for (let n = 0; n < N; n++) { const s = Math.floor(n / K), k = n % K, p = slots[s];
      if (p) { r[n] = p.r[k]; th[n] = p.th[k]; z[n] = p.z[k]; this.A[n] = p.A; this.base[n] = p.base[k]; } else { r[n] = C.FIELD_R; th[n] = FTH[k]; z[n] = C.FIELD_Z; } }
    const I = [], J = [], Wv = [];
    for (const [i, j] of pairs(S, loop, K, true)) {
      let dz = (Math.floor(j / K) + z[j]) - (Math.floor(i / K) + z[i]); if (loop) dz = (((dz + S / 2) % S) + S) % S - S / 2;
      const dx = r[j] * Math.cos(th[j]) - r[i] * Math.cos(th[i]), dy = r[j] * Math.sin(th[j]) - r[i] * Math.sin(th[i]);
      const d = Math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9), p = slots[Math.floor(i / K)] || first;
      I.push(i); J.push(j); Wv.push(link(d, dz, p.B, p.G)); }
    this.I = Int32Array.from(I); this.J = Int32Array.from(J); this.Wv = Float64Array.from(Wv);
    this.cos = Float64Array.from(th, Math.cos); this.sin = Float64Array.from(th, Math.sin); this.FTH = FTH; this.u = new Float64Array(N);
    this.r = r; this.th = th; this.z = z;
  }
  state() { return new Float64Array(this.N); }
  step(h, fields) {                                 // fields [[mx, my]] per field slice -> arrows [S][2]
    const N = this.N, K = this.K, a = C.ALPHA, u = this.u;
    for (let n = 0; n < N; n++) u[n] = this.A[n] * h[n] + this.base[n];
    if (this.materialSlots) globalThis.HyperBench?.strip(h,u,this.materialSlots);
    for (let e = 0; e < this.I.length; e++) u[this.I[e]] += this.Wv[e] * h[this.J[e]];
    for (let n = 0; n < N; n++) h[n] = (1 - a) * h[n] + a * Math.tanh(u[n]);
    this.fidx.forEach((s, j) => { const f = fields[j] || [0, 0]; for (let k = 0; k < K; k++) h[s * K + k] = f[0] * Math.cos(this.FTH[k]) + f[1] * Math.sin(this.FTH[k]); });
    const ar = []; for (let s = 0; s < this.S; s++) { let x = 0, y = 0; for (let k = 0; k < K; k++) { const n = s * K + k; x += h[n] * this.cos[n]; y += h[n] * this.sin[n]; } ar.push([x * 2 / K, y * 2 / K]); }
    return ar;
  }
}

// ---------- vol.Ribbon: older parts with trained input gains and read-outs (the shelf eye and steer) ----------
class Ribbon {
  constructor(p, S, loop = false) {
    this.materialSlots = Array(S).fill(p);
    const K = C.K, N = S * K; this.S = S; this.N = N; this.K = K;
    const g2 = v => Array.isArray(v) ? v : [v]; this.Cn = g2(p.gin[0]).length; this.On = g2(p.ro[0]).length;
    this.gin = new Float64Array(N * this.Cn); this.ro = new Float64Array(N * this.On); this.bias = new Float64Array(N); this.A = p.A; this.c = g2(p.c);
    for (let n = 0; n < N; n++) { const k = n % K, gi = g2(p.gin[k]), ro = g2(p.ro[k]);
      for (let c = 0; c < this.Cn; c++) this.gin[n * this.Cn + c] = gi[c]; for (let o = 0; o < this.On; o++) this.ro[n * this.On + o] = ro[o]; this.bias[n] = p.bias[k]; }
    const s = n => Math.floor(n / K) + p.z[n % K], R = n => p.r[n % K], T = n => p.th[n % K]; const I = [], J = [], Wv = [];
    for (const [i, j] of pairs(S, loop, K, false)) {
      let dz = s(j) - s(i); if (loop) dz = (((dz + S / 2) % S) + S) % S - S / 2;
      const dx = R(j) * Math.cos(T(j)) - R(i) * Math.cos(T(i)), dy = R(j) * Math.sin(T(j)) - R(i) * Math.sin(T(i));
      const d = Math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9); I.push(i); J.push(j); Wv.push(link(d, dz, p.B, p.G)); }
    this.I = Int32Array.from(I); this.J = Int32Array.from(J); this.Wv = Float64Array.from(Wv); this.u = new Float64Array(N);
  }
  state() { return new Float64Array(this.N); }
  step(h, x) {                                      // x [S][Cn] -> read-outs [S][On]
    const N = this.N, K = this.K, a = C.ALPHA, u = this.u, Cn = this.Cn, On = this.On;
    for (let n = 0; n < N; n++) { const xs = x[Math.floor(n / K)]; let dr = this.bias[n]; for (let c = 0; c < Cn; c++) dr += (xs[c] || 0) * this.gin[n * Cn + c]; u[n] = this.A * h[n] + dr; }
    if (this.materialSlots) globalThis.HyperBench?.strip(h,u,this.materialSlots);
    for (let e = 0; e < this.I.length; e++) u[this.I[e]] += this.Wv[e] * h[this.J[e]];
    for (let n = 0; n < N; n++) h[n] = (1 - a) * h[n] + a * Math.tanh(u[n]);
    const out = []; for (let s = 0; s < this.S; s++) { const o = this.c.slice(); for (let k = 0; k < K; k++) { const n = s * K + k; for (let q = 0; q < On; q++) o[q] += h[n] * this.ro[n * On + q]; } out.push(o); }
    return out;
  }
}

// ---------- vision.Seer: brightness ring -> bearing ring (and its mirror image) -> arrow -> steer ----------
class Seer {
  constructor(P, bearing, steer, N) { const p = P[bearing], q = P[steer]; this.N = N; this.mi = Array.from({ length: N }, (_, i) => (N - i) % N);
    this.eye = new Ribbon(p, N, true); this.he = this.eye.state(); this.hm = this.eye.state(); this.st = new Ribbon(q, 2); this.hs = this.st.state(); this.m = [0, 0]; this.o = new Array(N).fill(0); this.b = new Array(N).fill(0); }
  step(b) { const N = this.N; this.b = b; const oa = this.eye.step(this.he, b.map(v => [v])), ob = this.eye.step(this.hm, this.mi.map(i => [b[i]]));
    const o = Array.from({ length: N }, (_, i) => 0.5 * (oa[i][0] + ob[this.mi[i]][0])); this.o = o;
    const s = this.st.step(this.hs, [this.m, this.m])[1][0];
    let mx = 0, my = 0; for (let i = 0; i < N; i++) { const ph = 2 * Math.PI * i / N; mx += o[i] * Math.cos(ph); my += o[i] * Math.sin(ph); } this.m = [mx * 2 / N, my * 2 / N]; return s; }
}

// ---------- the KEEP cell: [F(side, front), P, P], steer = arrow x of slice 1 ----------
class Keep {
  constructor(P, name) { const p = P[name]; this.st = new Strip([null, p, p]); this.h = this.st.state(); this.ar = [[0, 0], [0, 0], [0, 0]]; }
  step(f) { this.ar = this.st.step(this.h, [[f[0], f[1]]]); return this.ar[1][0]; }
}
function load(consts) { C = consts; }
root.SPIDERBRAIN = { load, Strip, Ribbon, Seer, Keep };
if (typeof module !== 'undefined') module.exports = root.SPIDERBRAIN;
})(typeof window !== 'undefined' ? window : globalThis);
