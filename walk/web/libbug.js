// The all-library bug with twisted legs (library/arena.py stage DT, LOG 2026-12-08 14:20) in the browser: every part is a library part on
// the field port. Clock ring, wave chain, seek cell (two eyes), cord chain, a leg cell per leg, and on every leg a TWIST join: the leg's
// swing arrow is turned by the angle of an angle part's arrow, which multiplies the swing by the gain that the steer asks for.
// Optional: an antenna cell between the seek cell and the cord ((steer, feelers) -> steer), or the scanning antenna board (ScanAntenna).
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
  constructor(name, n) { this.st = new SB.Strip([null].concat(new Array(n).fill(part(name))), true); this.st.materialSlots = [null, ...Array(n).fill(part(name))]; this.n = n; this.L = n + 1; this.h = this.st.state(); this.prev = new Array(n + 1).fill([0, 0]); this.t = 0; }
  step() { const f = this.t < this.L ? [Math.sin(Math.PI * this.t / this.L), 0] : this.prev[this.n]; this.t++; this.prev = this.st.step(this.h, [f]); return this.prev[0][0]; }
}
class Cell {                                         // compose.Cell: slots from the part's metadata ('F' = field slice); one state per copy
  constructor(name) { const c = P.cells[name]; this.name = name; this.outs = c.outs; this.st = new SB.Strip(c.slots.map(s => s === 'F' ? null : part(name))); }
  state() { return this.st.state(); }
  step(h, fields) { return this.st.step(h, fields); }    // -> arrows of every slice
}
class PairCell {                                     // library/antscan.py PairCell: a cell run as a mirror pair, out = (g(f) - g(mirror f)) / 2
  constructor(name) { this.c = new Cell(name); this.h = [this.c.state(), this.c.state()]; }
  step(fields) { const m = fields.map(f => [-f[0], f[1]]), a = this.c.step(this.h[0], fields)[this.c.outs[0]][0], b = this.c.step(this.h[1], m)[this.c.outs[0]][0]; return 0.5 * (a - b); }
}
class ScanAntenna {                                  // library/antscan.py Board: feeler arrows -> mean + mirror join -> HOLD -> commit (hand rule) -> OVERRIDE
  // Feelers pivot at the head, swept by the bug's own clock: phi = +-base + scan * clock (in phase). Each feeler reports 1 - (distance to
  // the first contact) / length, written as the arrow t (sin phi, cos phi) (lateral, forward; left > 0). Trained parts: hold, override.
  constructor(name, compiled) { const d = P.scans[name]; this.name = name; this.d = d; this.hold = new PairCell(d.hold); this.ov = new PairCell(d.override); this.hp = 0; this.cp = 0; this.hm = 0; this.dir = 0;
    // the reference bug: hold and override are the field parts (hold_d97_field_s<k>, override_field_s<k>; s2's override misses its bar, so s3's),
    // each mirror pair a compiled board (volumes/boards/strip_libbug_scanhold.json, scanover.json); the commit stays the hand rule
    const k = seedOf(d.hold); this.hb = compiled && boards('critters/scanhold') ? root.Volumes.board(boards('critters/scanhold'), k + '/1') : null;
    this.ob = this.hb && boards('critters/scanover') ? root.Volumes.board(boards('critters/scanover'), (k === '2' ? '3' : k) + '/1') : null; }
  angles(c) { return [this.d.base + this.d.scan * c, -this.d.base + this.d.scan * c]; }
  step(s, ar) {
    const u = [-(ar[0][0] + ar[1][0]) / 2, (ar[0][1] + ar[1][1]) / 2];
    const hn = this.hb ? this.hb.step({ touch: u[1] }).held : this.hold.step([[u[1], 0]]), side = u[0], m = this.hp; this.hp = Math.max(0, hn);
    this.hm = m; if (m < 0.04) this.dir = 0; else if (this.dir === 0) this.dir = side >= 0 ? 1 : -1;      // commit: hand-written (no school met its bar yet)
    const c = this.dir ? this.dir * Math.min(1, 0.3 + 1.4 * m) : 0;
    const out = this.ob ? this.ob.step({ steer: s, commit: this.cp }).steer : this.ov.step([[s, 0], [this.cp, 0]]); this.cp = c; return out; }
}
// compiled boards (docs/critters/compiled/*.js from volumes/toys.json, run by docs/style/volumes.js): the shelf part named by its seed
const boards = key => (root.VOLUME_BOARDS || {})[key] && root.Volumes ? root.VOLUME_BOARDS[key] : null;
const seedOf = name => name.match(/_s(\d+)/)[1];
const twistBoard = name => root.Volumes.board(boards('critters/twist'), seedOf(name) + '/1');   // angle_s3 or angle_field_s3@1x -> the compiled angle_field_s3
const bendBoard = name => root.Volumes.board(boards('critters/bend'), seedOf(name) + '/1');
const turn = (m, u) => { const ph = Math.atan2(u[1], u[0]), c = Math.cos(ph), s = Math.sin(ph); return [c * m[0] - s * m[1], s * m[0] + c * m[1]]; };   // port.turn with a control arrow
class Brain {
  // bug: a name in libbug_parts.json (A, B, C) or a spec { clock, wave: [..], seek | seer: { bearing, steer }, cord: [..], legs: [..] | 'old:<seed>', twist | null }
  // (the general composer of library/compose.py; the evolution arena builds its bugs this way). seer parts come from seebug_parts.json,
  // old legs (the first volume bug's leg part, plain-number ports) from vbug_parts.json.
  constructor(bug = 'A', ns = 4, antenna = null) { const d = typeof bug === 'string' ? P.bugs[bug] : bug; this.bug = typeof bug === 'string' ? bug : (d.name || 'spec'); this.kind = 'libbug'; this.d = d; this.t = 0; this.antenna = antenna;
    this.clock = new Ring(d.clock, P.consts.CLOCK_N); this.setAntenna(antenna);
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
    this.ht = this.tw ? Array.from({ length: 2 * ns }, (_, i) => oT[i] || this.tw.state()) : null;
    const oB = this.twB || []; this.twB = this.ref && this.tw ? Array.from({ length: 2 * ns }, (_, i) => oB[i] || twistBoard(this.d.twist)) : null; if (this.bend) this.setBend(true); }
  setRef(on) { this.ref = !!on && !!boards('critters/twist'); this.twB = null; this.resize(this.ns); if (this.scan) this.setAntenna(this.antenna); return this.ref; }   // the reference bug: twist and bend run as compiled boards (volumes/boards/strip_libbug_*.json)
  setAntenna(name) { this.antenna = name; this.scan = name && P.scans && P.scans[name] ? new ScanAntenna(name, this.ref) : null; this.ant = name && !this.scan ? new Cell(name) : null; this.ha = this.ant ? this.ant.state() : null; }
  feelAngles() { return this.scan ? this.scan.angles(this.c_prev[0]) : [0.5, -0.5]; }   // where the feelers point now (the clock value of the last tick, as Python)
  setBend(on) { this.bend = on ? new Bender(this.ns - 1, P.consts.BENDCELL || P.consts.BENDCORD, this.ref) : null; }   // turn by bending (library/bendsteer.py, arm leaky; before 12-09 09:08 arm joint)
  setReverse(on) { this.reverse = !!on; }
  setGear(name) { this.gear = name ? new Gear(name) : null; if (!name) this.reverse = false; this.gearK = 1; }   // the trained gear picks the direction (eyes stay at the head)
  get tailLeads() { return !!this.reverse && !this.gear; }
  setMemory(on) { this.mem = on && P.parts.bit_ring_b4_s2 ? new MemMap() : null; return !!this.mem; }   // the place memory (MemMap below)
  setDanger(adderSeed, gain = 1.5) { this.danger = this.seer && adderSeed ? new DangerSeer(this.seer, adderSeed, gain, this.ref) : null; return !!this.danger; }   // the danger eye (needs the eye ring)
  reset() {}
  eyes(head, th, food) { return this.seer ? SB.ringEyes(head, th, food, this.seer.N) : V.eyes(head, th, food); }
  step(eye, a, h, feel) {
    this.t++; const ns = this.ns, AMAX = P.consts.AMAX;
    this.eyeIn = eye; let s0 = this.danger ? this.danger.step(eye) : this.seer ? this.seer.step(eye) : this.seek.step(this.hs, [[eye[0], eye[1]]])[this.seek.outs[0]][0];
    if (this.scan) s0 = this.scan.step(s0, feel || [[0, 0], [0, 0]]);              // feel = the two feeler arrows
    else if (this.ant) s0 = this.ant.step(this.ha, [[s0, 0], feel || [0, 0]])[this.ant.outs[0]][0];
    const sseg = this.cord.step(this.s_prev); this.s_prev = [s0, 0];
    const c = this.clock.step(); const y = this.wave.step(this.c_prev); this.c_prev = [c, 0];
    this.s0 = s0; this.clockV = c; this.y = y; this.sseg = sseg; const act = []; this.gain = [];
    if (this.oldLegs) { const NS = V.parts.consts.LEG_NSLICE;      // compose.Brain with 'old:' legs: the first volume bug's leg ribbons, (wave, steer) not turned
      for (let i = 0; i < 2 * ns; i++) { const k = i >> 1, x = [y[k], sseg[k], a[i] / V.parts.consts.AMAX, 2 * h[i] - 1], R = i % 2 ? this.legR : this.legL; act.push(R.step(this.hl[i], [x, x])[NS - 1].slice(0, 2)); }
      return act; }
    const rv = this.reverse ? -1 : 1, ls = (this.bend ? 0 : 1) * rv;   // reverse: each leg mirrored front to back; bending: the legs hear no steer (compose.Brain leg_steer 0)
    for (let i = 0; i < 2 * ns; i++) { const k = i >> 1, side = i % 2 ? -1 : 1, L = this.cell(this.legs[i]), sk = sseg[k] * ls;
      const ar = L.step(this.hl[i], [[y[k] * side, sk * side], [rv * a[i] / AMAX, 2 * h[i] - 1]]), o = [ar[L.outs[0]][0], ar[L.outs[1]][0]];
      if (this.twB) { const B = this.twB[i]; o[0] = B.step({ steer: sk * side, swing: o[0] }).swing; const u = B.cells.angle_cell.out; this.gain.push(Math.cos(Math.atan2(u[1], u[0]))); }   // compiled twist join
      else if (this.tw) { const u = this.tw.step(this.ht[i], [[sk * side, 0]])[this.tw.outs[0]]; o[0] = turn([o[0], 0], u)[0]; this.gain.push(Math.cos(Math.atan2(u[1], u[0]))); }
      if (rv < 0) o[0] = -o[0]; act.push(o); }
    return act;
  }
}
// ---------- turning by bending (library/bendsteer.py, ARM=joint; LOG 2026-12-09) ----------
// The steer bends the leading joint; every other joint's target is what its neighbour on the leading side bent one segment of travel
// ago, carried by a piece of the bend cord part (4 slices behind a field slice) that takes one tick per SEG / msub of travel. Walking
// backwards the tail leads. The odometer, the head gain and the joint servo are the only hand-written pieces.
// Since LOG 2026-12-09 09:08 (ARM=leaky) the piece is the trained FOLLOW cell (a leaky follower, library/follow_school.py), ticked
// BENDRATE times per segment of travel; a relay piece name still gives the old board (ARM=joint).
class JointCords {
  constructor(nj, name, compiled) { const p = part(name), cell = P.cells[name];
    this.bb = compiled && cell && boards('critters/bend') ? Array.from({ length: nj }, () => bendBoard(name)) : null;   // the reference bug: one compiled follow cell per joint
    this.slots = cell ? cell.slots.map(c => c === 'F' ? null : p) : [null, p, p, p, p];
    this.oi = cell ? cell.outs[0] : 4; this.st = new SB.Strip(this.slots); this.nj = nj; this.h = Array.from({ length: nj }, () => this.st.state());
    this.out = new Array(nj).fill(0); this.odo = 0; this.msub = cell ? P.consts.BENDRATE : this.lag(); }
  lag() { const st = new SB.Strip(this.slots), h = st.state(); for (let t = 1; t < 40; t++) { const ar = st.step(h, [[0.8, 0]]); if (ar[4][0] > 0.4) return t; } return 5; }
  step(lead, b, fwd) {                                // lead: the leading joint's target / BMAX; b: bends / BMAX; fwd: signed travel (m) -> targets / BMAX
    this.odo += fwd; const d = P.consts.SEG / this.msub, nj = this.nj;
    while (Math.abs(this.odo) >= d) { const sg = this.odo > 0 ? 1 : -1; this.odo -= sg * d;
      for (let k = 0; k < nj; k++) { const src = sg > 0 ? (k ? b[k - 1] : lead) : (k < nj - 1 ? b[k + 1] : lead); this.out[k] = this.bb ? this.bb[k].step({ lead: src }).target : this.st.step(this.h[k], [[src, 0]])[this.oi][0]; } }
    return this.out;
  }
}
class Bender {
  constructor(nj, name, compiled) { this.nj = nj; this.tgt = new Array(nj).fill(0); this.jc = new JointCords(nj, name, compiled); this.G = 1; }
  act(s0, q, vf) {                                    // steer (> 0 = left), bends, forward speed -> bend velocities in [-1, 1] (Bender.act, arm joint)
    const C = P.consts, BM = C.BMAX, nj = this.nj, hh = Math.max(-1, Math.min(1, -this.G * s0)); this.tgt[0] = hh * BM;
    const out = this.jc.step(vf >= 0 ? hh : -hh, q.map(x => x / BM), vf * C.DT);
    if (vf >= 0) for (let k = 1; k < nj; k++) this.tgt[k] = out[k] * BM;
    else { for (let k = 0; k < nj - 1; k++) this.tgt[k] = out[k] * BM; this.tgt[nj - 1] = -hh * BM; }
    return this.tgt.map((x, k) => Math.max(-1, Math.min(1, (x - q[k]) / (C.VB * C.DT))));
  }
}
// ---------- the danger eye (docs/terrain/terrain.js addShore; LOG 2026-12-09 00:40): no new training ----------
// A second copy of the seer's trained bearing ring looks at DANGER points (water edges, pits) within a few metres instead of food. Its
// arrow goes through a HALF-TURN seam (away from the danger) and the shelf ARROW ADDER (fruit fly sum_avg_s1..3, ADDERS from
// docs/terrain/adders.js) adds it to the food arrow before the steer part: steer( adder( food arrow, seam(gain x danger arrow) ) ).
const JOIN = 0.3;                                    // joins scale arrows into the adder's trained range (|arrow| < 0.5) and back out
class Adder {                                        // library/density.DenseStrip [field a, sum part, field b], averaged links
  constructor(a) { this.a = a; this.i = Int32Array.from(a.W.i); this.j = Int32Array.from(a.W.j); this.w = Float64Array.from(a.W.w); this.h = new Float64Array(a.n); this.tmp = new Float64Array(a.n); }
  step(x, y) {
    const a = this.a, h = this.h, t = this.tmp, AL = root.ADDERS.ALPHA; t.fill(0); for (let k = 0; k < this.w.length; k++) t[this.i[k]] += this.w[k] * h[this.j[k]];
    for (let k = 0; k < a.n; k++) { if (a.isf[k]) h[k] = x[0] * a.fa[k][0] + x[1] * a.fa[k][1] + y[0] * a.fb[k][0] + y[1] * a.fb[k][1];
      else h[k] = (1 - AL) * h[k] + AL * Math.tanh(a.A[k] * h[k] + t[k] + a.base[k]); }
    let ox = 0, oy = 0; for (let k = 0; k < a.n; k++) if (a.sl[k] === 1) { ox += h[k] * a.rd[k][0]; oy += h[k] * a.rd[k][1]; }
    return [ox, oy];
  }
}
class DangerSeer {                                   // wraps an SB.Seer: food ring + danger ring -> seam -> adder -> steer (terrain addShore, same order)
  constructor(seer, adderSeed, gain, compiled) { this.s = seer; this.add = new Adder(root.ADDERS.seeds[adderSeed]); this.gw = gain; this.seed = adderSeed;
    this.board = compiled && gain === 1.5 && boards('critters/danger') ? root.Volumes.board(boards('critters/danger'), (String(adderSeed) === '3' ? 3 : 1) + '/1') : null;   // seeds 1 and 3 are ready
    this.he2 = seer.eye.state(); this.hm2 = seer.eye.state(); this.mw = [0, 0]; this.mIn = [0, 0]; this.danger = new Array(seer.N).fill(0); }
  ring(h1, h2, x) { const s = this.s, N = s.N, oa = s.eye.step(h1, x.map(v => [v])), ob = s.eye.step(h2, s.mi.map(i => [x[i]]));
    let mx = 0, my = 0; const o = []; for (let i = 0; i < N; i++) { o.push(0.5 * (oa[i][0] + ob[s.mi[i]][0])); const ph = 2 * Math.PI * i / N; mx += o[i] * Math.cos(ph); my += o[i] * Math.sin(ph); }
    return [o, [mx * 2 / N, my * 2 / N]]; }
  step(b) { const s = this.s, k = JOIN;
    if (this.board) this.mIn = this.board.step({ food: s.m, danger: this.mw }).steer_in;   // the reference bug: the join as a compiled board (field adder fsum_L1H3, gain 1.5)
    else { const o2 = this.add.step([k * s.m[0], k * s.m[1]], [-k * this.gw * this.mw[0], -k * this.gw * this.mw[1]]);   // the half-turn seam is the minus sign
      this.mIn = [o2[0] / k, o2[1] / k]; }
    const st = s.st.step(s.hs, [this.mIn, this.mIn])[1][0];
    const [o, m] = this.ring(s.he, s.hm, b), [, mw] = this.ring(this.he2, this.hm2, this.danger); s.o = o; s.m = m; this.mw = mw;
    return st; }
}
// ---------- the place memory (memory/bitschool.py, docs/memory/; thread "Build memory skills", log 2026-12-09) ----------
// A map of trained RING BITS (bit_ring_b4_s2: a write slice inside a ring of 3 part slices, a mirror pair), one per 4 m cell, made when
// first written. Eating in a cell writes + for 3 ticks; arriving in a + cell and finding no food within 3 m writes - (hand rules: when to
// write). The bits hold by themselves; a cell is stepped only until it has settled (60 quiet ticks; it is then a fixed point to 1e-7).
// It is read back through the eye: every + cell farther than 4 m shines as dim food (MEM_G x (1 - d / MEM_R)) into the same eye ring.
class MemMap {
  constructor(name = 'bit_ring_b4_s2', cell = 4, n = 3) { this.cell = cell; this.n = n; this.st = new SB.Strip([null].concat(new Array(n).fill(part(name))), true); this.cells = new Map(); this.writes = 0; }
  key(x, y) { return Math.floor(x / this.cell) + ',' + Math.floor(y / this.cell); }
  at(x, y) { return this.cells.get(this.key(x, y)); }
  write(x, y, v, ticks = 3) { const k = this.key(x, y); let r = this.cells.get(k);
    if (!r) { r = { ha: this.st.state(), hb: this.st.state(), x: 0, w: 0, v: 0, quiet: 0, cx: (Math.floor(x / this.cell) + 0.5) * this.cell, cy: (Math.floor(y / this.cell) + 0.5) * this.cell }; this.cells.set(k, r); }
    r.w = ticks; r.v = v; r.quiet = 0; this.writes++; }
  step() { for (const r of this.cells.values()) { if (r.quiet >= 60) continue; const c = r.w > 0 ? r.v : 0;
    const a = this.st.step(r.ha, [[c, 0]]), b = this.st.step(r.hb, [[-c, 0]]); let m = 0; for (let i = 1; i <= this.n; i++) m += 0.5 * (a[i][0] - b[i][0]); r.x = m / this.n;
    if (r.w > 0) r.w--; else r.quiet++; } }
  eyes(head, th, N, R, g, near = 4) { const acc = 0.5 * 2 * Math.PI / N, out = new Array(N).fill(0);
    for (const r of this.cells.values()) { if (r.x < 0.3) continue; const dx = r.cx - head[0], dy = r.cy - head[1], d = Math.hypot(dx, dy); if (d < near || d > R) continue;
      const b = g * (1 - d / R) * Math.min(1, r.x / 0.8), ang = Math.atan2(dy, dx) - th;
      for (let k = 0; k < N; k++) { let dd = 2 * Math.PI * k / N - ang + Math.PI; dd = ((dd % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; out[k] = Math.max(out[k], b * Math.exp(-dd * dd / (2 * acc * acc))); } }
    return out; }
}
function dangerEyes(head, th, pts, N, see) {         // vision.ring_eyes with its own range (terrain ringEyesR)
  const acc = 0.5 * 2 * Math.PI / N, out = new Array(N).fill(0);
  for (const f of pts) { const dx = f[0] - head[0], dy = f[1] - head[1], near = Math.max(0, 1 - Math.hypot(dx, dy) / see), ang = Math.atan2(dy, dx) - th; if (!near) continue;
    for (let k = 0; k < N; k++) { let dd = 2 * Math.PI * k / N - ang + Math.PI; dd = ((dd % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; out[k] = Math.max(out[k], near * Math.exp(-dd * dd / (2 * acc * acc))); } }
  return out;
}
// ---------- the gear (library/reverse.py, log 2026-12-09): walking backwards out of tight spots ----------
// A trial school taught a gear cell, with no hand teacher: copies of the bug tried "go on" or "back up 2/4/6 s, straight or steering" and
// the outcome labelled which was better. The cell hears four field arrows: eyes (eL - eR, eL + eR), steer want (s, ruler), feelers
// (fl - fr, max), body (turn rate / 2, smoothed forward speed / 2 m/s), and is run as a mirror pair with even outputs. Its first output's
// sign switches the legs' mirror operation (reverse); the second scales the steer the bend board hears while backing.
// The RULER is the shelf relay chain (12 pieces of 4 slices) clocked by the bug's own speed sense, one tick per SEG/5 of travel, its head
// fed 0.8 x the speed sense: its mean arrow says how far, and which way, the bug has walked lately (an integrator made by shape).
class Ruler {
  constructor() { const n = P.consts.RULER_PIECES; this.ch = new Chain(new Array(n).fill([P.consts.GEAR_RULER, 4])); this.odo = 0; this.r = 0; }
  step(vs) { this.odo += Math.abs(vs) * P.consts.VNORM * P.consts.DT; const d = P.consts.SEG / 5;
    while (this.odo >= d) { this.odo -= d; const x = this.ch.step([0.8 * Math.max(-1, Math.min(1, vs)), 0]); this.r = x.reduce((a, b) => a + b, 0) / x.length; }
    return this.r; }
}
class Gear {
  constructor(name) { this.name = name; this.c = new Cell(name); this.h = [this.c.state(), this.c.state()]; this.ruler = new Ruler(); this.y = [1, 1]; this.vs = 0; }
  fields(eye, s, fl, om, vs) { return [[eye[0] - eye[1], eye[0] + eye[1]], [s, this.ruler.r], [fl[0] - fl[1], Math.max(fl[0], fl[1])], [om / 2, vs]]; }
  stepFields(f, vs) {                                // f: the four field arrows (steer field's y = the ruler, filled here) -> [gear sign, back-steer scale k]
    f = f.map(a => a.slice()); f[1][1] = this.ruler.r; this.ruler.step(vs);
    const m = f.map(a => [-a[0], a[1]]), A = this.c.step(this.h[0], f), B = this.c.step(this.h[1], m), o = this.c.outs;
    this.y = [0.5 * (A[o[0]][0] + B[o[0]][0]), 0.5 * (A[o[1]][0] + B[o[1]][0])];
    return [this.y[0] >= 0 ? 1 : -1, Math.max(0, Math.min(1, (this.y[1] + 1) / 2))]; }
  step(eye, s, fl, om, vfRaw) {                      // raw senses: two eyes at the head, last steer want, fixed feelers, turn rate, forward speed (m/s)
    this.vs += (vfRaw - this.vs) * P.consts.DT / 0.5; const vs = this.vs / P.consts.VNORM;
    return this.stepFields(this.fields(eye, s, fl, om, vs), vs); }
}
function load(parts) { P = parts; }
root.LIBBUG = { load, Brain, Gear, Ruler, MemMap, Cell, Chain, Ring, turn, PairCell, ScanAntenna, Bender, JointCords, Adder, DangerSeer, dangerEyes, get parts() { return P; } };
if (typeof module !== 'undefined') module.exports = root.LIBBUG;
})(typeof window !== 'undefined' ? window : globalThis);
