// Sense lab: a JS port of the laptop's forage.py dot world (same constants), with switchable senses and a vibration sense.
'use strict';
const DT = 0.02, RB = 1.0, TAU = 0.3, R_WORLD = 45, SEE = 15, EAT = 1.5, VT = 3.5, FIELD = 38;
const CMD = [0, 0.1, 0.25, 0.5, 0.75, 1.0], YAW = [0, 0.11, 0.43, 1.32, 1.52, 1.45], SPD = [5.67, 5.52, 4.99, 2.88, 2.24, 2.13];
const EYES = [Math.PI / 4, -Math.PI / 4], ANT = [25, 0, -25].map(d => d * Math.PI / 180), ANTL = 6;
// virtual hexapod feet (body frame) and a tripod stance pattern at 3.5 Hz; feet 0,3,4 vs 1,2,5
const FEET = [[0.8, 0.9], [0.8, -0.9], [0, 0.9], [0, -0.9], [-0.8, 0.9], [-0.8, -0.9]], TRI = [0, 1, 1, 0, 0, 1], GAITF = 3.5;
const CV = 20, PULSE = 0.03;   // vibration wave speed (m/s, deliberately slow) and pulse decay time (s)
function interp(x, X, Y) { if (x <= X[0]) return Y[0]; for (let i = 1; i < X.length; i++) if (x <= X[i]) return Y[i - 1] + (Y[i] - Y[i - 1]) * (x - X[i - 1]) / (X[i] - X[i - 1]); return Y[Y.length - 1]; }
function rngf(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function gauss(r) { let u = 0; while (!u) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); }

// sense set: which inputs the brain gets
const ALL = { food: 2, danger: 2, ant: 3, hunger: 1, fear: 1, vib: 6, vibsum: 3 };
function nIn(cfg) { return Object.keys(ALL).reduce((s, k) => s + (cfg[k] ? ALL[k] : 0), 0); }
class Brain {
  constructor(cfg) { this.cfg = cfg; this.NI = nIn(cfg); this.H = cfg.H || 8; this.NO = cfg.speed ? 2 : 1; const H = this.H; this.n = H * (this.NI + H + 1) + this.NO * (H + 1); }
  init(r) { const H = this.H, NI = this.NI, t = []; for (let i = 0; i < H * NI; i++) t.push(gauss(r) * 0.5); for (let i = 0; i < H * H; i++) t.push(gauss(r) * 0.3); for (let i = 0; i < H; i++) t.push(0);
    for (let o = 0; o < this.NO; o++) { for (let i = 0; i < H; i++) t.push(gauss(r) * 0.5); t.push(0); } return t; }
}
function eye(px, py, th, P, out, o) {
  let L = 0, R = 0;
  for (const p of P) { const dx = p[0] - px, dy = p[1] - py, d = Math.hypot(dx, dy); if (d >= SEE) continue; const a = Math.atan2(dy, dx) - th, n = 1 - d / SEE;
    L = Math.max(L, n * Math.max(0, Math.cos(a - EYES[0]))); R = Math.max(R, n * Math.max(0, Math.cos(a - EYES[1]))); }
  out[o] = L; out[o + 1] = R;
}
function antennae(px, py, th, obs, out, o) {
  for (let k = 0; k < 3; k++) { const ux = Math.cos(th + ANT[k]), uy = Math.sin(th + ANT[k]); let best = Infinity;
    for (const b of obs) { const wx = b[0] - px, wy = b[1] - py, rr = b[2] + 0.8 * RB, pr = wx * ux + wy * uy, disc = rr * rr - (wx * wx + wy * wy) + pr * pr;
      if (disc >= 0) { const sq = Math.sqrt(disc); if (pr + sq > 0) best = Math.min(best, Math.max(pr - sq, 0)); } }
    out[o + k] = Math.max(0, Math.min(1, 1 - best / ANTL)); }
}
function field(r, n) { const out = []; while (out.length < n) { const a = r() * 2 * Math.PI, d = FIELD * Math.sqrt(r()), rad = 1 + 1.5 * r(); if (d > rad + RB + 2.5) out.push([d * Math.cos(a), d * Math.sin(a), rad]); } return out; }
function newFood(r, px, py, obs) { for (;;) { const a = r() * 2 * Math.PI, d = R_WORLD * Math.sqrt(r()), x = d * Math.cos(a), y = d * Math.sin(a);
  if (Math.hypot(x - px, y - py) > 6 && obs.every(b => Math.hypot(b[0] - x, b[1] - y) > b[2] + 1.5)) return [x, y]; } }

// one episode. opt: {secs, nfood, nobs, predator, memory, selfNoise, clamp:{hunger, fear}, record}
function run(brain, th, seed, opt = {}) {
  const cfg = brain.cfg, r = rngf(seed * 7919 + 7), secs = opt.secs || 30, steps = Math.round(secs / DT), nfood = opt.nfood || 14;
  const obs = field(r, opt.nobs ?? 25), food = []; for (let i = 0; i < nfood; i++) food.push(newFood(r, 0, 0, obs));
  const pred = opt.predator !== false; let a0 = r() * 2 * Math.PI, d0 = 20 + 15 * r(), X = [d0 * Math.cos(a0), d0 * Math.sin(a0)], xh = r() * 2 * Math.PI, chase = false;
  const H = brain.H, NI = brain.NI, NO = brain.NO; let p = 0; const W = th.slice(p, p += H * NI), U = th.slice(p, p += H * H), b = th.slice(p, p += H), V = []; for (let o = 0; o < NO; o++) V.push(th.slice(p, p += H + 1));
  let h = new Float64Array(H), h2 = new Float64Array(H), x = new Float64Array(NI);
  let px = 0, py = 0, hd = r() * 2 * Math.PI, c = 0, hunger = 0, fear = 0, eaten = 0, caught = false, touch = 0, t, sp = 1, gphase = r();
  const pulses = [], vib = new Float64Array(6), stance = new Array(6).fill(true), tr = [];
  let nextPulse = 0, distSum = 0;
  for (t = 0; t < steps; t++) {
    const now = t * DT;
    // --- vibration at each stance foot: predator footfall pulses (amplitude ~ 1/(1+(d/5)^2), delay d/CV) + own footfalls
    if (cfg.vib || cfg.vibsum || cfg.vibfear) {
      if (pred && now >= nextPulse) { pulses.push([X[0], X[1], now]); nextPulse = now + (chase ? 0.25 : 0.5); }
      while (pulses.length && now - pulses[0][2] > 4) pulses.shift();
      const cs = Math.cos(hd), sn = Math.sin(hd);
      gphase += GAITF * sp * DT;
      for (let i = 0; i < 6; i++) {
        const st = ((gphase + TRI[i] * 0.5) % 1) < 0.5, land = st && !stance[i]; stance[i] = st;
        const fx = px + cs * FEET[i][0] - sn * FEET[i][1], fy = py + sn * FEET[i][0] + cs * FEET[i][1]; let v = 0;
        if (st) {
          for (const q of pulses) { const d = Math.hypot(q[0] - fx, q[1] - fy), dt = now - (q[2] + d / CV); if (dt >= 0 && dt < 0.15) v += Math.exp(-dt / PULSE) / (1 + (d / 5) ** 2); }
          if (opt.selfNoise !== false) for (let j = 0; j < 6; j++) { if (((gphase + TRI[j] * 0.5) % 1) < 0.5 && ((gphase + TRI[j] * 0.5) % 1) < GAITF * sp * DT * 3) v += (j === i ? 0.5 : 0.15) * sp; }
        }
        vib[i] = v;
      }
    }
    let k = 0;
    const ef = [0, 0], ed = [0, 0];
    if (cfg.food || cfg.hungerEye) eye(px, py, hd, food, ef, 0);
    if (pred && (cfg.danger || cfg.fear)) eye(px, py, hd, [X], ed, 0);
    let fearIn = cfg.vibfear ? Math.min(1, vib.reduce((s, v) => s + v, 0)) : Math.max(ed[0], ed[1]);
    fear = Math.max(fear * (1 - DT / 3), fearIn); hunger = Math.min(1, hunger + DT / 20);
    if (cfg.food) { x[k++] = ef[0]; x[k++] = ef[1]; }
    if (cfg.danger) { x[k++] = ed[0]; x[k++] = ed[1]; }
    if (cfg.ant) { antennae(px, py, hd, obs, x, k); k += 3; }
    if (cfg.hunger) x[k++] = opt.clamp && opt.clamp.hunger != null ? opt.clamp.hunger : hunger;
    if (cfg.fear) x[k++] = opt.clamp && opt.clamp.fear != null ? opt.clamp.fear : fear;
    if (cfg.vib) for (let i = 0; i < 6; i++) x[k++] = vib[i];
    if (cfg.vibsum) { x[k++] = (vib[0] + vib[2] + vib[4]) - (vib[1] + vib[3] + vib[5]); x[k++] = (vib[0] + vib[1]) - (vib[4] + vib[5]); x[k++] = vib.reduce((s, v) => s + v, 0); }
    for (let i = 0; i < H; i++) { let s = b[i]; for (let j = 0; j < NI; j++) s += W[i * NI + j] * x[j]; if (opt.memory !== false) for (let j = 0; j < H; j++) s += U[i * H + j] * h[j]; h2[i] = Math.tanh(s); }
    [h, h2] = [h2, h];
    const out = V.map(v => { let s = v[H]; for (let i = 0; i < H; i++) s += v[i] * h[i]; return Math.tanh(s); });
    let u = out[0]; sp = NO > 1 ? (out[1] + 1) / 2 : 1;
    if (opt.policy === 'straight') u = 0; else if (opt.policy === 'random') { if (t % 50 === 0) opt._u = (r() * 2 - 1) * 0.6; u = opt._u; }
    c += (u - c) * DT / TAU; const ac = Math.abs(c); hd += Math.sign(c) * interp(ac, CMD, YAW) * DT;
    const v = interp(ac, CMD, SPD) * sp; px += v * DT * Math.cos(hd); py += v * DT * Math.sin(hd); distSum += v * DT;
    for (const o of obs) { const dx = px - o[0], dy = py - o[1], d = Math.hypot(dx, dy); if (d < o[2] + RB) { px = o[0] + dx / d * (o[2] + RB); py = o[1] + dy / d * (o[2] + RB); touch++; break; } }
    for (let j = 0; j < food.length; j++) if (Math.hypot(food[j][0] - px, food[j][1] - py) < EAT) { eaten++; hunger = 0; food[j] = newFood(r, px, py, obs); }
    if (pred) {
      const ex = px - X[0], ey = py - X[1], dist = Math.hypot(ex, ey); chase = dist < 12 || (chase && dist < 18);
      if (chase) { X[0] += ex / dist * VT * DT; X[1] += ey / dist * VT * DT; }
      else { xh += gauss(r) * 0.15; X[0] += 1.5 * DT * Math.cos(xh); X[1] += 1.5 * DT * Math.sin(xh); if (Math.hypot(X[0], X[1]) > R_WORLD) xh = Math.atan2(-X[1], -X[0]); }
      if (Math.hypot(px - X[0], py - X[1]) < 1.5) caught = true;
    }
    if (opt.record) tr.push([px, py, hd, u, sp, hunger, fear, chase, Math.hypot(px - X[0], py - X[1])]);
    if (caught) break;
  }
  return { eaten, caught, alive: (t + 1) * DT, touch: touch / (t + 1), fit: eaten - 5 * caught, dist: distSum, trace: tr };
}
module.exports = { Brain, run, rngf, gauss, nIn };
