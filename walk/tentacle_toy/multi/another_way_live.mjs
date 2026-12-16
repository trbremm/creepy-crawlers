/** Frozen number-to-angle field and twist, exported by another_way_live.py. */
export function makeReaction(a) {
  let state = new Float64Array(a.A.length), history = 0, prev = null, previousWant = 0;
  return {
    step(distance, scale, want = 1) {
      const delta = prev === null ? 0 : prev - distance;
      prev = distance;
      history = .9 * history + .1 * Math.max(0, Math.min(1, 1 - Math.max(delta, 0) / scale));
      const next = new Float64Array(state.length);
      for (let i = 0; i < state.length; i++) {
        if (a.isf[i]) next[i] = history * a.fw[i];
        else {
          let sum = 0;
          for (let j = 0; j < state.length; j++) sum += a.W[i][j] * state[j];
          next[i] = (1 - a.alpha) * state[i] + a.alpha * Math.tanh(a.A[i] * state[i] + sum + a.base[i]);
        }
      }
      state = next;
      let x = 0, y = 0;
      for (let i = 0; i < state.length; i++) if (a.sl[i] === 1) {
        x += state[i] * a.rd[i][0]; y += state[i] * a.rd[i][1];
      }
      const output = previousWant * x / Math.max(Math.hypot(x, y), 1e-8);
      previousWant = want;
      return {urge:output, evidence:history};
    },
  };
}
