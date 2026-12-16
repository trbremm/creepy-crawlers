// The memory toy's parts in the browser: a JavaScript port of library/port.py (Strip, the field port), as docs/spider/engine.js, plus
// the two memories of memory/latch.py and memory/bitschool.py. Parts and constants come from parts.json (memory/export_js.py).
// Nothing is trained here; link weights are rebuilt from the parts' learned point places, as in Python.
(function (root) {
let C = null;
function pairs(S, loop, K) {
  const out = [];
  for (let i = 0; i < S * K; i++) { const sl = Math.floor(i / K), seen = new Set();
    for (let off = -2; off <= 2; off++) { if (loop && S < 5 && (off === -2 || off === 2)) continue; let sj = sl + off; if (!loop && (sj < 0 || sj >= S)) continue; sj = ((sj % S) + S) % S;
      for (let k = 0; k < K; k++) { const j = sj * K + k; if (j !== i && !seen.has(j)) { seen.add(j); out.push([i, j]); } } } }
  return out;
}
function link(d, dz, B, G) { const win = Math.max(0, 1 - (d / C.REACH) ** 2) ** 2; let w = 0;
  for (let q = 0; q < 4; q++) { const bd = win * Math.exp(-(((d - C.CENTRES[q]) / C.BW) ** 2)); w += bd * B[q] + bd * G[q] * dz / d; } return w; }

class Strip {                                       // port.Strip: part slices and field slices (null); arrows read from the points' places
  constructor(slots, loop = false) {
    const K = C.K, S = slots.length, N = S * K; this.K = K; this.S = S; this.N = N;
    const FTH = Array.from({ length: K }, (_, k) => 2 * Math.PI * k / K), first = slots.find(p => p);
    this.fidx = []; slots.forEach((p, i) => { if (!p) this.fidx.push(i); });
    const r = new Float64Array(N), th = new Float64Array(N), z = new Float64Array(N); this.A = new Float64Array(N); this.base = new Float64Array(N);
    for (let n = 0; n < N; n++) { const s = Math.floor(n / K), k = n % K, p = slots[s];
      if (p) { r[n] = p.r[k]; th[n] = p.th[k]; z[n] = p.z[k]; this.A[n] = p.A; this.base[n] = p.base[k]; } else { r[n] = C.FIELD_R; th[n] = FTH[k]; z[n] = C.FIELD_Z; } }
    const I = [], J = [], Wv = [];
    for (const [i, j] of pairs(S, loop, K)) {
      let dz = (Math.floor(j / K) + z[j]) - (Math.floor(i / K) + z[i]); if (loop) dz = (((dz + S / 2) % S) + S) % S - S / 2;
      const dx = r[j] * Math.cos(th[j]) - r[i] * Math.cos(th[i]), dy = r[j] * Math.sin(th[j]) - r[i] * Math.sin(th[i]);
      const d = Math.sqrt(dx * dx + dy * dy + dz * dz + 1e-9), p = slots[Math.floor(i / K)] || first;
      I.push(i); J.push(j); Wv.push(link(d, dz, p.B, p.G)); }
    this.I = Int32Array.from(I); this.J = Int32Array.from(J); this.Wv = Float64Array.from(Wv);
    this.cos = Float64Array.from(th, Math.cos); this.sin = Float64Array.from(th, Math.sin); this.FTH = FTH; this.u = new Float64Array(N);
    this.r = r; this.th = th; this.z = z;
  }
  state() { return new Float64Array(this.N); }
  // The two mirrored states share the frozen strip, never the material history.
  attach(h, Slice) {
    this.layers ??= new WeakMap();
    const slices = [];
    for (let s=1; s<this.S; s++) {
      const points = Array.from({length:this.K}, (_, k) => {
        const i = s*this.K+k;
        return {x:this.r[i]*this.cos[i], y:this.r[i]*this.sin[i], z:this.z[i]};
      });
      slices.push(new Slice(points, s*this.K));
    }
    this.layers.set(h, {slices, drive:this.state()});
    return slices;
  }
  advance(h) {
    const layer = this.layers?.get(h);
    if (!layer) return;
    for (const slice of layer.slices) slice.advance(h, layer.drive);
    return layer.drive;
  }
  step(h, fields) {                                 // fields [[mx, my]] per field slice -> arrows [S][2]
    const N = this.N, K = this.K, a = C.ALPHA, u = this.u;
    const drive = this.advance(h);
    for (let n = 0; n < N; n++) u[n] = this.A[n] * h[n] + this.base[n] + (drive ? drive[n] : 0);
    for (let e = 0; e < this.I.length; e++) u[this.I[e]] += this.Wv[e] * h[this.J[e]];
    for (let n = 0; n < N; n++) h[n] = (1 - a) * h[n] + a * Math.tanh(u[n]);
    this.fidx.forEach((s, j) => { const f = fields[j] || [0, 0]; for (let k = 0; k < K; k++) h[s * K + k] = f[0] * Math.cos(this.FTH[k]) + f[1] * Math.sin(this.FTH[k]); });
    const ar = []; for (let s = 0; s < this.S; s++) { let x = 0, y = 0; for (let k = 0; k < K; k++) { const n = s * K + k; x += h[n] * this.cos[n]; y += h[n] * this.sin[n]; } ar.push([x * 2 / K, y * 2 / K]); }
    return ar;
  }
}

// RelayRing (memory/latch.py Ring): a shelf relay chain of n slices closed through ONE join (slot 0 hears the last slice one tick late).
// seam: false = memory bit, true = half turn on the join = clock. write(v) forces the join for this tick.
class RelayRing {
  constructor(p, n) { this.n = n; this.st = new Strip([null, ...Array(n).fill(p)]); this.h = this.st.state(); this.ar = Array.from({ length: n + 1 }, () => [0, 0]); }
  step(seam, write = null) { const last = this.ar[this.n][0]; const j = write !== null ? write : (seam ? -last : last);
    this.ar = this.st.step(this.h, [[j, 0]]); return this.ar.slice(1).map(a => a[0]); }
}

// BitRing (memory/bitschool.py): one write field slice inside a ring of n part slices (slices wrap round), run as a mirror pair:
// out = (g(c) - g(-c)) / 2. step(c) -> the n part slices' arrow x (the bit, +-0.8).
class BitRing {
  constructor(p, n) { this.n = n; this.st = new Strip([null, ...Array(n).fill(p)], true); this.ha = this.st.state(); this.hb = this.st.state(); this.out = new Array(n).fill(0); this.h = this.ha; }
  step(c) { const a = this.st.step(this.ha, [[c, 0]]), b = this.st.step(this.hb, [[-c, 0]]); this.out = a.slice(1).map((v, i) => 0.5 * (v[0] - b[i + 1][0])); return this.out; }
}
function load(consts) { C = consts; }
root.MEMBRAIN = { load, Strip, RelayRing, BitRing };
if (typeof module !== 'undefined') module.exports = root.MEMBRAIN;
})(typeof window !== 'undefined' ? window : globalThis);
