// Synthetic microscope view + "living rings" that correct a stale calibration.
// Camera image W x H (grey, 0..1). Two shapes in different planes:
//   pupil: the objective's aperture, fixed to the camera optics (bright, streaky, dark centre). Drifts slowly; a door bump
//          can shift the optics against the sensor by a little.
//   dish:  the rim of a sample dish on an XY/Z stage (double wall). Its image position follows the stage through a
//          calibration; a door bump shifts the camera against the stage, so the dish image moves while the stage
//          readout does not; Z changes defocus (blur), magnification, and a small sideways shift (stage axis not plumb).
// A calibration predicts both circles from the stage readout but knows nothing about bumps, drift, tilt or the true
// magnification change. Each living ring: N cells on a circle, one shared tiny rule per ring type.
(function (root) {
'use strict';
const W = 160, H = 120;
function rngf(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function gauss(r) { let u = 0; while (!u) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()); }
const sm = (x, s) => 1 / (1 + Math.exp(-x / Math.max(0.35, s)));          // soft step with blur width s (px)
const ridge = (x, s) => Math.exp(-0.5 * (x / Math.max(0.6, s)) ** 2);        // thin bright line blurred to width s

// ---- the true optical state of one frame ----
// st: { pupil: {x, y, r, blur}, dish: {x, y, r, blur}, glare: {a, w, k} | null, noise, seed }
function render(st, out) {
  const img = out || new Float32Array(W * H), P = st.pupil, D = st.dish, rn = rngf(st.seed || 1);
  const gl = st.glare;
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const x = i + 0.5, y = j + 0.5;
    let v = 0.06 + 0.04 * (1 - ((x - W / 2) ** 2 + (y - H / 2) ** 2) / (W * W / 2));        // dark field + vignette
    // dish: double wall (outer rim at r, inner at r - 3.2), a little brighter inside
    let dd, sd = D.blur;
    if (D.Hinv) { const q = D.Hinv, w = q[6] * x + q[7] * y + q[8], u = (q[0] * x + q[1] * y + q[2]) / w, v = (q[3] * x + q[4] * y + q[5]) / w;
      dd = Math.hypot(u - D.sx, v - D.sy) * D.pxPerUnit; }                  // distance measured on the stage plane, in image px
    else dd = Math.hypot(x - D.x, y - D.y);
    v += 0.05 * (1 - sm(dd - D.r, sd)) + 0.32 * ridge(dd - D.r, sd) + 0.2 * ridge(dd - (D.r - 3.2), sd);
    if (gl) { const a = Math.atan2(y - D.y, x - D.x), da = Math.atan2(Math.sin(a - gl.a), Math.cos(a - gl.a)); v += gl.k * Math.exp(-0.5 * (da / gl.w) ** 2) * ridge(dd - D.r + 1, sd + 1.5); }
    // pupil: bright lens disc with radial streaks and a dark centre, fixed to the optics
    const dp = Math.hypot(x - P.x, y - P.y), ap = Math.atan2(y - P.y, x - P.x), sp = P.blur, inP = 1 - sm(dp - P.r, sp);
    const streak = 0.09 * Math.sin(9 * ap + 1.3) + 0.06 * Math.sin(23 * ap) + 0.05 * Math.sin(dp * 0.9);
    v += inP * (0.28 + streak) * (0.55 + 0.45 * sm(dp - 0.38 * P.r, 1.2)) + 0.12 * ridge(dp - P.r, sp);
    img[j * W + i] = Math.max(0, Math.min(1, v + st.noise * gauss(rn)));
  }
  return img;
}
function sample(img, x, y) {                     // bilinear, clamped
  x -= 0.5; y -= 0.5; const i = Math.max(0, Math.min(W - 2, Math.floor(x))), j = Math.max(0, Math.min(H - 2, Math.floor(y))), fx = Math.max(0, Math.min(1, x - i)), fy = Math.max(0, Math.min(1, y - j));
  const a = img[j * W + i], b = img[j * W + i + 1], c = img[(j + 1) * W + i], d = img[(j + 1) * W + i + 1];
  return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy;
}

// ---- the living ring ----
// Rule (shared by every cell of a ring): inputs = 9 intensities along the cell's own radial line (offsets -4..+4 px,
// normalised by their own mean and spread), the gap to its two neighbours' average radius, its current confidence, bias.
// Hidden 8 tanh units; outputs: radial step (up to +-2 px) and confidence (0..1). 12*8 + 9*2 = 114 numbers.
const NI = 12, NH = 8, NPAR = NI * NH + (NH + 1) * 2, OFFS = [-4, -3, -2, -1, 0, 1, 2, 3, 4];
class Ring {
  constructor(n = 32) { this.n = n; }
  start(cx, cy, r) { this.cx = cx; this.cy = cy; this.R = r; this.off = new Float64Array(this.n); this.conf = new Float64Array(this.n).fill(0.5); this.lastStep = new Float64Array(this.n); }
  pts() { const out = []; for (let i = 0; i < this.n; i++) { const a = 2 * Math.PI * i / this.n, r = this.R + this.off[i]; out.push([this.cx + r * Math.cos(a), this.cy + r * Math.sin(a)]); } return out; }
  step(img, th, opt = {}) {
    const n = this.n, x = new Float64Array(NI), steps = new Float64Array(n), confs = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const a = 2 * Math.PI * i / n, ca = Math.cos(a), sa = Math.sin(a), r = this.R + this.off[i];
      let m = 0; for (let k = 0; k < 9; k++) { x[k] = sample(img, this.cx + (r + OFFS[k]) * ca, this.cy + (r + OFFS[k]) * sa); m += x[k]; }
      m /= 9; let s = 0; for (let k = 0; k < 9; k++) s += (x[k] - m) ** 2; s = Math.sqrt(s / 9) + 0.02; for (let k = 0; k < 9; k++) x[k] = (x[k] - m) / s;
      const nb = (this.off[(i + n - 1) % n] + this.off[(i + 1) % n]) / 2 - this.off[i];
      x[9] = opt.noNeighbours ? 0 : Math.max(-3, Math.min(3, nb / 2)); x[10] = this.conf[i]; x[11] = 1;
      let o0 = th[NI * NH + NH], o1 = th[NI * NH + 2 * NH + 1];
      for (let h = 0; h < NH; h++) { let z = 0; for (let k = 0; k < NI; k++) z += th[h * NI + k] * x[k]; z = Math.tanh(z); o0 += th[NI * NH + h] * z; o1 += th[NI * NH + NH + 1 + h] * z; }
      steps[i] = 2 * Math.tanh(o0); confs[i] = 1 / (1 + Math.exp(-o1));
    }
    for (let i = 0; i < n; i++) { this.off[i] += steps[i]; this.conf[i] = opt.noConfidence ? 1 : confs[i]; this.lastStep[i] = steps[i]; }
    this.refit();
  }
  refit() {                                        // weighted algebraic circle fit (Kasa); cells keep their residuals
    const P = this.pts(), w = Array.from(this.conf, c => c + 1e-3); let sw = 0, mx = 0, my = 0;
    for (let i = 0; i < this.n; i++) { sw += w[i]; mx += w[i] * P[i][0]; my += w[i] * P[i][1]; } mx /= sw; my /= sw;
    let suu = 0, svv = 0, suv = 0, suuu = 0, svvv = 0, suvv = 0, svuu = 0;
    for (let i = 0; i < this.n; i++) { const u = P[i][0] - mx, v = P[i][1] - my, q = w[i]; suu += q * u * u; svv += q * v * v; suv += q * u * v; suuu += q * u * u * u; svvv += q * v * v * v; suvv += q * u * v * v; svuu += q * v * u * u; }
    const det = suu * svv - suv * suv; if (Math.abs(det) < 1e-9) return;
    const b1 = 0.5 * (suuu + suvv), b2 = 0.5 * (svvv + svuu), uc = (b1 * svv - b2 * suv) / det, vc = (suu * b2 - suv * b1) / det;
    const cx = mx + uc, cy = my + vc, R = Math.sqrt(uc * uc + vc * vc + (suu + svv) / sw);
    if (!isFinite(R) || R < 3 || R > 200) return;
    // re-express every cell around the new centre: its radius along its own angle, minus the new mean radius
    const newOff = new Float64Array(this.n);
    for (let i = 0; i < this.n; i++) { const a = 2 * Math.PI * i / this.n, ca = Math.cos(a), sa = Math.sin(a), dx = P[i][0] - cx, dy = P[i][1] - cy; newOff[i] = dx * ca + dy * sa - R; }
    for (let i = 0; i < this.n; i++) newOff[i] = Math.max(-6, Math.min(6, newOff[i] * 0.85));     // residuals decay: the ring stays a ring
    this.cx = cx; this.cy = cy; this.R = R; this.off = newOff;
  }
}

// ---- the world: stage, Z, door bumps, drift, and the calibration that ignores them ----
class World {
  constructor(seed = 1) {
    this.r = rngf(seed); this.t = 0;
    this.stage = { x: 0, y: 0, z: 0 }; this.goal = { x: 0, y: 0, z: 0 };
    this.cam = { x: 0, y: 0 };      // camera vs stage (door bumps, slow drift): moves the dish image
    this.opt = { x: 0, y: 0 };      // optics vs sensor: moves the pupil image a little
    this.tiltX = 0.9; this.tiltY = -0.6;   // px of sideways image shift per unit Z (stage axis not plumb); unknown to calibration
    this.magPerZ = 0.035;           // true radius change per unit Z; the calibration believes 0.02
    this.glare = null; this.seed = 1;
  }
  bump(k = 1) { const r = this.r; this.cam.x += gauss(r) * 2.2 * k; this.cam.y += gauss(r) * 2.2 * k; this.opt.x += gauss(r) * 0.8 * k; this.opt.y += gauss(r) * 0.8 * k; }
  tick(dt = 1) {
    const r = this.r; this.t += dt;
    for (const k of ['x', 'y', 'z']) this.stage[k] += (this.goal[k] - this.stage[k]) * 0.08 * dt;
    this.cam.x += 0.01 * gauss(r) * dt; this.cam.y += 0.01 * gauss(r) * dt; this.opt.x += 0.004 * gauss(r) * dt; this.opt.y += 0.004 * gauss(r) * dt;
  }
  state(noise = 0.03) {                            // the truth that the camera sees
    const s = this.stage, zf = s.z;
    return {
      pupil: { x: 80 + this.opt.x, y: 60 + this.opt.y, r: 22, blur: 1.0 },
      dish: { x: 80 + s.x + this.cam.x + this.tiltX * zf, y: 60 + s.y + this.cam.y + this.tiltY * zf, r: 44 * (1 + this.magPerZ * zf), blur: 0.8 + 1.6 * Math.abs(zf) },
      glare: this.glare, noise, seed: (this.seed = (this.seed * 1664525 + 1013904223) >>> 0)
    };
  }
  calib() {                                       // what the stored calibration predicts from the stage readout
    const s = this.stage; return { pupil: { x: 80, y: 60, r: 22 }, dish: { x: 80 + s.x, y: 60 + s.y, r: 44 * (1 + 0.02 * s.z) } };
  }
}

// ---- random training scenes: calibrations that are off by bumps, drift, tilt and magnification ----
function randomScene(r) {
  const z = (r() * 2 - 1) * 1.6, sx = (r() * 2 - 1) * 12, sy = (r() * 2 - 1) * 8;
  const cam = [gauss(r) * 3.5, gauss(r) * 3.5], opt = [gauss(r) * 1.5, gauss(r) * 1.5];
  const st = {
    pupil: { x: 80 + opt[0], y: 60 + opt[1], r: 22 * (1 + gauss(r) * 0.02), blur: 0.7 + r() * 0.8 },
    dish: { x: 80 + sx + cam[0] + 0.9 * z, y: 60 + sy + cam[1] - 0.6 * z, r: 44 * (1 + 0.035 * z), blur: 0.8 + 1.6 * Math.abs(z) },
    glare: r() < 0.5 ? { a: r() * 2 * Math.PI, w: 0.2 + r() * 0.4, k: 0.4 + r() * 0.5 } : null, noise: 0.015 + r() * 0.04, seed: (r() * 1e9) >>> 0
  };
  // the prior: the stored calibration applied to the (precise) stage readout. Its errors come only from what it does not
  // know: camera bumps and drift, optics drift, the stage's Z tilt and the true magnification change with Z.
  const cal = { pupil: { x: 80, y: 60, r: 22 }, dish: { x: 80 + sx, y: 60 + sy, r: 44 * (1 + 0.02 * z) } };
  return { st, cal };
}


// ---------- homographies (row-major 3x3) ----------
const Hm = {
  apply(H, x, y) { const w = H[6] * x + H[7] * y + H[8]; return [(H[0] * x + H[1] * y + H[2]) / w, (H[3] * x + H[4] * y + H[5]) / w]; },
  mul(A, B) { const C = new Array(9).fill(0); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) C[3 * i + j] += A[3 * i + k] * B[3 * k + j]; return C; },
  inv(M) { const [a, b, c, d, e, f, g, h, i] = M, A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g, det = a * A + b * B + c * C;
    return [A / det, -(b * i - c * h) / det, (b * f - c * e) / det, B / det, (a * i - c * g) / det, -(a * f - c * d) / det, C / det, -(a * h - b * g) / det, (a * e - b * d) / det]; },
  sim(a, b, tx, ty) { return [a, -b, tx, b, a, ty, 0, 0, 1]; },              // x' = a x - b y + tx, y' = b x + a y + ty
  about(M, cx, cy) { return Hm.mul(Hm.mul([1, 0, cx, 0, 1, cy, 0, 0, 1], M), [1, 0, -cx, 0, 1, -cy, 0, 0, 1]); }
};
// the stored calibration: stage units -> image px, with a little rotation, shear and perspective (as a real fit would have)
const H_STORED = (() => { const s = 4.0, th = 1.6 * Math.PI / 180, sh = 0.015;
  return [s * Math.cos(th), -s * Math.sin(th) + s * sh, 80, s * Math.sin(th), s * Math.cos(th), 60, 0.0012, -0.0008, 1]; })();

// ---------- contour ring: cells on a predicted contour, moving along its normals; fits a similarity transform ----------
class ContourRing {
  constructor(n = 32) { this.n = n; }
  start(q, cx, cy) {                // q: n predicted contour points (image px), (cx, cy): predicted centre
    this.q = q.map(p => p.slice()); this.c0 = [cx, cy]; const n = this.n;
    this.nrm = q.map((p, i) => { const a = q[(i + n - 1) % n], b = q[(i + 1) % n], tx = b[0] - a[0], ty = b[1] - a[1], L = Math.hypot(tx, ty) || 1; let nx = ty / L, ny = -tx / L;
      if (nx * (p[0] - cx) + ny * (p[1] - cy) < 0) { nx = -nx; ny = -ny; } return [nx, ny]; });
    this.T = [1, 0, 0, 0]; this.off = new Float64Array(n); this.conf = new Float64Array(n).fill(0.5); this.update();
  }
  tf(p) { const [a, b, tx, ty] = this.T; return [a * p[0] - b * p[1] + tx, b * p[0] + a * p[1] + ty]; }
  tn(v) { const [a, b] = this.T, L = Math.hypot(a, b); return [(a * v[0] - b * v[1]) / L, (b * v[0] + a * v[1]) / L]; }
  update() { const c = this.tf(this.c0), L = Math.hypot(this.T[0], this.T[1]); this.cx = c[0]; this.cy = c[1]; this.scale = L; }
  pts() { return this.q.map((p, i) => { const b = this.tf(p), m = this.tn(this.nrm[i]); return [b[0] + this.off[i] * m[0], b[1] + this.off[i] * m[1]]; }); }
  step(img, th, opt = {}) {
    const n = this.n, x = new Float64Array(NI), P = this.pts(), st = new Float64Array(n), cf = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const m = this.tn(this.nrm[i]); let mean = 0;
      for (let k = 0; k < 9; k++) { x[k] = sample(img, P[i][0] + OFFS[k] * m[0], P[i][1] + OFFS[k] * m[1]); mean += x[k]; }
      mean /= 9; let s = 0; for (let k = 0; k < 9; k++) s += (x[k] - mean) ** 2; s = Math.sqrt(s / 9) + 0.02; for (let k = 0; k < 9; k++) x[k] = (x[k] - mean) / s;
      const nb = (this.off[(i + n - 1) % n] + this.off[(i + 1) % n]) / 2 - this.off[i];
      x[9] = opt.noNeighbours ? 0 : Math.max(-3, Math.min(3, nb / 2)); x[10] = this.conf[i]; x[11] = 1;
      let o0 = th[NI * NH + NH], o1 = th[NI * NH + 2 * NH + 1];
      for (let h = 0; h < NH; h++) { let z = 0; for (let k = 0; k < NI; k++) z += th[h * NI + k] * x[k]; z = Math.tanh(z); o0 += th[NI * NH + h] * z; o1 += th[NI * NH + NH + 1 + h] * z; }
      st[i] = 2 * Math.tanh(o0); cf[i] = 1 / (1 + Math.exp(-o1));
    }
    for (let i = 0; i < n; i++) { this.off[i] += st[i]; this.conf[i] = opt.noConfidence ? 1 : cf[i]; }
    this.refit();
  }
  refit() {                          // weighted least squares similarity mapping predicted points q_i onto the cells
    const P = this.pts(), w = Array.from(this.conf, c => c + 1e-3), n = this.n; let sw = 0, qx = 0, qy = 0, px = 0, py = 0;
    for (let i = 0; i < n; i++) { sw += w[i]; qx += w[i] * this.q[i][0]; qy += w[i] * this.q[i][1]; px += w[i] * P[i][0]; py += w[i] * P[i][1]; }
    qx /= sw; qy /= sw; px /= sw; py /= sw; let sxx = 0, sab = 0, sba = 0;
    for (let i = 0; i < n; i++) { const ux = this.q[i][0] - qx, uy = this.q[i][1] - qy, vx = P[i][0] - px, vy = P[i][1] - py; sxx += w[i] * (ux * ux + uy * uy); sab += w[i] * (ux * vx + uy * vy); sba += w[i] * (ux * vy - uy * vx); }
    const a = sab / sxx, b = sba / sxx; if (!isFinite(a) || Math.hypot(a, b) < 0.5 || Math.hypot(a, b) > 2) return;
    const T = [a, b, px - (a * qx - b * qy), py - (b * qx + a * qy)];
    const newOff = new Float64Array(n); this.T = T;
    for (let i = 0; i < n; i++) { const base = this.tf(this.q[i]), m = this.tn(this.nrm[i]); newOff[i] = Math.max(-6, Math.min(6, ((P[i][0] - base[0]) * m[0] + (P[i][1] - base[1]) * m[1]) * 0.85)); }
    this.off = newOff; this.update();
  }
}
function circlePts(n, cx, cy, r, H) { const out = []; for (let i = 0; i < n; i++) { const a = 2 * Math.PI * i / n, u = cx + r * Math.cos(a), v = cy + r * Math.sin(a); out.push(H ? Hm.apply(H, u, v) : [u, v]); } return out; }

// ---------- world with a homography: dish on a precise stage, camera that gets bumped ----------
// truth: image = D . H_stored . stage, where D is a small drift transform about the image centre (bumps: shift + tiny rotation
// + tiny scale). Z range is small (+-0.1 units, about 200 um): it only changes focus (blur) and magnification by up to 0.3%.
class HWorld {
  constructor(seed = 1, H = H_STORED, img = { cx: 80, cy: 60 }) {
    this.r = rngf(seed); this.t = 0; this.setH(H, img); this.stage = { x: this.s0[0], y: this.s0[1], z: 0 }; this.goal = { ...this.stage };
    this.D = [1, 0, 0, 0]; this.opt = { x: 0, y: 0 }; this.glare = null; this.seed = 1;
  }
  setH(H, img) { this.H = H.slice(); this.Hinv = Hm.inv(H); this.img = img; const c = Hm.apply(this.Hinv, img.cx, img.cy); this.s0 = c;
    const p = Hm.apply(this.Hinv, img.cx + 1, img.cy); this.pxPerUnit = 1 / Math.hypot(p[0] - c[0], p[1] - c[1]); this.rDish = 44 / this.pxPerUnit; }
  bump(k = 1) { const r = this.r, [a, b, tx, ty] = this.D, dth = gauss(r) * 0.004 * k, ds = gauss(r) * 0.002 * k, a2 = (1 + ds) * Math.cos(dth), b2 = (1 + ds) * Math.sin(dth);
    this.D = [a2 * a - b2 * b, a2 * b + b2 * a, a2 * tx - b2 * ty + gauss(r) * 2.4 * k, b2 * tx + a2 * ty + gauss(r) * 2.4 * k]; this.opt.x += gauss(r) * 0.7 * k; this.opt.y += gauss(r) * 0.7 * k; }
  tick() { const r = this.r; this.t++; for (const k of ['x', 'y', 'z']) this.stage[k] += (this.goal[k] - this.stage[k]) * 0.08; this.D[2] += 0.008 * gauss(r); this.D[3] += 0.008 * gauss(r); }
  Dfull() { return Hm.about(Hm.sim(...this.D), this.img.cx, this.img.cy); }   // drift acts about the image centre
  Htrue() { return Hm.mul(this.Dfull(), this.H); }
  state(noise = 0.03) {
    const s = this.stage, Ht = this.Htrue(), c = Hm.apply(Ht, s.x, s.y), mag = 1 + 0.03 * s.z;
    return { pupil: { x: 80 + this.opt.x, y: 60 + this.opt.y, r: 22, blur: 1.0 },
      dish: { x: c[0], y: c[1], r: this.rDish * this.pxPerUnit * Math.hypot(this.D[0], this.D[1]) * mag, blur: 0.8 + 8 * Math.abs(s.z), Hinv: Hm.inv(Ht), sx: s.x, sy: s.y, pxPerUnit: this.pxPerUnit * Math.hypot(this.D[0], this.D[1]) * mag, rStage: this.rDish },
      glare: this.glare, noise, seed: (this.seed = (this.seed * 1664525 + 1013904223) >>> 0) };
  }
}
// training scenes for contour rings: a random homography near H_STORED, random drift, random stage position
function randomHScene(r) {
  const w = new HWorld((r() * 1e9) >>> 0); w.stage.x = w.s0[0] + (r() * 2 - 1) * 3; w.stage.y = w.s0[1] + (r() * 2 - 1) * 2; w.stage.z = (r() * 2 - 1) * 0.1;
  w.bump(1.4); w.opt.x = gauss(r) * 1.5; w.opt.y = gauss(r) * 1.5; w.glare = r() < 0.5 ? { a: r() * 2 * Math.PI, w: 0.2 + r() * 0.4, k: 0.4 + r() * 0.5 } : null;
  const st = w.state(0.015 + r() * 0.04);
  const pred = { dish: circlePts(32, w.stage.x, w.stage.y, w.rDish, w.H), dishC: Hm.apply(w.H, w.stage.x, w.stage.y), pupil: circlePts(32, 80, 60, 22), pupilC: [80, 60] };
  return { st, pred, w };
}
root.RingSim2 = { Hm, H_STORED, ContourRing, HWorld, circlePts, randomHScene };

root.RingSim = { W, H, render, sample, Ring, World, randomScene, rngf, gauss, NPAR };
if (typeof module !== 'undefined') module.exports = Object.assign({}, root.RingSim, root.RingSim2);
})(typeof window !== 'undefined' ? window : globalThis);
