// The chorus volume in the browser: same step as volumes/chorus.py, replayed against it by
// volumes/check_chorus.mjs. x' = tanh(g * mean-over-neighbours(w x) + bias + A b v + noise).
export const QUIET = .15, LOUD = 1.5, SWITCH = 1500;

export function modulation(board, arm, t, hist, out) {
  const n = board.n, m = board.periods.length, norm = Math.sqrt(m / 2), xyz = board.xyz;
  const per = arm === 'moving_comm' ? board.comm_periods : board.periods;
  if (arm === 'time') {
    let s = 0; for (let k = 0; k < m; k++) s += Math.cos(2 * Math.PI * t / per[k] + board.phases[k]);
    out.fill(s / norm); return out;
  }
  for (let i = 0; i < n; i++) {
    const j = arm === 'shuffled' ? board.shuffle[i] : i;
    const x = xyz[3 * j], y = xyz[3 * j + 1], z = xyz[3 * j + 2];
    let s = 0;
    for (let k = 0; k < m; k++) {
      const kr = board.waves[3 * k] * x + board.waves[3 * k + 1] * y + board.waves[3 * k + 2] * z;
      if (arm === 'space') s += Math.cos(kr + board.phases[k]);
      else if (arm === 'moving' || arm === 'moving_comm' || arm === 'shuffled') s += Math.cos(kr - 2 * Math.PI * t / per[k] + board.phases[k]);
      else if (arm === 'incoherent') s += Math.cos(2 * Math.PI * t / per[k] + board.unit_phases[m * i + k]);
      else if (arm === 'walsh') {
        let chi = 1; for (const q of board.parities[k]) chi *= hist[hist.length - q];
        s += chi * Math.cos(kr + board.walsh_space[k]);
      }
    }
    out[i] = s / norm;
  }
  return out;
}

export function volume(board, arm, centre, spread, rate = 0, y0 = null) {
  const n = board.n, K = board.k;
  const st = {
    t: 0, x: new Float64Array(n), y: new Float64Array(n), g: new Float64Array(n).fill(centre),
    logg: new Float64Array(n).fill(Math.log(centre)), mod: new Float64Array(n), pre: new Float64Array(n),
    eff: new Float64Array(n), hist: [1, -1, 1, 1, -1, -1, 1, -1], lyap: 0, edge: 0, arm, centre, spread, rate,
  };
  const d0 = 1e-7 * Math.sqrt(n);
  for (let i = 0; i < n; i++) st.y[i] = y0 ? y0[i] : (i % 2 ? 1 : -1) * 1e-7;
  st.step = (bit, loud, noise, gaussMod) => {
    const { x, y, g } = st;   // st.hist holds the previous eight bits, newest last
    if (arm === 'fixed' || arm.startsWith('homeo')) for (let i = 0; i < n; i++) g[i] = Math.exp(st.logg[i]);
    else if (arm === 'noise') for (let i = 0; i < n; i++) g[i] = Math.exp(Math.log(centre) + spread * gaussMod(i));
    else { modulation(board, arm, st.t, st.hist, st.mod); for (let i = 0; i < n; i++) g[i] = Math.exp(Math.log(centre) + spread * st.mod[i]); }
    const nx = new Float64Array(n), ny = new Float64Array(n);
    let dd = 0, inband = 0;
    for (let i = 0; i < n; i++) {
      let sx = 0, sy = 0;
      for (let a = 0; a < K; a++) { const j = board.idx[K * i + a], w = board.w[K * i + a]; sx += w * x[j]; sy += w * y[j]; }
      const drive = board.bias[i] + loud * bit * board.inp[i] + noise(i);
      nx[i] = Math.tanh(g[i] * sx + drive); ny[i] = Math.tanh(g[i] * sy + drive);
      dd += (ny[i] - nx[i]) ** 2;
      const e = st.eff[i] = g[i] * (1 - nx[i] * nx[i]);
      if (Math.abs(e - 1) < .1) inband++;
      if (rate) st.logg[i] = Math.min(st.logg[i] + rate * (1 - e), Math.log(4));
    }
    let d = Math.sqrt(dd);
    if (d === 0) d = d0;
    st.lyap = Math.log(d / d0);
    for (let i = 0; i < n; i++) ny[i] = nx[i] + (ny[i] - nx[i]) * (d0 / d);
    st.x = nx; st.y = ny; st.edge = inband / n; st.t++;
    st.hist.push(bit); if (st.hist.length > 8) st.hist.shift();
    return st;
  };
  return st;
}

// The gain field at any place (for drawing a slice); null where the arm has no spatial field.
export function fieldAt(board, arm, t, hist, x, y, z) {
  const m = board.periods.length, norm = Math.sqrt(m / 2);
  const per = arm === 'moving_comm' ? board.comm_periods : board.periods;
  let s = 0;
  for (let k = 0; k < m; k++) {
    const kr = board.waves[3 * k] * x + board.waves[3 * k + 1] * y + board.waves[3 * k + 2] * z;
    if (arm === 'space') s += Math.cos(kr + board.phases[k]);
    else if (arm === 'moving' || arm === 'moving_comm') s += Math.cos(kr - 2 * Math.PI * t / per[k] + board.phases[k]);
    else if (arm === 'time') s += Math.cos(2 * Math.PI * t / per[k] + board.phases[k]);
    else if (arm === 'walsh') { let chi = 1; for (const q of board.parities[k]) chi *= hist[hist.length - q]; s += chi * Math.cos(kr + board.walsh_space[k]); }
    else return null;
  }
  return s / norm;
}
