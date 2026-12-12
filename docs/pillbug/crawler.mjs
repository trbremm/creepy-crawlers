// Generated from walk/web/sim.js by pillbug/build.py.
const C = { DT: 0.02, AMAX: 0.6, VA: 6.0, VH: 10.0, LEG: 1.0, BELLY: 30.0 };
const clip = (x, a, b) => Math.min(b, Math.max(a, x));

function solve3(A, b) {           // Gaussian elimination with partial pivoting, 3x3
  const M = A.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < 3; c++) {
    let p = c; for (let r = c + 1; r < 3; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
    [M[c], M[p]] = [M[p], M[c]];
    for (let r = c + 1; r < 3; r++) { const f = M[r][c] / M[c][c]; for (let k = c; k < 4; k++) M[r][k] -= f * M[c][k]; }
  }
  const x = [0, 0, 0];
  for (let r = 2; r >= 0; r--) { let s = M[r][3]; for (let k = r + 1; k < 3; k++) s -= M[r][k] * x[k]; x[r] = s / M[r][r]; }
  return x;
}

class Crawler {
  constructor(n = 6, width = 0.6) {
    this.n = n; const P = n / 2, length = 0.8 * (P - 1);
    this.side = []; this.hip = []; this.alive = [];
    for (let i = 0; i < n; i++) {
      const s = i % 2 === 0 ? 1 : -1, pr = Math.floor(i / 2);
      const hx = P === 1 ? 0 : length / 2 - pr * length / (P - 1);
      this.side.push(s); this.hip.push([hx, s * width / 2]); this.alive.push(true);
    }
    this.reset();
  }
  reset(a0) { this.pos = [0, 0]; this.th = 0; this.a = a0 ? a0.slice() : new Array(this.n).fill(0); this.h = new Array(this.n).fill(0); this.t = 0; this.belly = false; return this.obs([0, 0, 0], false); }
  feet() { return this.hip.map((p, i) => [p[0] + C.LEG * Math.sin(this.a[i]), p[1] + this.side[i] * C.LEG * Math.cos(this.a[i])]); }
  grip() { return this.h.map((h, i) => this.alive[i] ? clip((0.5 - h) / 0.2, 0, 1) : 0); }
  obs(v, belly) { const g = this.grip(); return { leg: this.a.map((a, i) => [a / C.AMAX, this.h[i] * 2 - 1, g[i]]), body: [v[0], v[1], v[2], belly ? 1 : 0] }; }
  step(act) {
    const n = this.n, a2 = [], h2 = [], u = [];
    const p = this.feet(), w = this.grip();
    for (let i = 0; i < n; i++) {
      const sa = clip(act[i][0], -1, 1), sh = clip(act[i][1], -1, 1);
      a2.push(clip(this.a[i] + C.VA * sa * C.DT, -C.AMAX, C.AMAX)); h2.push(clip(this.h[i] + C.VH * sh * C.DT, 0, 1));
      const adot = (a2[i] - this.a[i]) / C.DT;
      u.push([C.LEG * adot * Math.cos(this.a[i]), -this.side[i] * C.LEG * adot * Math.sin(this.a[i])]);
    }
    const st = p.filter((_, i) => w[i] > 0.5); let belly = true;
    if (st.length >= 3) {
      const ang = st.map(q => Math.atan2(q[1], q[0])).sort((x, y) => x - y); let g = 0;
      for (let k = 0; k < ang.length; k++) g = Math.max(g, (k + 1 < ang.length ? ang[k + 1] : ang[0] + 2 * Math.PI) - ang[k]);
      belly = g >= Math.PI;
    }
    const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], b = [0, 0, 0];
    for (let i = 0; i < n; i++) {
      const J = [-p[i][1], p[i][0]], wi = w[i];
      A[0][0] += wi; A[1][1] += wi; A[0][2] += wi * J[0]; A[1][2] += wi * J[1]; A[2][2] += wi * (J[0] * J[0] + J[1] * J[1]);
      b[0] -= wi * u[i][0]; b[1] -= wi * u[i][1]; b[2] -= wi * (J[0] * u[i][0] + J[1] * u[i][1]);
    }
    A[2][0] = A[0][2]; A[2][1] = A[1][2];
    for (let k = 0; k < 3; k++) A[k][k] += 1e-6 + (belly ? C.BELLY * (this.bscale ? this.n / 6 : 1) : 0);   // bscale: belly drag grows with leg count (laptop BELLYSCALE=1)
    const v = solve3(A, b), c = Math.cos(this.th), s = Math.sin(this.th);
    this.pos = [this.pos[0] + C.DT * (c * v[0] - s * v[1]), this.pos[1] + C.DT * (s * v[0] + c * v[1])];
    this.th += C.DT * v[2]; this.a = a2; this.h = h2; this.t++; this.belly = belly;
    return this.obs(v, belly);
  }
}

export { C, Crawler };
