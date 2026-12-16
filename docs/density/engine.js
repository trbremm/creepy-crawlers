// Density toy engine: the arrow adder [field a | part | field b] on point clouds of any density, with the link rule of
// library/fieldpart.py CloudStrip (averaged links, field rings at even angles). Shelf part = 16 fixed neurons (thinned below 1x by keeping a
// random share, copied above); field part = smooth functions of angle sampled afresh. Replayed against Python (density_parts.js .replay).
(function (root) {
  'use strict';
  function rng(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
  function gauss(r) { let u = 0, v = 0; while (u === 0) u = r(); v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  const sig = x => 1 / (1 + Math.exp(-x));

  function fieldSample(f, n, r) {           // FieldPart.sample: per sheet, ns points at even angles with a random rotation
    const out = [], ns = Math.max(1, Math.round(n / f.L)), nc = 2 * f.H + 1;
    for (let l = 0; l < f.L; l++) {
      const off = r() * 2 * Math.PI;
      for (let k = 0; k < ns; k++) {
        const th = off + 2 * Math.PI * k / ns, t = th - f.phi[l]; const ph = [1];
        for (let h = 1; h <= f.H; h++) ph.push(Math.cos(h * t), Math.sin(h * t));
        let a = 0, z = 0, b = 0; for (let c = 0; c < nc; c++) { a += ph[c] * f.rc[l * nc + c]; z += ph[c] * f.zc[l * nc + c]; b += ph[c] * f.bc[l * nc + c]; }
        out.push({ th, r: Math.min(0.98, Math.max(0.02, sig(a))), z: sig(z), base: b });
      }
    }
    return out;
  }

  // kind 'shelf' | 'field'; part params from density_parts.js; m density; seed
  function cloud(kind, P, m, seed, K) {
    const r = rng(seed), pts = [], nEven = Math.max(1, Math.round(K * m));
    for (let s = 0; s < 3; s++) {
      let raw = [];
      if (s !== 1) { const off = r() * 2 * Math.PI; for (let k = 0; k < nEven; k++) raw.push({ th: off + 2 * Math.PI * k / nEven, r: 0.6, z: 0.5, base: 0, id: -1 }); }
      else if (kind === 'field') raw = fieldSample(P, K * m, r).map(q => Object.assign(q, { id: -1 }));
      else {
        let idx = [];
        if (m >= 1) { for (let k = 0; k < K; k++) for (let c = 0; c < Math.round(m); c++) idx.push(k); }
        else { const all = [...Array(K).keys()]; for (let i = K - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [all[i], all[j]] = [all[j], all[i]]; } idx = all.slice(0, Math.max(1, Math.round(m * K))).sort((a, b) => a - b); }
        raw = idx.map(k => ({ th: P.th[k], r: P.r[k], z: P.z[k], base: P.base[k], id: k }));
      }
      for (const q of raw) pts.push({ s, th: q.th, x: q.r * Math.cos(q.th) + 0.05 * gauss(r), y: q.r * Math.sin(q.th) + 0.05 * gauss(r), z: s + q.z + 0.05 * gauss(r), base: q.base, id: q.id });
    }
    return pts;
  }

  function Strip(pts, P, C) {
    const N = pts.length, cnt = [0, 0, 0]; for (const q of pts) cnt[q.s]++;
    const W = new Float32Array(N * N);
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
      if (i === j) continue; const a = pts[i], b = pts[j]; if (Math.abs(a.s - b.s) > 2) continue;
      const dz = b.z - a.z, d = Math.sqrt((b.x - a.x) ** 2 + (b.y - a.y) ** 2 + dz * dz + 1e-9);
      let win = 1 - (d / C.REACH) ** 2; if (win <= 0) continue; win *= win;
      let w = 0; for (let c = 0; c < 4; c++) { const bd = win * Math.exp(-(((d - C.CENTRES[c]) / C.BW) ** 2)); w += bd * P.B[c] + bd * P.G[c] * dz / d; }
      W[i * N + j] = w / (cnt[b.s] / C.K);
    }
    this.pts = pts; this.N = N; this.W = W; this.cnt = cnt; this.P = P; this.C = C; this.h = new Float32Array(N);
    this.A = pts.map(q => q.s === 1 ? P.A : 0);
  }
  Strip.prototype.attach = function (Slice) {
    this.drive = new Float64Array(this.N);
    this.layer = new Slice(this.pts.filter(q => q.s === 1), this.cnt[0]);
  };
  Strip.prototype.step = function (a, b) {
    const { N, W, pts, C } = this, h = this.h, hn = new Float32Array(N);
    if (this.layer) this.layer.advance(h, this.drive);
    for (let i = 0; i < N; i++) {
      const q = pts[i];
      if (q.s === 0) { hn[i] = a[0] * Math.cos(q.th) + a[1] * Math.sin(q.th); continue; }
      if (q.s === 2) { hn[i] = b[0] * Math.cos(q.th) + b[1] * Math.sin(q.th); continue; }
      let dr = 0; const row = i * N; for (let j = 0; j < N; j++) dr += W[row + j] * h[j];
      hn[i] = (1 - C.ALPHA) * h[i] + C.ALPHA * Math.tanh(this.A[i] * h[i] + dr + q.base + (this.drive ? this.drive[i] : 0));
    }
    this.h = hn; return this.arrow(1);
  };
  Strip.prototype.arrow = function (s) {
    let x = 0, y = 0; const n = this.cnt[s];
    this.pts.forEach((q, i) => { if (q.s === s) { x += this.h[i] * Math.cos(q.th) * 2 / n; y += this.h[i] * Math.sin(q.th) * 2 / n; } }); return [x, y];
  };

  function replayCheck(D) {             // rebuild each exported cloud, drive it with the exported arrows, compare with Python
    const res = {};
    for (const kind of ['shelf', 'field']) {
      const R = D.replay[kind], P = D[kind][1]; const pts = R.pts.map(q => Object.assign({}, q));
      const st = new Strip(pts, P, D.consts); let err = 0;
      for (let t = 0; t < R.out.length; t++) { const o = st.step([R.a[2 * t], R.a[2 * t + 1]], [R.b[2 * t], R.b[2 * t + 1]]); err = Math.max(err, Math.abs(o[0] - R.out[t][0]), Math.abs(o[1] - R.out[t][1])); }
      res[kind] = err;
    }
    return res;
  }

  // drifting test arrows (as fly/sumcell.arrows_seq): held 3-30 ticks, half drifting
  function ArrowSource(seed, amax) {
    const r = rng(seed); let left = 0, ang = 0, mag = 0, wa = 0, wr = 0;
    this.next = () => {
      if (left <= 0) { left = 3 + Math.floor(r() * 28); ang = (r() * 2 - 1) * Math.PI; mag = r() * amax; if (r() < 0.5) { wa = (r() * 2 - 1) * 0.15; wr = (r() * 2 - 1) * 0.02; } else wa = wr = 0; }
      left--; ang += wa; mag = Math.min(amax, Math.max(0, mag + wr)); return [mag * Math.cos(ang), mag * Math.sin(ang)];
    };
  }

  root.DensityEngine = { rng, cloud, Strip, replayCheck, ArrowSource };
  if (typeof module !== 'undefined') module.exports = root.DensityEngine;
})(typeof window !== 'undefined' ? window : globalThis);
