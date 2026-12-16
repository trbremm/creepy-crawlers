// BOLT tap ear (sphero/tapear.py): the stationary accelerometer twin and the frozen field ear, for the browser.
// The twin here draws its own random worlds with the same recipe as Python; the ear's forward pass is replayed
// against Python by sphero/check-tapear.cjs. Nothing here drives a motor.
(function (root) {
  'use strict';
  const CLASSES = ['quiet', 'single', 'quick', 'spaced', 'step', 'hum'];
  const GOAL = {quiet: 'listen', single: 'listen', quick: 'follow', spaced: 'stop', step: 'listen', hum: 'listen'};
  const EASY = {dt: .02, noise: .002, jitter: 0, drop: 0, drift: 0, tilt: 3, amp_lo: .3, amp_hi: 1.2, rock_tau: .08, rock: .03};
  const HARD = {dt: .10, noise: .004, jitter: .25, drop: .06, drift: .004, tilt: 25, amp_lo: .12, amp_hi: .6, rock_tau: .35, rock: .35};
  const DURATION = 4.2, GRID = .001, REFRACTORY = .12;

  function rng(seed) {
    let a = seed >>> 0;
    const next = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const r = {uniform: (lo = 0, hi = 1) => lo + (hi - lo) * next(),
      normal: (m = 0, s = 1) => m + s * Math.sqrt(-2 * Math.log(next() + 1e-12)) * Math.cos(2 * Math.PI * next())};
    return r;
  }
  const norm = v => Math.hypot(...v), unit = v => { const n = norm(v); return v.map(x => x / n); };

  function params(d, R) {
    const p = {};
    for (const k in EASY) p[k] = EASY[k] + d * (HARD[k] - EASY[k]);
    for (const k of ['noise', 'drift', 'tilt', 'amp_lo', 'amp_hi', 'rock_tau', 'rock']) p[k] *= Math.exp(R.normal(0, .1));
    p.dt *= Math.exp(R.uniform(-.05, .05));
    return p;
  }
  function rotation(R, tiltDeg) {
    const yaw = R.uniform(0, 2 * Math.PI), a = R.uniform(0, tiltDeg) * Math.PI / 180, ax = R.uniform(0, 2 * Math.PI);
    const k = [Math.cos(ax), Math.sin(ax), 0], s = Math.sin(a), c = 1 - Math.cos(a);
    const K = [[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]];
    const mul = (A, B) => A.map((row, i) => B[0].map((_, j) => row.reduce((acc, _, m) => acc + A[i][m] * B[m][j], 0)));
    const KK = mul(K, K);
    const Rm = [0, 1, 2].map(i => [0, 1, 2].map(j => (i === j ? 1 : 0) + s * K[i][j] + c * KK[i][j]));
    const Z = [[Math.cos(yaw), -Math.sin(yaw), 0], [Math.sin(yaw), Math.cos(yaw), 0], [0, 0, 1]];
    return mul(Rm, Z);
  }

  // One stationary recording in g, sensor frame, host times in seconds.
  function record(kind, d, seed, bench = null, onsets = null, gains = null) {
    const R = rng(seed), p = params(d, R), n = Math.round(DURATION / GRID);
    const world = Array.from({length: n}, () => [0, 0, 1]);
    const taps = [];
    if (onsets !== null) {
      if (kind !== 'phrase' || !Array.isArray(onsets) ||
          onsets.some((t,i) => !Number.isFinite(t) || t < 1 || t >= DURATION || (i && t <= onsets[i-1])))
        throw RangeError('Expected ordered phrase onsets after quiet calibration');
      taps.push(...onsets);
    }
    if (kind === 'single') taps.push(R.uniform(1.3, 2.6));
    if (kind === 'quick') { taps.push(R.uniform(1.3, 2.0)); taps.push(taps[0] + R.uniform(.22, .40)); }
    if (kind === 'spaced') { taps.push(R.uniform(1.3, 1.9)); taps.push(taps[0] + R.uniform(.72, 1.0)); }
    // Scale impacts after drawing their parameters so paired omissions keep
    // the same orientation, noise, sample times and other impacts.
    if(gains && (kind!=='phrase'||gains.length!==taps.length||
        gains.some(v=>!Number.isFinite(v)||v<0)))throw RangeError('Expected one gain per impact');
    const base = Math.exp(R.uniform(Math.log(p.amp_lo), Math.log(p.amp_hi)));
    taps.forEach((T, i) => {
      const A = base * (i ? Math.exp(R.uniform(Math.log(.6), Math.log(1.6))) : 1) * (gains?.[i]??1);
      const ring = unit([.3 * R.normal(), .3 * R.normal(), 1 + .3 * R.normal()]);
      const fr = R.uniform(25, 60), tr = R.uniform(.008, .03);
      const ang = R.uniform(0, 2 * Math.PI), rock = [Math.cos(ang), Math.sin(ang), 0];
      const fk = R.uniform(2.5, 6), tk = p.rock_tau * Math.exp(R.normal(0, .15)), Ak = A * p.rock * R.uniform(.5, 1.5);
      for (let i0 = Math.ceil(T / GRID); i0 < n; i0++) {
        const s = i0 * GRID - T, er = A * Math.exp(-s / tr) * Math.sin(2 * Math.PI * fr * s), ek = Ak * Math.exp(-s / tk) * Math.sin(2 * Math.PI * fk * s);
        for (let j = 0; j < 3; j++) world[i0][j] += bench
          ? bench.motion(j, s, A, er, ek)
          : er * ring[j] + ek * rock[j];
      }
    });
    if (kind === 'step') {
      const T = R.uniform(1.3, 2.4), dur = R.uniform(.2, .6), ang = R.uniform(2, 8) * Math.PI / 180, az = R.uniform(0, 2 * Math.PI);
      for (let i = 0; i < n; i++) {
        let x = Math.min(1, Math.max(0, (i * GRID - T) / dur)); x = x * x * (3 - 2 * x);
        world[i][0] += Math.sin(ang) * Math.cos(az) * x; world[i][1] += Math.sin(ang) * Math.sin(az) * x; world[i][2] -= (1 - Math.cos(ang)) * x;
      }
    }
    if (kind === 'hum') {
      const T = R.uniform(1.4, 2.0), dur = R.uniform(1.5, 2.2), f = R.uniform(8, 12), A = R.uniform(3, 8) * p.noise;
      const dir = unit([R.normal(), R.normal(), R.normal()]);
      for (let i = 0; i < n; i++) {
        const t = i * GRID, env = Math.min(1, Math.max(0, Math.min(t - T, T + dur - t) / .1)), v = A * env * Math.sin(2 * Math.PI * f * t);
        for (let j = 0; j < 3; j++) world[i][j] += v * dir[j];
      }
    }
    const M = rotation(R, p.tilt);
    if (bench) {
      // Fixed level sensor. Draw rotation first to preserve matched noise.
      M.splice(0, 3, [1,0,0], [0,1,0], [0,0,1]);
      p.dt = bench.interval;
    }
    const tau = p.dt / 3, alpha = GRID / (tau + GRID);
    const y = [0, 1, 2].map(j => world[0].reduce((acc, w, m) => acc + w * M[m][j], 0));
    const filt = new Array(n);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < 3; j++) y[j] += alpha * (world[i][0] * M[0][j] + world[i][1] * M[1][j] + world[i][2] * M[2][j] - y[j]);
      filt[i] = y.slice();
    }
    const slope = [0, 1, 2].map(() => R.normal(0, p.drift) / DURATION), swayA = p.drift * R.uniform(.3, 1), swayF = R.uniform(.3, 1);
    const swayP = [0, 1, 2].map(() => R.uniform(0, 6.3));
    const rows = []; let last = -Infinity, k = 0;
    for (let tt = R.uniform(0, p.dt); tt < DURATION; tt += p.dt, k++) {
      const a = filt[Math.min(Math.floor(tt / GRID), n - 1)].map((v, j) => v + slope[j] * tt + swayA * Math.sin(2 * Math.PI * swayF * tt + swayP[j]) + R.normal(0, p.noise));
      let host = tt + Math.abs(R.normal(0, p.jitter * p.dt)); host = Math.max(host, last + .1 * p.dt); last = host;
      if (k >= 3 && R.uniform() < p.drop) continue;
      rows.push({t: host, true_t: tt, x: a[0], y: a[1], z: a[2]});
    }
    return {kind, goal: GOAL[kind], d, params: p, taps:gains?taps.filter((_,i)=>gains[i]>0):taps, rows};
  }

  const median = xs => { const s = xs.slice().sort((a, b) => a - b); return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
  // Deviation from the quiet-second median in units of the ball's own quiet noise (as numpy median).
  function ownUnits(rows) {
    const t0 = rows[0].t, quiet = rows.filter(r => r.t - t0 < 1);
    const m = ['x', 'y', 'z'].map(k => median(quiet.map(r => r[k])));
    const dev = rows.map(r => [r.x - m[0], r.y - m[1], r.z - m[2]]);
    const s = Math.max(1e-4, median(dev.slice(0, quiet.length).map(norm)));
    const dt = rows.map((r, i) => i ? r.t - rows[i - 1].t : rows[1].t - rows[0].t);
    return {x: dev.map(v => v.map(c => c / s)), dt, unit: s, quietCount: quiet.length};
  }

  function sphere(n, seed, jitter = .05) {
    const R = rng(seed), q = [], v = [];
    // random rotation from three normal vectors (Gram-Schmidt)
    for (let i = 0; i < 3; i++) {
      let w = [R.normal(), R.normal(), R.normal()];
      for (const u of q) { const d = w[0] * u[0] + w[1] * u[1] + w[2] * u[2]; w = w.map((c, j) => c - d * u[j]); }
      q.push(unit(w));
    }
    for (let i = 0; i < n; i++) {
      const z = 1 - 2 * (i + .5) / n, r = Math.sqrt(1 - z * z), ph = Math.PI * (1 + Math.sqrt(5)) * (i + .5);
      const p = [r * Math.cos(ph), r * Math.sin(ph), z];
      let w = [0, 1, 2].map(j => p[0] * q[0][j] + p[1] * q[1][j] + p[2] * q[2][j]);
      if (n !== 16) w = w.map(c => c + R.normal(0, jitter));
      v.push(unit(w));
    }
    return v;
  }

  // Frozen field ear: one GRU rule per direction, neighbours averaged, readout averaged. Returns p(tap just arrived) per sample.
  function stream(W, dirs, material = null) {
    const H = W.H, N = dirs.length, I = W.wih[0].length;   // I > 3 + H: an ear schooled with the efference copy
    const K = dirs.map(a => { const row = dirs.map(b => Math.exp((a[0] * b[0] + a[1] * b[1] + a[2] * b[2] - 1) / .3)); const s = row.reduce((p, c) => p + c, 0); return row.map(c => c / s); });
    let h = Array.from({length: N}, () => new Float64Array(H));
    const sig = v => 1 / (1 + Math.exp(-v));
    return (sample, interval, observe, cmd = 0) => {
      const drive = material?.(h,dirs);
      const next = [];
      let read = 0;
      for (let i = 0; i < N; i++) {
        const inp = new Float64Array(I);
        const u = Math.asinh((sample[0] * dirs[i][0] + sample[1] * dirs[i][1] + sample[2] * dirs[i][2]) / 2);
        inp[0] = u; inp[1] = Math.abs(u); inp[2] = interval / .1;
        if (I > 3 + H && W.arm !== 'nocopy') { inp[3 + H] = cmd * dirs[i][0]; inp[4 + H] = cmd; }   // the command as an arrow along the nose (sensor x); a control ear schooled without it never gets it
        if (I > 5 + H) { inp[5 + H] = dirs[i][0]; inp[6 + H] = Math.abs(dirs[i][0]); }   // where the point sits: its nose component
        for (let j = 0; j < N; j++) { const w = K[i][j]; if (w > 1e-12) for (let c = 0; c < H; c++) inp[3 + c] += w * h[j][c]; }
        const gi = new Float64Array(3 * H), gh = new Float64Array(3 * H);
        for (let r = 0; r < 3 * H; r++) {
          let a = W.bih[r], b = W.bhh[r];
          const wi = W.wih[r], wh = W.whh[r];
          for (let c = 0; c < I; c++) a += wi[c] * inp[c];
          for (let c = 0; c < H; c++) b += wh[c] * h[i][c];
          gi[r] = a; gh[r] = b;
        }
        const hn = new Float64Array(H);
        for (let c = 0; c < H; c++) {
          const rg = sig(gi[c] + gh[c]), zg = sig(gi[H + c] + gh[H + c]), ng = Math.tanh(gi[2 * H + c] + rg * gh[2 * H + c] + (drive ? drive[c][i] : 0));
          hn[c] = (1 - zg) * ng + zg * h[i][c];
          read += W.wout[c] * hn[c] / N;
        }
        next.push(hn);
      }
      h = next;
      if (observe) observe(h);
      return sig(read + W.bout);
    };
  }

  function hear(W, x, dt, dirs, observe = null, material = null) {
    const step = stream(W, dirs, material);
    return x.map((row,k) => step(row, dt[k], observe && (h => observe(k,h))));
  }

  function pulses(times, p, thr = .5) {
    const out = []; let last = -1e9, above = false;
    times.forEach((t, k) => { if (p[k] > thr && !above && t - last >= REFRACTORY) { out.push(t); last = t; } above = p[k] > thr; });
    return out;
  }
  function rhythm(ps) {
    let goal = 'listen', prev = null;
    for (const p of ps) {
      const gap = prev === null ? Infinity : p - prev;
      const cmd = gap >= .18 - 1e-9 && gap <= .46 + 1e-9 ? 'follow' : gap >= .65 - 1e-9 && gap <= 1.1 + 1e-9 ? 'stop' : null;
      if (cmd) { goal = cmd; prev = null; } else prev = p;
    }
    return goal;
  }
  function listen(W, rows, points = 16, seed = 716, material = null) {
    const {x, dt, unit} = ownUnits(rows);
    const p = hear(W, x, dt, sphere(points, seed), null, material);
    const ps = pulses(rows.map(r => r.t), p);
    return {p, pulses: ps, goal: rhythm(ps), unit, magnitude: x.map(norm)};
  }

  const api = {CLASSES, GOAL, EASY, HARD, REFRACTORY, params, rotation, record, ownUnits, sphere, stream, hear, pulses, rhythm, listen, rng};
  if (typeof module !== 'undefined') module.exports = api; else root.TapEar = api;
})(globalThis);
