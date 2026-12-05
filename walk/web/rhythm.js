// Rhythm ears (laptop rhythm.py, tape lobe, seed 1; 178 numbers). One copy per ear: a delay line of 64 cells (cell i = this ear's raw
// loudness i steps ago, 0.02 s per step: 1.28 s, two mate periods); every cell runs the SAME rule (8 tanh units -> 2) on
// [now, i steps ago, now x i steps ago] into a leaky accumulator; the gate (0..1) reads all cells. The ear passes gate x loudness on.
const RHY = (function () {
  const LB = 64, D = 2, H = 8; let W = null, lam = 0;
  function load(w) { W = w; lam = 1 / (1 + Math.exp(-W.lk)); }
  function state() { return { hist: new Float64Array(LB), acc: new Float64Array(LB * D), g: 1 }; }
  function step(s, x) {
    s.hist.copyWithin(1, 0, LB - 1); s.hist[0] = x; const { W1, b1, W2, ro, rb } = W; let z = rb;
    for (let i = 0; i < LB; i++) { const h = s.hist[i], f2 = x * h; let c0 = 0, c1 = 0;
      for (let j = 0; j < H; j++) { const u = Math.tanh(b1[j] + x * W1[0][j] + h * W1[1][j] + f2 * W1[2][j]); c0 += u * W2[j][0]; c1 += u * W2[j][1]; }
      const o = i * D; s.acc[o] = lam * s.acc[o] + (1 - lam) * c0; s.acc[o + 1] = lam * s.acc[o + 1] + (1 - lam) * c1; z += s.acc[o] * ro[i][0] + s.acc[o + 1] * ro[i][1]; }
    s.g = 1 / (1 + Math.exp(-z)); return s.g * x;
  }
  return { load, state, step };
})();
if (typeof module !== 'undefined') module.exports = RHY;
