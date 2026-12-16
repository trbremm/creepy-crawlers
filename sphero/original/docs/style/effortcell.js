/* The shelf effort cell in the browser (biped/effort_cell.py; log 2026-12-09 effort). A trained field part, baked at 1x
   (docs/style/effortcell_parts.js from biped/export_effort_js.py), run as the plain strip [F, P, P]: a slow unit-gain low-pass
   y <- .94 y + .06 u of its input, read as arrow x of slice 1 and scaled by its calibration probe. One EffortCell per body.
   Works in pages and in node (docs/style/effortcell_test.js checks it against Python). */
(function (root) {
  const PARTS = root.EFFORT_PARTS || (typeof require !== 'undefined' ? require('./effortcell_parts.js') : null);
  class EffortCell {
    constructor(seed = 1) {
      const P = PARTS[seed], s = P.strip; this.s = s; this.AL = PARTS.ALPHA; this.scale = P.scale; this.n = s.n;
      this.I = Int32Array.from(s.W.i); this.J = Int32Array.from(s.W.j); this.w = Float64Array.from(s.W.w);
      this.h = new Float64Array(s.n); this.tmp = new Float64Array(s.n); this.y = 0; this.E = 0;
    }
    step(u) {   // u in -.5..+.5 -> E (the probe-scaled low-pass)
      const s = this.s, h = this.h, t = this.tmp, AL = this.AL; t.fill(0);
      for (let k = 0; k < this.w.length; k++) t[this.I[k]] += this.w[k] * h[this.J[k]];
      for (let k = 0; k < s.n; k++) {
        if (s.isf[k]) h[k] = u * s.fc[k][0];
        else h[k] = (1 - AL) * h[k] + AL * Math.tanh(s.A[k] * h[k] + t[k] + s.base[k]);
      }
      let x = 0; for (let k = 0; k < s.n; k++) if (s.sl[k] === 1) x += h[k] * s.rd[k][0];
      this.y = x; this.E = this.scale * x; return this.E;
    }
  }
  const api = { EffortCell };
  if (typeof module !== 'undefined') module.exports = api; else root.EffortCell = EffortCell;
})(typeof window !== 'undefined' ? window : globalThis);
