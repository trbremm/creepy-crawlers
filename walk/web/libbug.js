// The all-library bug with twisted legs (library/arena.py stage DT, LOG 2026-12-08 14:20) in the browser: every part is a library part on
// the field port. Clock ring, wave chain, seek cell (two eyes), cord chain, a leg cell per leg, and on every leg a TWIST join: the leg's
// swing arrow is turned by the angle of an angle part's arrow, which multiplies the swing by the gain that the steer asks for.
// Optional: an antenna cell between the seek cell and the cord ((steer, feelers) -> steer).
// Parts: libbug_parts.json (library/export_libbug.py). Uses SEEBUG.Strip (seebug.js) and VBUG.eyes (vbug.js): load those first.
// Checked against Python by libbug_test.js (library/results/js_ref_lib_*.json).
(function (root) {
const SB = root.SEEBUG || (typeof require !== 'undefined' ? require('./seebug.js') : null);
const V = root.VBUG || (typeof require !== 'undefined' ? require('./vbug.js') : null);
let P = null;
const part = n => P.parts[n];
class Chain {                                        // compose.Chain
  constructor(pieces) { const slots = [null]; this.seg = [];
    pieces.forEach(([name, n], i) => { if (i) slots.push(null); for (let k = 0; k < n; k++) { this.seg.push(slots.length); slots.push(part(name)); } });
    this.st = new SB.Strip(slots); this.h = this.st.state(); this.prev = slots.map(() => [0, 0]); this.joins = this.st.fidx.filter(i => i > 0); }
  step(head) { const f = [head].concat(this.joins.map(i => this.prev[i - 1])); this.prev = this.st.step(this.h, f); return this.seg.map(i => this.prev[i][0]); }
}
class Ring {                                         // compose.Ring
  constructor(name, n) { this.st = new SB.Strip([null].concat(new Array(n).fill(part(name))), true); this.n = n; this.L = n + 1; this.h = this.st.state(); this.prev = new Array(n + 1).fill([0, 0]); this.t = 0; }
  step() { const f = this.t < this.L ? [Math.sin(Math.PI * this.t / this.L), 0] : this.prev[this.n]; this.t++; this.prev = this.st.step(this.h, [f]); return this.prev[0][0]; }
}
class Cell {                                         // compose.Cell: slots from the part's metadata ('F' = field slice); one state per copy
  constructor(name) { const c = P.cells[name]; this.name = name; this.outs = c.outs; this.st = new SB.Strip(c.slots.map(s => s === 'F' ? null : part(name))); }
  state() { return this.st.state(); }
  step(h, fields) { return this.st.step(h, fields); }    // -> arrows of every slice
}
const turn = (m, u) => { const ph = Math.atan2(u[1], u[0]), c = Math.cos(ph), s = Math.sin(ph); return [c * m[0] - s * m[1], s * m[0] + c * m[1]]; };   // port.turn with a control arrow
class Brain {
  // bug: a name in libbug_parts.json (A, B, C) or a spec { clock, wave: [..], seek | seer: { bearing, steer }, cord: [..], legs: [..] | 'old:<seed>', twist | null }
  // (the general composer of library/compose.py; the evolution arena builds its bugs this way). seer parts come from seebug_parts.json,
  // old legs (the first volume bug's leg part, plain-number ports) from vbug_parts.json.
  constructor(bug = 'A', ns = 4, antenna = null) { const d = typeof bug === 'string' ? P.bugs[bug] : bug; this.bug = typeof bug === 'string' ? bug : (d.name || 'spec'); this.kind = 'libbug'; this.d = d; this.t = 0; this.antenna = antenna;
    this.clock = new Ring(d.clock, P.consts.CLOCK_N); this.ant = antenna ? new Cell(antenna) : null; this.ha = this.ant ? this.ant.state() : null;
    if (d.seer) this.seer = new SB.Seer(d.seer.bearing, d.seer.steer, d.seer.N || 12); else { this.seek = new Cell(d.seek); this.hs = this.seek.state(); }
    this.oldLegs = typeof d.legs === 'string'; if (this.oldLegs) { const leg = V.parts.leg[d.legs.slice(4)], NS = V.parts.consts.LEG_NSLICE; this.legL = new V.Ribbon([leg], new Array(NS).fill(0)); this.legR = new V.Ribbon([V.reflect(leg)], new Array(NS).fill(0)); }
    this.c_prev = [0, 0]; this.s_prev = [0, 0]; this.cells = {}; this.tw = d.twist ? new Cell(d.twist) : null; this.resize(ns); }
  cell(n) { return this.cells[n] || (this.cells[n] = new Cell(n)); }
  resize(ns) {                                       // chains cut into pieces of 4 slices, parts used in turn; legs list used in turn along the body
    const PIECE = P.consts.PIECE, cuts = []; for (let i = 0; i < Math.floor(ns / PIECE); i++) cuts.push(PIECE); if (ns % PIECE) cuts.push(ns % PIECE); this.ns = ns;
    this.wave = new Chain(cuts.map((n, i) => [this.d.wave[i % this.d.wave.length], n])); this.cord = new Chain(cuts.map((n, i) => [this.d.cord[i % this.d.cord.length], n]));
    const oL = this.hl || [], oT = this.ht || [];
    if (this.oldLegs) { this.legs = null; this.hl = Array.from({ length: 2 * ns }, (_, i) => oL[i] || this.legL.state()); }
    else { this.legs = Array.from({ length: 2 * ns }, (_, i) => this.d.legs[i % this.d.legs.length]); this.hl = this.legs.map((n, i) => oL[i] && oL[i].n === n ? oL[i] : Object.assign(this.cell(n).state(), { n })); }
    this.ht = this.tw ? Array.from({ length: 2 * ns }, (_, i) => oT[i] || this.tw.state()) : null; if (this.bend) this.setBend(true); }
  setBend(on) { this.bend = on ? new Bender(this.ns - 1, P.consts.BENDCORD) : null; }       // turn by bending (library/bendsteer.py, arm joint)
  setReverse(on) { this.reverse = !!on; }
  setAntenna(name) { this.antenna = name; this.ant = name ? new Cell(name) : null; this.ha = this.ant ? this.ant.state() : null; }
  reset() {}
  eyes(head, th, food) { return this.seer ? SB.ringEyes(head, th, food, this.seer.N) : V.eyes(head, th, food); }
  step(eye, a, h, feel) {
    this.t++; const ns = this.ns, AMAX = P.consts.AMAX;
    this.eyeIn = eye; let s0 = this.seer ? this.seer.step(eye) : this.seek.step(this.hs, [[eye[0], eye[1]]])[this.seek.outs[0]][0];
    if (this.ant) s0 = this.ant.step(this.ha, [[s0, 0], feel || [0, 0]])[this.ant.outs[0]][0];
    const sseg = this.cord.step(this.s_prev); this.s_prev = [s0, 0];
    const c = this.clock.step(); const y = this.wave.step(this.c_prev); this.c_prev = [c, 0];
    this.s0 = s0; this.clockV = c; this.y = y; this.sseg = sseg; const act = []; this.gain = [];
    if (this.oldLegs) { const NS = V.parts.consts.LEG_NSLICE;      // compose.Brain with 'old:' legs: the first volume bug's leg ribbons, (wave, steer) not turned
      for (let i = 0; i < 2 * ns; i++) { const k = i >> 1, x = [y[k], sseg[k], a[i] / V.parts.consts.AMAX, 2 * h[i] - 1], R = i % 2 ? this.legR : this.legL; act.push(R.step(this.hl[i], [x, x])[NS - 1].slice(0, 2)); }
      return act; }
    const rv = this.reverse ? -1 : 1, ls = (this.bend ? 0 : 1) * rv;   // reverse: each leg mirrored front to back; bending: the legs hear no steer (compose.Brain leg_steer 0)
    for (let i = 0; i < 2 * ns; i++) { const k = i >> 1, side = i % 2 ? -1 : 1, L = this.cell(this.legs[i]), sk = sseg[k] * ls;
      const ar = L.step(this.hl[i], [[y[k] * side, sk * side], [rv * a[i] / AMAX, 2 * h[i] - 1]]), o = [ar[L.outs[0]][0], ar[L.outs[1]][0]];
      if (this.tw) { const u = this.tw.step(this.ht[i], [[sk * side, 0]])[this.tw.outs[0]]; o[0] = turn([o[0], 0], u)[0]; this.gain.push(Math.cos(Math.atan2(u[1], u[0]))); }
      if (rv < 0) o[0] = -o[0]; act.push(o); }
    return act;
  }
}
// ---------- turning by bending (library/bendsteer.py, ARM=joint; LOG 2026-12-09) ----------
// The steer bends the leading joint; every other joint's target is what its neighbour on the leading side bent one segment of travel
// ago, carried by a piece of the bend cord part (4 slices behind a field slice) that takes one tick per SEG / msub of travel. Walking
// backwards the tail leads. The odometer, the head gain and the joint servo are the only hand-written pieces.
class JointCords {
  constructor(nj, name) { const p = part(name); this.slots = [null, p, p, p, p]; this.st = new SB.Strip(this.slots); this.nj = nj; this.h = Array.from({ length: nj }, () => this.st.state());
    this.out = new Array(nj).fill(0); this.odo = 0; this.msub = this.lag(); }
  lag() { const st = new SB.Strip(this.slots), h = st.state(); for (let t = 1; t < 40; t++) { const ar = st.step(h, [[0.8, 0]]); if (ar[4][0] > 0.4) return t; } return 5; }
  step(lead, b, fwd) {                                // lead: the leading joint's target / BMAX; b: bends / BMAX; fwd: signed travel (m) -> targets / BMAX
    this.odo += fwd; const d = P.consts.SEG / this.msub, nj = this.nj;
    while (Math.abs(this.odo) >= d) { const sg = this.odo > 0 ? 1 : -1; this.odo -= sg * d;
      for (let k = 0; k < nj; k++) { const src = sg > 0 ? (k ? b[k - 1] : lead) : (k < nj - 1 ? b[k + 1] : lead); this.out[k] = this.st.step(this.h[k], [[src, 0]])[4][0]; } }
    return this.out;
  }
}
class Bender {
  constructor(nj, name) { this.nj = nj; this.tgt = new Array(nj).fill(0); this.jc = new JointCords(nj, name); this.G = 1; }
  act(s0, q, vf) {                                    // steer (> 0 = left), bends, forward speed -> bend velocities in [-1, 1] (Bender.act, arm joint)
    const C = P.consts, BM = C.BMAX, nj = this.nj, hh = Math.max(-1, Math.min(1, -this.G * s0)); this.tgt[0] = hh * BM;
    const out = this.jc.step(vf >= 0 ? hh : -hh, q.map(x => x / BM), vf * C.DT);
    if (vf >= 0) for (let k = 1; k < nj; k++) this.tgt[k] = out[k] * BM;
    else { for (let k = 0; k < nj - 1; k++) this.tgt[k] = out[k] * BM; this.tgt[nj - 1] = -hh * BM; }
    return this.tgt.map((x, k) => Math.max(-1, Math.min(1, (x - q[k]) / (C.VB * C.DT))));
  }
}
function load(parts) { P = parts; }
root.LIBBUG = { load, Brain, Cell, Chain, Ring, turn, Bender, JointCords, get parts() { return P; } };
if (typeof module !== 'undefined') module.exports = root.LIBBUG;
})(typeof window !== 'undefined' ? window : globalThis);
