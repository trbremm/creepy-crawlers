// The typed chooser ring's dynamics (neurons/typed.py TypedRing.step), on numbers exported by neurons/export_js.py.
// Excitatory points: h <- (1-a) h + a tanh(A h + W h + gin f + bias + gp * pool). Inhibitory points: hear relu(h) of their senders, no self
// term, rate relu(tanh(.)) >= 0, and act on the rest only through the pool (sum over columns of each column's mean inhibitory rate).
(function (root) {
  class Ring {
    constructor(d) { this.d = d; this.h = new Float64Array(d.n); }
    reset() { globalThis.HyperBench?.forget(this); this.h.fill(0); }
    pool(h) { const d = this.d; let s = 0, c = 0, n = 0;
      if (d.poolnorm === 'mean') { for (let i = 0; i < d.n; i++) if (d.inh[i]) { s += h[i]; n++; } return n ? s / n : 0; }
      for (let i = 0; i < d.n; i++) if (d.inh[i]) s += h[i] * d.icw[i]; return s; }
    step(f, noise = 0) {            // f: field per column [N] -> read-outs [N]
      const d = this.d, h = this.h, n = d.n, uE = new Float64Array(n), uI = new Float64Array(n);
      const extra = globalThis.HyperBench?.ring(this,h,d);
      for (let k = 0; k < d.I.length; k++) { const i = d.I[k], j = d.J[k], w = d.w[k]; uE[i] += w * h[j]; uI[i] += w * Math.max(h[j], 0); }
      const P = this.pool(h), hn = new Float64Array(n);
      for (let i = 0; i < n; i++) {
        const drive = d.gin[i] * f[d.col[i]] + d.bias[i] + (extra ? extra[i] : 0) + d.gp[i] * P;
        let a;
        if (d.inh[i]) a = Math.max(Math.tanh(uI[i] + drive), 0); else a = Math.tanh(d.A * h[i] + uE[i] + drive);
        let v = (1 - d.alpha[i]) * h[i] + d.alpha[i] * a;
        if (noise) v += noise * gauss();
        hn[i] = d.inh[i] ? Math.max(v, 0) : v;
      }
      this.h = hn; const N = f.length, o = new Array(N).fill(d.c);
      for (let i = 0; i < n; i++) o[d.col[i]] += hn[i] * d.ro[i];
      return o;
    }
  }
  function gauss() { let u = 0, v = 0; while (!u) u = Math.random(); v = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  function arrow(o) { const N = o.length; let x = 0, y = 0; for (let i = 0; i < N; i++) { const a = 2 * Math.PI * i / N; x += o[i] * Math.cos(a); y += o[i] * Math.sin(a); } return [2 * x / N, 2 * y / N]; }
  const api = { Ring, arrow };
  if (typeof module !== 'undefined') module.exports = api; else root.ChooserEngine = api;
})(this);
