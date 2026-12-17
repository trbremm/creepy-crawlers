// A volume laid out along a time axis, in the browser: the same step as volumes/chorus_arrow.py,
// replayed against it by volumes/check_arrow.mjs.
// x' = tanh(gain * mean-over-neighbours(w x) + bias + loudness * bit * inp + noise),
// with the links kept only inside a slice and forward between neighbouring slices, and the
// drive entering the first slice alone.

export function slicesOf(board, S) {
  const n = board.n, order = [...Array(n).keys()].sort((i, j) => board.xyz[3 * i] - board.xyz[3 * j]);
  const s = new Int32Array(n), per = Math.floor(n / S), extra = n % S;
  let at = 0;
  for (let k = 0; k < S; k++) {
    const size = per + (k < extra ? 1 : 0);
    for (let m = 0; m < size; m++) s[order[at + m]] = k;
    at += size;
  }
  return s;
}

export function volume(board, S, arm, gain, y0) {
  const n = board.n, k = board.k, idx = board.idx, w0 = board.w;
  const s = slicesOf(board, S);
  const w = Float64Array.from(w0);
  for (let i = 0; i < n; i++) {
    for (let c = 0; c < k; c++) {
      const j = idx[k * i + c], keep = s[j] === s[i] || s[j] === s[i] - 1
        || (arm === 'loop' && s[j] === s[i] + 1);
      if (!keep) w[k * i + c] = 0;
    }
  }
  // the drive enters the first slice alone, unless every slice is fed
  const mask = new Float64Array(n);
  for (let i = 0; i < n; i++) mask[i] = (arm === 'wide' || s[i] === 0) ? 1 : 0;
  let sum = 0, cnt = 0;
  for (let i = 0; i < n; i++) if (mask[i]) { sum += board.inp[i]; cnt++; }
  const mean = sum / cnt;
  let sq = 0;
  for (let i = 0; i < n; i++) if (mask[i]) sq += (board.inp[i] - mean) ** 2;
  const sd = Math.sqrt(sq / cnt) || 1;
  const inp = new Float64Array(n);
  for (let i = 0; i < n; i++) inp[i] = mask[i] * board.inp[i] / sd;

  const x = y0 ? Float64Array.from(y0) : new Float64Array(n);
  return {
    n, S, slice: s, x, inp, t: 0,
    step(bit, loudness, noise) {
      const next = new Float64Array(n);
      for (let i = 0; i < n; i++) {
        let acc = 0;
        for (let c = 0; c < k; c++) acc += w[k * i + c] * x[idx[k * i + c]];
        next[i] = Math.tanh(gain * acc + board.bias[i] + loudness * bit * inp[i] + noise());
      }
      x.set(next);
      this.t++;
    },
  };
}
