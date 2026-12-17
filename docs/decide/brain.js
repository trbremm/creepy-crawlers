/* The meadow bug's brain in the browser (decide/choose.py Brain at density 1), stepped from the exported trained numbers (decide_parts.js).
   Shelf parts: the mirror-paired bearing eye (food ring and spider ring), the hold cell (fear), the two gate cells (flee, rest), and the
   memory thread's ring bit. Feedback uses the trained comparator twice, with fitted levels and gain, starting at zero.
   Or (drives 'chain'): hunger and fatigue counted by two up/down integrators made of the two-way chain part (library/twoway.py).
   Works in the page and in node (decide/toy_test.js checks it against Python). */
(function (root) {
  const rest = {"part": "compare_g4_avg_s2", "on": 0.75, "off": 0.15000000596046448, "gain": 4473925.0, "labels": 64, "write_probes": 180, "unresolved": 44}; // erasure/export_rest.py
  class Sparse { constructor(W) { this.i = Int32Array.from(W.i); this.j = Int32Array.from(W.j); this.w = Float64Array.from(W.w); }
    mul(h, out) { out.fill(0); const I = this.i, J = this.j, w = this.w; for (let k = 0; k < w.length; k++) out[I[k]] += w[k] * h[J[k]]; return out; } }

  class Eye {  // vision/stack.Stack (density 1) run as a mirror pair, as hopper/peer.EyeB
    constructor(e, N, AL) { this.e = e; this.N = N; this.AL = AL; this.W = new Sparse(e.W); this.h = [new Float64Array(e.n), new Float64Array(e.n)]; this.tmp = new Float64Array(e.n);
      this.mi = [...Array(N).keys()].map(i => (N - i) % N); }
    step(b) {
      const e = this.e, N = this.N, AL = this.AL, o2 = [new Float64Array(N), new Float64Array(N)];
      for (let r = 0; r < 2; r++) {
        const x = r === 0 ? b : this.mi.map(i => b[i]), h = this.h[r]; this.W.mul(h, this.tmp);
        globalThis.HyperBench?.eye(h,this.tmp,e);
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

  class Tape {   // library/twoway.Tape at density 1: one chain, two link sets (forward = the part, backward = G negated), the same state
    constructor(t) { this.s = t.fw; this.Wf = new Sparse(t.fw.W); this.Wb = new Sparse(t.Wb); this.h = new Float64Array(t.fw.n); this.tmp = new Float64Array(t.fw.n);
      this.S = Math.max(...t.fw.sl) + 1; this.ar = Array.from({length: this.S}, () => [0, 0]); }
    step(up, val) {   // up: forward tick (val in at the head) or backward tick (val in at the tail); fields are set BEFORE the step
      const s = this.s, h = this.h, S = this.S, F = up ? [[val, 0], this.ar[S - 2]] : [this.ar[1], [val, 0]];
      for (let k = 0; k < s.n; k++) if (s.isf[k]) { const f = F[s.fi[k]]; h[k] = f[0] * s.fc[k][0] + f[1] * s.fc[k][1]; }
      (up ? this.Wf : this.Wb).mul(h, this.tmp);
      for (let k = 0; k < s.n; k++) {
        if (s.isf[k]) { const f = F[s.fi[k]]; h[k] = f[0] * s.fc[k][0] + f[1] * s.fc[k][1]; }
        else h[k] = (1 - AL0) * h[k] + AL0 * Math.tanh(s.A[k] * h[k] + this.tmp[k] + s.base[k]);
      }
      const ar = Array.from({length: S}, () => [0, 0]); for (let k = 0; k < s.n; k++) { ar[s.sl[k]][0] += h[k] * s.rd[k][0]; ar[s.sl[k]][1] += h[k] * s.rd[k][1]; } this.ar = ar;
    }
  }
  let AL0 = 0.5;

  class Counter {   // decide/integrator.Counter: a thermometer code in the two-way chain; level = mean arrow x rescaled 0..1
    constructor(t, start, FULL) { this.tp = new Tape(t); this.FULL = FULL; const ns = this.tp.S - 2;
      for (let i = 0; i < ns + 2; i++) this.tp.step(false, -FULL);
      this.lo = this.mean(); for (let i = 0; i < ns + 2; i++) this.tp.step(true, FULL);    // power-on calibration probe: read empty and full
      this.hi = this.mean(); for (let i = 0; i < ns + 2; i++) this.tp.step(false, -FULL);
      for (let i = 0; i < Math.round(start * ns); i++) this.tp.step(true, FULL); }
    tick(up) { this.tp.step(up, up ? this.FULL : -this.FULL); }
    mean() { const S = this.tp.S; let x = 0; for (let i = 1; i < S - 1; i++) x += this.tp.ar[i][0]; return x / (S - 2); }
    level() { return clip((this.mean() - this.lo) / (this.hi - this.lo), 0, 1); }
  }

  class Drives {   // decide/integrator.Drives: hunger from a clock (up) and meals (down), fatigue from effort (up) and stillness (down)
    constructor(t, C) { this.C = C; this.ns = t.ns; this.hc = new Counter(t, 0.3, t.FULL); this.fc = new Counter(t, 0.2, t.FULL); this.qh = 0; this.qf = 0; }
    spike(c, q) { if (q >= 0.5) { c.tick(true); return q - 1; } if (q <= -0.5) { c.tick(false); return q + 1; } return q; }   // rounding
    step(o) {   // o: {speed (v / VMAX), ate (foods eaten last tick), alive}
      const C = this.C, n = this.ns, dt = C.DT, al = o.alive !== false, v = o.speed;
      this.qh += (al ? n * dt / C.STARVE : 0) - n * C.EAT_E * (o.ate || 0);
      const w = o.drive ?? v;   // the drive copy when the body sends one (hills: effort into fatigue, log 2026-12-09); else the speed sense
      this.qf += (al ? n * dt * C.TIRE * w * w : 0) - (al && v < C.STILL ? n * dt * C.REST_F : 0);
      this.qh = this.spike(this.hc, this.qh); this.qf = this.spike(this.fc, this.qf); return [this.hc.level(), this.fc.level()];
    }
  }

  class Dial {   // decide/dial.Chooser: the two-way relay closed into a ring; its head (a half-ring domain) is pulled by the urges
    constructor(d, rate) {
      this.s = d.fw; this.Wf = new Sparse(d.fw.W); this.Wb = new Sparse(d.Wb); this.n = d.n; this.rate = rate; this.q = 0; this.tmp = new Float64Array(d.fw.n);
      const s = this.s; this.h = new Float64Array(s.n);
      for (let k = 0; k < s.n; k++) { const a = 2 * Math.PI * s.sl[k] / this.n, th = Math.atan2(s.rd[k][1], s.rd[k][0]); this.h[k] = (Math.cos(a) > 1e-6 ? 0.8 : -0.8) * Math.cos(th); }
      this.ar = this.arrows(); this.phi = [0, 2 * Math.PI / 3, 4 * Math.PI / 3];
    }
    arrows() { const s = this.s, ar = Array.from({length: this.n}, () => [0, 0]); for (let k = 0; k < s.n; k++) { ar[s.sl[k]][0] += this.h[k] * s.rd[k][0]; ar[s.sl[k]][1] += this.h[k] * s.rd[k][1]; } return ar; }
    turn(up) { const s = this.s, h = this.h; (up ? this.Wf : this.Wb).mul(h, this.tmp);
      for (let k = 0; k < s.n; k++) h[k] = (1 - AL0) * h[k] + AL0 * Math.tanh(s.A[k] * h[k] + this.tmp[k] + s.base[k]); this.ar = this.arrows(); }
    vec() { let x = 0, y = 0; for (let i = 0; i < this.n; i++) { const a = 2 * Math.PI * i / this.n; x += this.ar[i][0] * Math.cos(a); y += this.ar[i][0] * Math.sin(a); } const k = Math.PI / this.n; return [x * k, y * k]; }
    step(u) {   // u: urges [forage, flee, rest] -> [g_flee, g_rest, head angle]
      let Ux = 0, Uy = 0; for (let i = 0; i < 3; i++) { Ux += u[i] * Math.cos(this.phi[i]); Uy += u[i] * Math.sin(this.phi[i]); }
      const v = this.vec(), L = Math.max(Math.hypot(v[0], v[1]), 1e-6), torque = (v[0] * Uy - v[1] * Ux) / L;
      this.q += this.rate * torque; let d = this.q >= 0.5 ? 1 : this.q <= -0.5 ? -1 : 0; this.own = d;
      if (this.force !== undefined) { d = this.force; this.force = undefined; }          // the parity test can force Python's tick (a threshold)
      this.q = clip(this.q - d, -1, 1);
      if (d) this.turn(d > 0);
      const w = this.vec(), a = Math.atan2(w[1], w[0]);
      return [clip(Math.cos(a - this.phi[1]), 0, 1), clip(Math.cos(a - this.phi[2]), 0, 1), a];
    }
  }

  const sig = x => 1 / (1 + Math.exp(-x)), clip = (x, a, b) => Math.max(a, Math.min(b, x));
  function teacher(h, f, fear, held) {   // the hand selector (scaffold teacher), as decide/choose.py
    return [sig(12 * (fear - 0.2 - 0.35 * h)), sig(10 * (f + 0.5 * held - 1.0 * h - 2.0 * fear - 0.4))];
  }

  class Brain {
    /* arm: 'blend' (today's board: arrows summed, full speed), 'hand' (hand selector), 'trained' (the two trained gate cells),
       'dial' (the choice dial: a head on a two-way ring pulled by the urges; decide/dial.py)
       latch: 'hand' (the scaffold), 'bit' (the memory thread's trained ring bit, hand set/reset comparators) or 'cmp' (the ring bit
       written by two copies of a trained compare part: no hand rule left in the latch but its 3-tick power-on reset) */
    constructor(P, seed, arm, latch, drives) {
      const C = P.consts, S = P.seeds[seed]; this.C = C; this.arm = arm; this.latchKind = latch; this.AL = C.ALPHA; AL0 = C.ALPHA;
      this.dr = drives === 'chain' ? new Drives(P.tape, C) : null;   // drives: 'body' (scaffolds) or 'chain' (the two-way chain integrators)
      this.ef = new Eye(S.eye, C.N, C.ALPHA); this.ed = new Eye(S.eye, C.N, C.ALPHA); this.off = [0, 0];
      { const e = new Eye(S.eye, C.N, C.ALPHA), b = new Array(C.N).fill(0.05); let a; for (let t = 0; t < 40; t++) a = e.step(b); this.off = [a[0] * C.GEYE, a[1] * C.GEYE]; }  // calibration probe
      this.hold = new Strip(S.hold, C.ALPHA, true);
      this.gates = arm === 'trained' ? [new Strip(S.gates.flee, C.ALPHA, false), new Strip(S.gates.rest, C.ALPHA, false)] : null;
      this.dial = arm === 'dial' ? new Dial(S.dial, P.dialRate) : null; this.urge = arm === 'dial' ? S.dial.urge : null; this.head = 0;
      // The selected fatigue part stays fixed while eye and dial seeds vary.
      this.feedback = latch === 'feedback' ? new Strip(P.seeds[2].cmp, C.ALPHA, false) : null;
      this.bit = latch === 'bit' || latch.startsWith('cmp') ? new Strip(P.bit, C.ALPHA, true) : null; this.bt = 0; this.held = 0;
      // latch 'cmp': the bit's set/reset writes come from two copies of one trained compare part (library/compare_school.py)
      this.cmp = latch.startsWith('cmp') ? [new Strip(S.cmp, C.ALPHA, false), new Strip(S.cmp, C.ALPHA, false)] : null;
      this.vf = [0, 0]; this.vd = [0, 0]; this.fear = 0; this.g = [0, 0]; this.last = {};
    }
    latch(f) {
      const C = this.C;
      if (this.latchKind === 'feedback') {
        const cell = this.feedback, gain = cell.s.gain;
        const level = Math.fround(f);
        const ref = Math.fround(rest.on + (rest.off - rest.on) * this.held);
        const compare = (a,b) => {
          const fields = [[gain*a,0], [gain*b,0]];
          cell.h[0].fill(0);
          cell.step(fields);
          return cell.step(fields)[0][0];
        };
        this.bt++;
        this.held = clip(this.held + rest.gain * (compare(level,ref)-compare(ref,level)), 0, 1);
        return this.held;
      }
      if (this.latchKind === 'hand') { this.held = f > C.LATCH_ON ? 1 : f < C.LATCH_OFF ? 0 : this.held; return this.held; }
      let c;
      if (this.cmp) {   // c = (s(f, on) + s(f, off)) / 2, s = sign(a - b) from the compare part (one tick late); as Python, the copies start after the power-on reset
        if (this.bt < 3) c = -1;
        else { const g = this.cmp[0].s.gain; c = 0.5 * (this.cmp[0].step([[g * f, 0], [g * C.LATCH_ON, 0]])[0][0] + this.cmp[1].step([[g * f, 0], [g * C.LATCH_OFF, 0]])[0][0]); }
      } else c = this.bt < 3 ? -1 : f > C.LATCH_ON ? 1 : f < C.LATCH_OFF ? -1 : 0;
      this.bt++;
      const out = this.held, a = this.bit.step([[c, 0]], [1, 2, 3, 4]); const x = (a[0][0] + a[1][0] + a[2][0] + a[3][0]) / 4;
      this.held = clip((x / 0.8 + 1) / 2, 0, 1); return out;     // one tick late (the port)
    }
    step(o) {   // o: {fe: food ring [N], se: spider ring [N], hunger, fatigue, speed, ate, alive} -> {arrow, speed}
      const C = this.C, vf = this.vf, vd = this.vd, vF = [vf[0] + C.EXPLORE, vf[1]], vX = [-vd[0], -vd[1]];
      let hunger = o.hunger, fatigue = o.fatigue; if (this.dr) [hunger, fatigue] = this.dr.step(o);
      const held = this.latch(fatigue), fear = this.fear; let arrow, speed, gf = NaN, gr = NaN;
      if (this.arm === 'blend') { arrow = [vF[0] + vX[0], vF[1] + vX[1]]; speed = 1; }
      else {
        if (this.arm === 'hand') [gf, gr] = teacher(hunger, fatigue, fear, held);
        else if (this.arm === 'dial') { const k = this.urge, u = [k[0] + k[1] * hunger, k[2] * fear, k[3] * fatigue + k[4] * held - k[5] * hunger].map(x => Math.max(0, x)); [gf, gr, this.head] = this.dial.step(u); }
        else { [gf, gr] = this.g; const F = [[hunger, fatigue], [fear, held]]; this.g = [this.gates[0].step(F)[0][0], this.gates[1].step(F)[0][0]]; }
        const k = clip(gf, 0, 1); arrow = [vF[0] + k * (vX[0] - vF[0]), vF[1] + k * (vX[1] - vF[1])]; speed = 1 - clip(gr, 0, 1);
      }
      const a = this.ef.step(o.fe), d = this.ed.step(o.se);
      this.vf = [a[0] * C.GEYE - this.off[0], a[1] * C.GEYE - this.off[1]]; this.vd = [d[0] * C.GEYE - this.off[0], d[1] * C.GEYE - this.off[1]];
      const strength = clip(Math.hypot(this.vd[0], this.vd[1]), 0, 1.5);
      this.fear = clip(this.hold.step([[strength, 0]])[0][0], 0, 1.5);
      this.last = {gf, gr, fear: this.fear, held, hunger, fatigue, head: this.head, vf: this.vf, vd: this.vd, arrow, speed}; return {arrow, speed};
    }
  }
  const api = {Brain, Eye, Strip, Tape, Counter, Drives, Dial, teacher};
  if (typeof module !== 'undefined') module.exports = api; else root.DecideBrain = api;
})(typeof window !== 'undefined' ? window : globalThis);
