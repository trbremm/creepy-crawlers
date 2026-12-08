// Water creatures in the browser: a port of water/water.py (drag-only water), water/fish.py, water/octopus.py and water/crab.py.
// Every brain part is a shelf part run by LIBBUG (libbug.js: Strip, Chain, Ring, Cell) and SEEBUG (seebug.js: Seer); the crab is LIBBUG.Brain
// on VBUG.VMilli (the bug's walking body). Parts: water_parts.json (water/export_js.py). Checked against Python by water_test.js.
(function (root) {
const LB = root.LIBBUG || (typeof require !== 'undefined' ? require('../../walk/web/libbug.js') : null);
const SB = root.SEEBUG || (typeof require !== 'undefined' ? require('../../walk/web/seebug.js') : null);
const WC = { DT: 0.02, CN: 1.0, CT: 0.35, BMAX: 1.0, R_ARENA: 20, NFOOD: 10, EAT: 1.5, FAMP: 0.4 / 0.75, AMP: 0.4, GS: 0.12, NEYE: 12, CLOCK_N: 7 };
let P = null;

function solve3(A, b) {
  const M = A.map((r, i) => r.concat([b[i]]));
  for (let c = 0; c < 3; c++) { let p = c; for (let r = c + 1; r < 3; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r; [M[c], M[p]] = [M[p], M[c]];
    for (let r = c + 1; r < 3; r++) { const f = M[r][c] / M[c][c]; for (let k = c; k < 4; k++) M[r][k] -= f * M[c][k]; } }
  const x = [0, 0, 0]; for (let r = 2; r >= 0; r--) { let s = M[r][3]; for (let k = r + 1; k < 3; k++) s -= M[r][k] * x[k]; x[r] = s / M[r][r]; } return x;
}
class Body {                                          // water.Body
  constructor(chains, headLen = 0.5, headW = 0.25, headCn = 1.0, fin = null) {
    this.chains = chains; this.nj = chains.map(c => c.n); this.headLen = headLen; this.headW = headW;
    this.head = [headLen / 2, 0, -headLen / 2].map(x => [[x, 0], [1, 0], headLen / 3, headCn * (1 + 2 * headW)]);
    this.fin = fin || chains.map(c => new Array(c.n).fill(1)); this.nose = [headLen / 2, 0]; this.reset(); }
  reset(x = 0, y = 0, th = 0) { this.x = x; this.y = y; this.th = th; this.bends = this.nj.map(n => new Array(n).fill(0)); this.prev = this.shape(); this.dist = 0; }
  shape(bends = this.bends) { const out = this.head.slice();
    this.chains.forEach((c, ci) => { let p = c.anchor.slice(), a = c.dir; for (let k = 0; k < c.n; k++) { a += bends[ci][k]; const t = [Math.cos(a), Math.sin(a)];
      out.push([[p[0] + t[0] * c.L / 2, p[1] + t[1] * c.L / 2], t, c.L, this.fin[ci][k] * WC.CN]); p = [p[0] + t[0] * c.L, p[1] + t[1] * c.L]; } }); return out; }
  world(p) { const c = Math.cos(this.th), s = Math.sin(this.th); return [this.x + c * p[0] - s * p[1], this.y + s * p[0] + c * p[1]]; }
  points() { return this.chains.map((c, ci) => { let p = c.anchor.slice(), a = c.dir; const pts = [this.world(p)];
    for (let k = 0; k < c.n; k++) { a += this.bends[ci][k]; p = [p[0] + c.L * Math.cos(a), p[1] + c.L * Math.sin(a)]; pts.push(this.world(p)); } return pts; }); }
  noseWorld() { return this.world(this.nose); }
  step(bends) {
    this.bends = bends.map(b => Array.from(b, v => Math.max(-WC.BMAX, Math.min(WC.BMAX, v)))); const nw = this.shape(), A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
    for (let i = 0; i < nw.length; i++) { const p0 = this.prev[i][0], [p, t, L, cn] = nw[i], w = [(p[0] - p0[0]) / WC.DT, (p[1] - p0[1]) / WC.DT];
      const D = [[L * (WC.CT * t[0] * t[0] + cn * (1 - t[0] * t[0])), L * (WC.CT - cn) * t[0] * t[1]], [L * (WC.CT - cn) * t[0] * t[1], L * (WC.CT * t[1] * t[1] + cn * (1 - t[1] * t[1]))]];
      const J = [[1, 0, -p[1]], [0, 1, p[0]]], Fl = [0, 1].map(r => [0, 1, 2].map(c => D[r][0] * J[0][c] + D[r][1] * J[1][c])), Fw = [D[0][0] * w[0] + D[0][1] * w[1], D[1][0] * w[0] + D[1][1] * w[1]];
      for (let c = 0; c < 3; c++) { A[0][c] += Fl[0][c]; A[1][c] += Fl[1][c]; A[2][c] += p[0] * Fl[1][c] - p[1] * Fl[0][c]; }
      b[0] -= Fw[0]; b[1] -= Fw[1]; b[2] -= p[0] * Fw[1] - p[1] * Fw[0]; }
    const [U, V, W] = solve3(A, b); this.prev = nw; const c = Math.cos(this.th), s = Math.sin(this.th), vx = c * U - s * V, vy = s * U + c * V;
    this.x += vx * WC.DT; this.y += vy * WC.DT; this.th += W * WC.DT; this.dist += Math.hypot(vx, vy) * WC.DT; return [vx, vy, W]; }
}
function fish(n = 8, L = 0.25, tailFin = 3.0) { const fin = new Array(n).fill(1); fin[n - 1] = tailFin; return new Body([{ anchor: [-0.25, 0], dir: Math.PI, n, L }], 0.5, 0.25, 1.0, [fin]); }
function octopus(arms = 8, n = 6, L = 0.2, spread = 0.6, headLen = 0.6) {
  const ch = []; for (let i = 0; i < arms; i++) { const a = -spread + 2 * spread * i / (arms - 1); ch.push({ anchor: [-headLen / 2 + 0.05 * Math.cos(a), 0.12 * Math.sin(a)], dir: Math.PI + a, n, L }); }
  return new Body(ch, headLen, 0.35); }

class Muscles {                                       // finschool.FinMuscles: 'hand' glue or a fin cell per joint
  constructor(kind, n) { this.kind = kind; this.n = n; if (kind !== 'hand') { this.cell = new LB.Cell(kind); this.h = Array.from({ length: n }, () => this.cell.state()); } }
  step(y, s) { const out = new Array(this.n);
    for (let j = 0; j < this.n; j++) out[j] = this.kind === 'hand' ? WC.AMP * y[j] - WC.GS * s[j] : WC.FAMP * this.cell.step(this.h[j], [[y[j], s[j]]])[this.cell.outs[0]][0];
    this.out = out; return out; }
}
class FishBrain {                                     // fish.FishBrain
  constructor(spec, nj = 8) { this.spec = spec; this.nj = nj; this.clock = new LB.Ring(spec.clock, WC.CLOCK_N); this.wave = new LB.Chain([[spec.wave, nj]]); this.cord = new LB.Chain([[spec.cord, nj]]);
    this.seer = new SB.Seer(spec.bearing, spec.steer, WC.NEYE); this.mus = new Muscles(spec.muscle, nj); this.c_prev = [0, 0]; this.s_prev = [0, 0]; }
  step(eye) { const s0 = this.seer.step(eye), s = this.cord.step(this.s_prev); this.s_prev = [s0, 0]; const c = this.clock.step(), y = this.wave.step(this.c_prev); this.c_prev = [c, 0];
    this.y = y; this.s = s; this.s0 = s0; this.clockV = c; return [this.mus.step(y, s)]; }
}
class OctoBrain {                                     // octopus.OctoBrain: eight fish tails; left arms hear (y, s) through a mirror join
  constructor(spec, arms = 8, np_ = 6, spread = 0.6) { this.arms = arms; this.np = np_; this.clock = new LB.Ring(spec.clock, WC.CLOCK_N);
    this.wave = new LB.Chain([[spec.wave, 2 * np_]]); this.cord = new LB.Chain([[spec.cord, 2 * np_]]); this.seer = new SB.Seer(spec.bearing, spec.steer, WC.NEYE);
    this.left = []; for (let i = 0; i < arms; i++) { const a = -spread + 2 * spread * i / (arms - 1); for (let k = 0; k < np_; k++) this.left.push(a > 0); }
    this.mus = new Muscles(spec.muscle, arms * np_); this.c_prev = [0, 0]; this.s_prev = [0, 0]; }
  step(eye) { const s0 = this.seer.step(eye), s2 = this.cord.step(this.s_prev); this.s_prev = [s0, 0]; const c = this.clock.step(), y2 = this.wave.step(this.c_prev); this.c_prev = [c, 0];
    const y = [], s = []; for (let i = 0; i < this.arms; i++) for (let k = 0; k < this.np; k++) { const j = i * this.np + k; y.push(this.left[j] ? -y2[2 * k] : y2[2 * k]); s.push(s2[2 * k]); }
    this.y = y2; this.s = s2; this.s0 = s0; this.clockV = c; const b = this.mus.step(y, s), out = []; for (let i = 0; i < this.arms; i++) out.push(b.slice(i * this.np, (i + 1) * this.np)); return out; }
}
const CRAB = { NS: 4, CLAW_L: 1.4, GRAB: 0.6, CLAW_RANGE: 1.9 };
function crabClaws(e, arrow) {                        // crab.claws: the eye arrow turns each claw (twist join), clipped about the crab's front
  const [c] = e.shape(e.q); let mx = 0, my = 0; c.forEach(p => { mx += p[0] / c.length; my += p[1] / c.length; }); const mid = e.world([mx, my]), fwd = e.th + Math.PI / 2;
  const ang = Math.hypot(arrow[0], arrow[1]) > 0.05 ? Math.atan2(arrow[1], arrow[0]) : Math.PI / 2;
  let rel = ang - Math.PI / 2 + Math.PI; rel = ((rel % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; rel = Math.max(-CRAB.CLAW_RANGE, Math.min(CRAB.CLAW_RANGE, rel));
  const sh = [], tips = []; for (const side of [-1, 1]) { const s = [mid[0] + 0.45 * Math.cos(fwd) + side * 0.35 * Math.cos(e.th), mid[1] + 0.45 * Math.sin(fwd) + side * 0.35 * Math.sin(e.th)];
    const a = fwd + rel; sh.push(s); tips.push([s[0] + CRAB.CLAW_L * Math.cos(a), s[1] + CRAB.CLAW_L * Math.sin(a)]); }
  return { mid, sh, tips, rel };
}
function ringEyes(p, th, food) { return SB.ringEyes(p, th, food, WC.NEYE); }
function load(parts) { P = parts; LB.load(parts); }
root.WATER = { WC, CRAB, Body, fish, octopus, Muscles, FishBrain, OctoBrain, crabClaws, ringEyes, load, solve3, get parts() { return P; } };
if (typeof module !== 'undefined') module.exports = root.WATER;
})(typeof window !== 'undefined' ? window : globalThis);
