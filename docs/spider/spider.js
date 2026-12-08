// The web-spinning spider in the browser: a JavaScript port of spider/web.py (frame, feelers, hand rules, sequencer, taut threads),
// one tick per step() so the page can animate it. The brain parts run in engine.js. Checked against Python by check.js.
(function (root) {
const B = root.SPIDERBRAIN || (typeof require !== 'undefined' ? require('./engine.js') : null);
let C = null, P = null;
const TAU = 2 * Math.PI, wrap = a => ((a % TAU) + TAU) % TAU;

// numpy's default_rng is not reproduced here; frames in the toy come from this small generator (Python's frames differ)
function mulberry(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function frame(seed) {
  const R = mulberry(seed * 7919 + 13), n = 5 + Math.floor(R() * 3), off = R() * TAU, pts = [];
  const a = Array.from({ length: n }, (_, i) => TAU * (i + (R() - 0.5) * 0.5) / n + off).sort((x, y) => x - y);
  for (const t of a) { const r = 4.5 + 2 * R(); pts.push([r * Math.cos(t), r * Math.sin(t)]); }
  pts.push(pts[0]); return pts;
}
function segsOf(pts) { const s = []; for (let i = 0; i + 1 < pts.length; i++) s.push([pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]]); return s; }
function ray(p, ang, segs, L) {                     // distance along the ray to the nearest segment, or L
  const dx = Math.cos(ang), dy = Math.sin(ang); let best = L;
  for (const s of segs) { const ex = s[2] - s[0], ey = s[3] - s[1], wx = s[0] - p[0], wy = s[1] - p[1], den = dx * ey - dy * ex;
    if (Math.abs(den) <= 1e-12) continue; const t = (wx * ey - wy * ex) / den, u = (wx * dy - wy * dx) / den;
    if (t > 0 && u >= 0 && u <= 1 && t < best) best = t; }
  return best;
}
function feels(p, th, segs) { return C.FEEL_ANG.map(a => 1 - ray(p, th + a, segs, C.LMAX) / C.LMAX); }
function keepTeacher(f, D0) {                       // web.keep_teacher
  D0 = D0 || C.D0; if (f[0] <= 0) return -0.5;
  const d1 = (1 - f[0]) * C.LMAX, d2 = (1 - f[1]) * C.LMAX, a1 = C.FEEL_ANG[0], a2 = C.FEEL_ANG[1];
  const x1 = d1 * Math.cos(a1), y1 = d1 * Math.sin(a1), x2 = d2 * Math.cos(a2), y2 = d2 * Math.sin(a2), wx = x2 - x1, wy = y2 - y1;
  const a = Math.atan2(wy, wx), d = Math.abs(x1 * wy - y1 * wx) / Math.max(1e-9, Math.hypot(wx, wy));
  return Math.max(-1, Math.min(1, C.KA * a + C.KD * (D0 - d) / D0));
}
function beaconEye(p, th, b, N) {                   // one light at world point b, full brightness, about one column wide
  const ang = Math.atan2(b[1] - p[1], b[0] - p[0]) - th, acc = 0.5 * TAU / N;
  return Array.from({ length: N }, (_, k) => { let dd = TAU * k / N - ang + Math.PI; dd = wrap(dd) - Math.PI; return 0.8 * Math.exp(-dd * dd / (2 * acc * acc)); });
}
function hubEye(p, th, N) {                         // vision.ring_eyes with the hub as the only light (SEE 15 m)
  const near = Math.max(0, 1 - Math.hypot(p[0], p[1]) / 15), ang = Math.atan2(-p[1], -p[0]) - th, acc = 0.5 * TAU / N;
  return Array.from({ length: N }, (_, k) => { let dd = TAU * k / N - ang + Math.PI; dd = wrap(dd) - Math.PI; return near * Math.exp(-dd * dd / (2 * acc * acc)); });
}
function inside(p, F) { for (let i = 0; i + 1 < F.length; i++) { const ex = F[i + 1][0] - F[i][0], ey = F[i + 1][1] - F[i][1], wx = p[0] - F[i][0], wy = p[1] - F[i][1]; if (ex * wy - ey * wx <= 0) return false; } return true; }

class Spider {
  // opts: frame points, th0, keeper ('hand' or a part name), bearing, steer, D0 (hand keeper only), gapmax (deg)
  constructor(opts) {
    this.o = opts; this.F = opts.frame; this.fsegs = segsOf(this.F); this.p = [0, 0]; this.th = opts.th0; this.t = 0;
    this.mode = 'out'; this.goal = null; this.dirs = []; this.rsegs = []; this.walk = [[0, 0]]; this.walks = []; this.anch = []; this.anchR = [];
    this.newSeer(); this.f = [0, 0]; this.s = 0; this.D0 = opts.D0 || C.D0; this.gapmax = (opts.gapmax || 36) * Math.PI / 180;
  }
  newSeer() { this.seer = new B.Seer(P, this.o.bearing || 'bearing_s1', this.o.steer || 'steer_s1', C.N_EYE); }
  move(s) { s = Math.max(-1, Math.min(1, s)); this.s = s; this.th += C.TURN * s; const v = C.V0 * (1 - 0.7 * Math.abs(s));
    this.p = [this.p[0] + v * Math.cos(this.th), this.p[1] + v * Math.sin(this.th)]; this.t++; }
  pickGap() {
    let g = this.th;
    if (this.dirs.length) { const a = this.dirs.map(wrap).sort((x, y) => x - y); let bi = -1, bv = -1e9;
      for (let i = 0; i < a.length; i++) { const w = (i + 1 < a.length ? a[i + 1] : a[0] + TAU) - a[i], c = a[i] + w / 2, v = w + 1e-3 * Math.cos(c - this.th); if (v > bv) { bv = v; bi = i; g = c; } } }
    return [30 * Math.cos(g), 30 * Math.sin(g)];
  }
  widestGap() { const a = this.dirs.map(wrap).sort((x, y) => x - y); let m = 0; for (let i = 0; i < a.length; i++) m = Math.max(m, (i + 1 < a.length ? a[i + 1] : a[0] + TAU) - a[i]); return m; }
  foot() { let best = null, bd = 1e9; for (const s of this.fsegs) { const ex = s[2] - s[0], ey = s[3] - s[1]; let u = ((this.p[0] - s[0]) * ex + (this.p[1] - s[1]) * ey) / (ex * ex + ey * ey); u = Math.max(0, Math.min(1, u));
    const q = [s[0] + u * ex, s[1] + u * ey], d = Math.hypot(q[0] - this.p[0], q[1] - this.p[1]); if (d < bd) { bd = d; best = q; } } return best; }
  attach(q, p) {
    const dx = p[0] - q[0], dy = p[1] - q[1], hits = [];
    this.rsegs.forEach((r, i) => { const ex = r[2] - r[0], ey = r[3] - r[1], den = dx * ey - dy * ex; if (Math.abs(den) <= 1e-12) return;
      const wx = r[0] - q[0], wy = r[1] - q[1], t = (wx * ey - wy * ex) / den, u = (wx * dy - wy * dx) / den;
      if (t >= 0 && t < 1 && u >= 0 && u <= 1) hits.push([i, t]); });
    for (const [i, t] of hits) { if (this.anchR.length && this.anchR[this.anchR.length - 1] === i) continue; this.anch.push([q[0] + t * dx, q[1] + t * dy]); this.anchR.push(i); this.glued = { i, t: this.t }; }
  }
  threadSegs() { const c = this.anch.length > 3 ? this.anch.slice(0, -2) : []; return this.fsegs.concat(segsOf(c)); }
  step() {                                          // one tick; returns false when the web is done
    const N = C.N_EYE;
    if (this.mode === 'out') {
      if (!this.goal) this.goal = this.pickGap();
      this.eye = beaconEye(this.p, this.th, this.goal, N); this.move(this.seer.step(this.eye)); this.walk.push(this.p);
      if (!inside(this.p, this.F)) { this.walks.push(this.walk); this.rsegs.push([0, 0, this.p[0], this.p[1]]); this.dirs.push(Math.atan2(this.p[1], this.p[0])); this.th += Math.PI; this.mode = 'home'; this.newSeer(); this.goal = null; this.walk = []; }
    } else if (this.mode === 'home') {
      this.eye = hubEye(this.p, this.th, N); this.move(this.seer.step(this.eye)); this.walk.push(this.p);
      if (Math.hypot(this.p[0], this.p[1]) < 0.15) { this.newSeer(); this.walk = [this.p]; this.mode = this.widestGap() < this.gapmax ? 'toframe' : 'out'; }
    } else if (this.mode === 'toframe') {
      if (!this.goal) this.goal = this.pickGap();
      this.eye = beaconEye(this.p, this.th, this.goal, N); this.move(this.seer.step(this.eye)); this.walk.push(this.p);
      if (ray(this.p, this.th, this.fsegs, 10) < C.D0) { this.th += Math.PI / 2; this.tSpiral = this.t; this.mode = 'spiral'; this.anch.push(this.foot()); this.anchR.push(-1); this.walk = [this.p];
        this.keep = this.o.keeper === 'hand' ? null : new B.Keep(P, this.o.keeper); }
    } else if (this.mode === 'spiral') {
      this.f = feels(this.p, this.th, this.threadSegs()); const s = this.keep ? this.keep.step(this.f) : keepTeacher(this.f, this.D0);
      const q = this.p; this.move(s); this.walk.push(this.p);
      if (this.t - this.tSpiral > C.SETTLE) this.attach(q, this.p);
      if (Math.hypot(this.p[0], this.p[1]) < C.HUB_FREE || !inside(this.p, this.F)) { this.mode = 'done'; return false; }
    } else return false;
    if (this.t > 30000) { this.mode = 'stuck'; return false; }
    return true;
  }
}
function load(parts) { P = parts.parts; C = parts.consts; B.load(C); }
root.SPIDER = { load, Spider, frame, feels, keepTeacher, ray, get consts() { return C; } };
if (typeof module !== 'undefined') module.exports = root.SPIDER;
})(typeof window !== 'undefined' ? window : globalThis);
