// The habituating ring's dynamics (neurons/plastic.py PlasticRing.step), on numbers exported by neurons/export_habit_js.py.
// Every point: h <- (1-a) h + a tanh(A h + W h + sum_c gin_c (1 + tanh s_c) x_c + bias). Then every input link writes its own trace:
// s_c <- (1 - lam) s_c + eta (a x_c post + b x_c + c post), post = (h + 1) / 2. Reading and writing in one act.
(function (root) {
  class Ring {
    constructor(d, rule) { this.d = d; this.r = rule; this.C = d.gin.length / d.n; this.h = new Float64Array(d.n); this.s = new Float64Array(d.n * this.C); }
    reset() { globalThis.HyperBench?.forget(this); this.h.fill(0); this.s.fill(0); }
    step(x) {            // x[col][kind] -> read-outs [N]
      const d = this.d, r = this.r, C = this.C, h = this.h, n = d.n, u = new Float64Array(n), hn = new Float64Array(n);
      const extra = globalThis.HyperBench?.ring(this,h,d);
      for (let k = 0; k < d.I.length; k++) u[d.I[k]] += d.w[k] * h[d.J[k]];
      for (let i = 0; i < n; i++) {
        const xi = x[d.col[i]]; let drive = d.bias[i] + (extra ? extra[i] : 0);
        for (let c = 0; c < C; c++) drive += xi[c] * d.gin[i * C + c] * (1 + Math.tanh(this.s[i * C + c]));
        hn[i] = (1 - d.alpha[i]) * h[i] + d.alpha[i] * Math.tanh(d.A * h[i] + u[i] + drive);
        const post = (hn[i] + 1) / 2;
        for (let c = 0; c < C; c++) { const j = i * C + c; this.s[j] = (1 - r.lam) * this.s[j] + r.eta * (r.a * xi[c] * post + r.b * xi[c] + r.c * post); }
      }
      this.h = hn; const N = x.length, o = new Array(N).fill(d.c);
      for (let i = 0; i < n; i++) o[d.col[i]] += hn[i] * d.ro[i];
      return o;
    }
    // mean link factor (1 + tanh s) of one column's links of one kind: 1 = fresh, 0 = fully habituated
    factor(col, c) { const d = this.d; let t = 0, m = 0; for (let i = 0; i < d.n; i++) if (d.col[i] === col) { t += 1 + Math.tanh(this.s[i * this.C + c]); m++; } return m ? t / m : 1; }
  }
  const api = { Ring };
  if (typeof module !== 'undefined') module.exports = api; else root.HabitEngine = api;
})(this);
