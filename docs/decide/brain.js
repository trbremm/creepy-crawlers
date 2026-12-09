/* The meadow bug's brain in the browser (decide/choose.py Brain at density 1), stepped from the exported trained numbers (decide_parts.js).
   Shelf parts: the mirror-paired bearing eye (food ring and spider ring), the hold cell (fear), the two gate cells (flee, rest), and the
   memory thread's ring bit. Scaffolds (hand-written, labelled): hunger = 1 - energy, fatigue = the body's fatigue, the rest latch.
   Works in the page and in node (decide/toy_test.js checks it against Python). */
(function (root) {
  class Sparse { constructor(W) { this.i = Int32Array.from(W.i); this.j = Int32Array.from(W.j); this.w = Float64Array.from(W.w); }
    mul(h, out) { out.fill(0); const I = this.i, J = this.j, w = this.w; for (let k = 0; k < w.length; k++) out[I[k]] += w[k] * h[J[k]]; return out; } }

  class Eye {  // vision/stack.Stack (density 1) run as a mirror pair, as hopper/peer.EyeB
    constructor(e, N, AL) { this.e = e; this.N = N; this.AL = AL; this.W = new Sparse(e.W); this.h = [new Float64Array(e.n), new Float64Array(e.n)]; this.tmp = new Float64Array(e.n);
      this.mi = [...Array(N).keys()].map(i => (N - i) % N); }
    step(b) {
      const e = this.e, N = this.N, AL = this.AL, o2 = [new Float64Array(N), new Float64Array(N)];
      for (let r = 0; r < 2; r++) {
        const x = r === 0 ? b : this.mi.map(i => b[i]), h = this.h[r]; this.W.mul(h, this.tmp);
        for (let k = 0; k < e.n; k++) h[k] = (1 - AL) * h[k] + AL * Math.tanh(e.A[k] * h[k] + this.tmp[k] + x[e.col[k]] * e.gin[k] + e.bias[k]);
        for (let k = 0; k < N; k++) o2[r][k] = e.c;
        for (let k = 0; k < e.n; k++) o2[r][e.col[k]] += h[k] * e.ro[k];
      }
      let ax = 0, ay = 0;
      for (let i = 0; i < N; i++) { const o = 0.5 * (o2[0][i] + o2[1][this.mi[i]]), ph = 2 * Math.PI * i / N; ax += o * Math.cos(ph); ay += o * Math.sin(ph); }
      return [ax * 2 / N, ay * 2 / N];
    }
  }

  class Strip {  // library/density.DenseStrip at density 1 (averaged links = the plain rule at 1x); pair: mirror pair
    constructor(s, AL, pair) { this.s = s; this.AL = AL; this.pair = pair; this.W = new Sparse(s.W); this.h = [new Float64Array(s.n), new Float64Array(s.n)]; this.tmp = new Float64Array(s.n); }
    one(h, F) {   // F: field arrows [[x, y], ...] in the order of the field slices
      const s = this.s, AL = this.AL; this.W.mul(h, this.tmp);
      for (let k = 0; k < s.n; k++) {
        if (s.isf[k]) { const f = F[s.fi[k]]; h[k] = f[0] * s.fc[k][0] + f[1] * s.fc[k][1]; }
        else h[k] = (1 - AL) * h[k] + AL * Math.tanh(s.A[k] * h[k] + this.tmp[k] + s.base[k]);
      }
    }
    arrow(h, sl) { const s = this.s; let x = 0, y = 0; for (let k = 0; k < s.n; k++) if (s.sl[k] === sl) { x += h[k] * s.rd[k][0]; y += h[k] * s.rd[k][1]; } return [x, y]; }
    step(F, slices) {   // -> arrow of each listed slice (mirror pair: x = (g(f) - g(mirror f)) / 2)
      slices = slices || [this.s.out]; this.one(this.h[0], F);
      if (!this.pair) return slices.map(sl => this.arrow(this.h[0], sl));
      this.one(this.h[1], F.map(f => [-f[0], f[1]]));
      return slices.map(sl => { const a = this.arrow(this.h[0], sl), b = this.arrow(this.h[1], sl); return [0.5 * (a[0] - b[0]), 0.5 * (a[1] + b[1])]; });
    }
  }

  const sig = x => 1 / (1 + Math.exp(-x)), clip = (x, a, b) => Math.max(a, Math.min(b, x));
  function teacher(h, f, fear, held) {   // the hand selector (scaffold teacher), as decide/choose.py
    return [sig(12 * (fear - 0.2 - 0.35 * h)), sig(10 * (f + 0.5 * held - 1.0 * h - 2.0 * fear - 0.4))];
  }

  class Brain {
    /* arm: 'blend' (today's board: arrows summed, full speed), 'hand' (hand selector), 'trained' (the two trained gate cells)
       latch: 'hand' (the scaffold) or 'bit' (the memory thread's trained ring bit, no retraining) */
    constructor(P, seed, arm, latch) {
      const C = P.consts, S = P.seeds[seed]; this.C = C; this.arm = arm; this.latchKind = latch; this.AL = C.ALPHA;
      this.ef = new Eye(S.eye, C.N, C.ALPHA); this.ed = new Eye(S.eye, C.N, C.ALPHA); this.off = [0, 0];
      { const e = new Eye(S.eye, C.N, C.ALPHA), b = new Array(C.N).fill(0.05); let a; for (let t = 0; t < 40; t++) a = e.step(b); this.off = [a[0] * C.GEYE, a[1] * C.GEYE]; }  // calibration probe
      this.hold = new Strip(S.hold, C.ALPHA, true);
      this.gates = arm === 'trained' ? [new Strip(S.gates.flee, C.ALPHA, false), new Strip(S.gates.rest, C.ALPHA, false)] : null;
      this.bit = latch === 'bit' ? new Strip(P.bit, C.ALPHA, true) : null; this.bt = 0; this.held = 0;
      this.vf = [0, 0]; this.vd = [0, 0]; this.fear = 0; this.g = [0, 0]; this.last = {};
    }
    latch(f) {
      const C = this.C;
      if (!this.bit) { this.held = f > C.LATCH_ON ? 1 : f < C.LATCH_OFF ? 0 : this.held; return this.held; }
      const c = this.bt < 3 ? -1 : f > C.LATCH_ON ? 1 : f < C.LATCH_OFF ? -1 : 0; this.bt++;
      const out = this.held, a = this.bit.step([[c, 0]], [1, 2, 3, 4]); const x = (a[0][0] + a[1][0] + a[2][0] + a[3][0]) / 4;
      this.held = clip((x / 0.8 + 1) / 2, 0, 1); return out;     // one tick late (the port)
    }
    step(o) {   // o: {fe: food ring [N], se: spider ring [N], hunger, fatigue} -> {arrow, speed}
      const C = this.C, vf = this.vf, vd = this.vd, vF = [vf[0] + C.EXPLORE, vf[1]], vX = [-vd[0], -vd[1]];
      const held = this.latch(o.fatigue), fear = this.fear; let arrow, speed, gf = NaN, gr = NaN;
      if (this.arm === 'blend') { arrow = [vF[0] + vX[0], vF[1] + vX[1]]; speed = 1; }
      else {
        if (this.arm === 'hand') [gf, gr] = teacher(o.hunger, o.fatigue, fear, held);
        else { [gf, gr] = this.g; const F = [[o.hunger, o.fatigue], [fear, held]]; this.g = [this.gates[0].step(F)[0][0], this.gates[1].step(F)[0][0]]; }
        const k = clip(gf, 0, 1); arrow = [vF[0] + k * (vX[0] - vF[0]), vF[1] + k * (vX[1] - vF[1])]; speed = 1 - clip(gr, 0, 1);
      }
      const a = this.ef.step(o.fe), d = this.ed.step(o.se);
      this.vf = [a[0] * C.GEYE - this.off[0], a[1] * C.GEYE - this.off[1]]; this.vd = [d[0] * C.GEYE - this.off[0], d[1] * C.GEYE - this.off[1]];
      const strength = clip(Math.hypot(this.vd[0], this.vd[1]), 0, 1.5);
      this.fear = clip(this.hold.step([[strength, 0]])[0][0], 0, 1.5);
      this.last = {gf, gr, fear: this.fear, held, vf: this.vf, vd: this.vd, arrow, speed}; return {arrow, speed};
    }
  }
  const api = {Brain, Eye, Strip, teacher};
  if (typeof module !== 'undefined') module.exports = api; else root.DecideBrain = api;
})(typeof window !== 'undefined' ? window : globalThis);
