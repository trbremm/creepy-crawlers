// The twist multiplier on the shelves page (library/port.py Strip and turn, LOG 2026-12-08 14:20 / 14:39). A number-to-angle part (nangle)
// is a strip [field, part, part]: write (b, 0) into the field slice, and the arrow of slice 1 points at angle arccos(b), one tick later.
// Turning a dip-code arrow (a, 0) by that angle gives x = a cos(arccos b) = a·b: the product is made by the turn. Two twists in a row: a·b·c.
// Needs twist_parts.js (TWIST). Checked against Python by twist_check.js (node docs/catalog/twist_check.js).
(function (root) {
const C = (typeof TWIST !== 'undefined' ? TWIST : require('./twist_parts.js')).consts;
class Strip {                                        // port.Strip, open: slots are parts or null (a field slice)
  constructor(slots) {
    const K = C.K, S = slots.length, N = S * K, first = slots.find(p => p), FTH = Array.from({ length: K }, (_, k) => 2 * Math.PI * k / K);
    this.K = K; this.S = S; this.N = N; this.FTH = FTH; this.fidx = []; slots.forEach((p, i) => { if (!p) this.fidx.push(i); });
    this.materialSlots = slots;
    const r = new Float64Array(N), th = new Float64Array(N), z = new Float64Array(N); this.A = new Float64Array(N); this.base = new Float64Array(N);
    for (let n = 0; n < N; n++) { const s = Math.floor(n / K), k = n % K, p = slots[s];
      if (p) { r[n] = p.r[k]; th[n] = p.th[k]; z[n] = p.z[k]; this.A[n] = p.A; this.base[n] = p.base[k]; } else { r[n] = C.FIELD_R; th[n] = FTH[k]; z[n] = C.FIELD_Z; } }
    const I = [], J = [], W = [];
    for (let i = 0; i < N; i++) { const si = Math.floor(i / K);
      for (let off = -2; off <= 2; off++) { const sj = si + off; if (sj < 0 || sj >= S) continue;
        for (let k = 0; k < K; k++) { const j = sj * K + k; if (j === i) continue;
          const dz = (sj + z[j]) - (si + z[i]), dx = r[j] * Math.cos(th[j]) - r[i] * Math.cos(th[i]), dy = r[j] * Math.sin(th[j]) - r[i] * Math.sin(th[i]);
          const d = Math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9), win = Math.max(0, 1 - (d / C.REACH) ** 2) ** 2, p = slots[si] || first; let w = 0;
          for (let q = 0; q < 4; q++) { const bd = win * Math.exp(-(((d - C.CENTRES[q]) / C.BW) ** 2)); w += bd * p.B[q] + bd * p.G[q] * dz / d; }
          I.push(i); J.push(j); W.push(w); } } }
    this.I = Int32Array.from(I); this.J = Int32Array.from(J); this.W = Float64Array.from(W); this.cos = Float64Array.from(th, Math.cos); this.sin = Float64Array.from(th, Math.sin);
    this.h = new Float64Array(N); this.u = new Float64Array(N);
  }
  step(fields) {                                     // fields: [mx, my] per field slice -> the arrow of every slice
    const N = this.N, K = this.K, h = this.h, u = this.u, a = C.ALPHA;
    for (let n = 0; n < N; n++) u[n] = this.A[n] * h[n] + this.base[n];
    if (this.materialSlots) globalThis.HyperBench?.strip(h,u,this.materialSlots);
    for (let e = 0; e < this.I.length; e++) u[this.I[e]] += this.W[e] * h[this.J[e]];
    for (let n = 0; n < N; n++) h[n] = (1 - a) * h[n] + a * Math.tanh(u[n]);
    this.fidx.forEach((s, j) => { const f = fields[j]; for (let k = 0; k < K; k++) h[s * K + k] = f[0] * Math.cos(this.FTH[k]) + f[1] * Math.sin(this.FTH[k]); });
    const ar = []; for (let s = 0; s < this.S; s++) { let x = 0, y = 0; for (let k = 0; k < K; k++) { const n = s * K + k; x += h[n] * this.cos[n]; y += h[n] * this.sin[n]; } ar.push([x * 2 / K, y * 2 / K]); }
    return ar;
  }
}
class NAngle {                                       // [F(b, 0), P, P] -> the whole arrow of slice 1
  constructor(name) { const p = (typeof TWIST !== 'undefined' ? TWIST : require('./twist_parts.js')).parts[name]; this.st = new Strip([null, p, p]); this.u = [1, 0]; }
  step(b) { this.u = this.st.step([[b, 0]])[1]; return this.u; }
}
const turn = (m, u) => { const ph = Math.atan2(u[1], u[0]), c = Math.cos(ph), s = Math.sin(ph); return [c * m[0] - s * m[1], s * m[0] + c * m[1]]; };
root.TWISTJS = { Strip, NAngle, turn };
if (typeof module !== 'undefined') module.exports = root.TWISTJS;
})(typeof window !== 'undefined' ? window : globalThis);
