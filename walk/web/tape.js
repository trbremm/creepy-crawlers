// "What did I cause?": the tape volume from the cognition school (cog/tape.py, v4 leaky, seed 1; 237 numbers, one rule shared by all
// 64 cells). The belt holds my own taps: cell i = did I tap i ticks ago (a tick = 0.1 s here). Each thing I watch gets its own 64 cells;
// every cell runs the same rule on [tap at my place on the belt, did this thing hop now, my 4 numbers] and keeps a leaky running state.
// The thing's score = soft maximum over its cells. Trained only on delays of 2-8 ticks; tested 95-100% on 12-60.
const TAPE = (function () {
  const N = 64, D = 4, Hh = 12;
  let W = null;
  function load(w) { W = w; }
  function cells() { return new Float64Array(N * D); }
  function step(st, belt, hop) {     // belt: Float64Array(N) (index 0 = now); st updated in place
    const { W1, b1, W2, b2 } = W, h = new Float64Array(Hh);
    for (let i = 0; i < N; i++) {
      const o = i * D, x0 = belt[i], s0 = st[o], s1 = st[o + 1], s2 = st[o + 2], s3 = st[o + 3];
      for (let j = 0; j < Hh; j++) h[j] = Math.tanh(b1[j] + x0 * W1[0][j] + hop * W1[1][j] + s0 * W1[2][j] + s1 * W1[3][j] + s2 * W1[4][j] + s3 * W1[5][j]);
      for (let d = 0; d < D; d++) { let u = b2[d]; for (let j = 0; j < Hh; j++) u += h[j] * W2[j][d]; st[o + d] = 0.98 * st[o + d] + 0.02 * u; }
    }
  }
  function readout(st, out) { const { ro, rb } = W; let m = -Infinity; for (let i = 0; i < N; i++) { const o = i * D; const r = rb + st[o] * ro[0] + st[o + 1] * ro[1] + st[o + 2] * ro[2] + st[o + 3] * ro[3]; if (out) out[i] = r; if (r > m) m = r; }
    let s = 0; for (let i = 0; i < N; i++) { const o = i * D; s += Math.exp(rb + st[o] * ro[0] + st[o + 1] * ro[1] + st[o + 2] * ro[2] + st[o + 3] * ro[3] - m); } return m + Math.log(s); }
  return { N, load, cells, step, readout };
})();
if (typeof module !== 'undefined') module.exports = TAPE;
