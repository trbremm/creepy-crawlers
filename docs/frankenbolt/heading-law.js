/* The newborn's heading, read off the body (mendel/heading.py ported for the toy).
   Every spring is undirected in the body but read as a unit vector a_k written from
   its lower-numbered point to its higher-numbered point (or flipped by a sign s_k).
   A still newborn pushes every spring toward strain 1, so its heading is the angle
   of S = sum_k s_k a_k, bent a little by the ring port's one constant contact and by
   the frozen arrow part. Angles are command degrees (clockwise from +x). */
(function (root) {
  'use strict';
  const deg = v => ((-Math.atan2(v[1], v[0]) * 180 / Math.PI) % 360 + 360) % 360;

  function body(c, signs) {
    const n = c.bonds.length, A = [];
    for (let k = 0; k < n; k++) {
      const [i, j, L] = c.bonds[k], s = signs ? signs[k] : 1;
      A.push([s * (c.xyz[j][0] - c.xyz[i][0]) / L, s * (c.xyz[j][1] - c.xyz[i][1]) / L]);
    }
    return A;
  }

  function averaging(c) {             // M: a bond's 'around' = mean of mean bends at its two ends
    const n = c.bonds.length, np = c.xyz.length, inc = Array.from({ length: np }, () => []);
    c.bonds.forEach(([i, j], k) => { inc[i].push(k); inc[j].push(k); });
    const M = Array.from({ length: n }, () => new Float64Array(n));
    c.bonds.forEach(([i, j], k) => {
      for (const e of [i, j]) for (const m of inc[e]) M[k][m] += 0.5 / inc[e].length;
    });
    return M;
  }

  function inverse(B) {               // Gauss-Jordan, small dense matrices only
    const n = B.length, a = B.map((r, i) => { const x = new Float64Array(2 * n); x.set(r); x[n + i] = 1; return x; });
    for (let c = 0; c < n; c++) {
      let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(a[r][c]) > Math.abs(a[p][c])) p = r;
      [a[c], a[p]] = [a[p], a[c]];
      const d = a[c][c]; for (let k = 0; k < 2 * n; k++) a[c][k] /= d;
      for (let r = 0; r < n; r++) if (r !== c && a[r][c]) { const f = a[r][c]; for (let k = 0; k < 2 * n; k++) a[r][k] -= f * a[c][k]; }
    }
    return a.map(r => r.slice(n));
  }

  const cache = new WeakMap();
  function smoother(c) {              // K = [I + kappa (I - M)]^-1; independent of the spring signs
    if (cache.has(c)) return cache.get(c);
    const M = averaging(c), n = M.length, kappa = c.rho * c.mix / (1 - c.rho);
    const B = M.map((r, i) => r.map((v, j) => (i === j ? 1 + kappa : 0) - kappa * v));
    const out = { M, K: inverse(B), kappa }; cache.set(c, out); return out;
  }

  const sum = (A, w) => { let x = 0, y = 0; A.forEach((a, k) => { x += a[0] * w[k]; y += a[1] * w[k]; }); return [x, y]; };
  const mul = (K, v) => K.map(r => { let s = 0; for (let j = 0; j < v.length; j++) s += r[j] * v[j]; return s; });
  function push(c) { const r = new Float64Array(c.bonds.length).fill(1); r[c.contact[0]] += c.contact[1]; return r; }

  function birth(c, signs) {
    const A = body(c, signs), { K } = smoother(c), one = new Float64Array(A.length).fill(1), r = push(c);
    const S = sum(A, one), Ss = sum(A, mul(K, r));
    let total = 0; A.forEach(a => total += Math.hypot(a[0], a[1]));
    return { S, size: Math.hypot(...S), order: Math.hypot(...S) / total, bare: deg(S), first: deg(sum(A, r)), settled: deg(Ss), Ss, A };
  }

  function partStep(p, old, a) {
    const n = p.n, nxt = new Float64Array(n), { i, j, w } = p.W;
    for (let k = 0; k < i.length; k++) nxt[i[k]] += w[k] * old[j[k]];
    let x = 0, y = 0;
    for (let k = 0; k < n; k++) {
      nxt[k] = p.isf[k] ? a[0] * p.fa[k][0] + a[1] * p.fa[k][1]
        : (1 - p.alpha) * old[k] + p.alpha * Math.tanh(p.A[k] * old[k] + nxt[k] + p.base[k]);
      if (p.sl[k] === 1) { x += nxt[k] * p.rd[k][0]; y += nxt[k] * p.rd[k][1]; }
    }
    return [nxt, [x, y]];
  }

  function command(c, signs, steps = 20) {    // bend recurrence of a still newborn through the frozen part
    const A = body(c, signs), { M } = smoother(c), r = push(c), n = A.length;
    let b = new Float64Array(n), act = new Float64Array(c.part.n), arrow;
    const heading = [], speed = [];
    for (let s = 0; s < steps; s++) {
      const Mb = mul(M, b), nb = new Float64Array(n);
      for (let k = 0; k < n; k++) nb[k] = c.rho * ((1 - c.mix) * b[k] + c.mix * Mb[k]) + (1 - c.rho) * r[k];
      b = nb;
      const [x, y] = sum(A, b), sc = c.drive / Math.sqrt(x * x + y * y + 0.35);
      for (let t = 0; t < 2; t++) [act, arrow] = partStep(c.part, act, [x * sc, y * sc]);
      heading.push(deg(arrow)); speed.push(Math.hypot(...arrow));
    }
    return { heading, speed };
  }

  function trace(c, A, v, steps, dt) {        // closed-form habituation after `steps` of velocity v
    const q = Math.exp(-dt / c.renewal);
    return { q, t: A.map(a => {
      const m = Math.max(0, Math.tanh((a[0] * v[0] + a[1] * v[1]) / c.drive));
      const e = Math.exp(-dt * c.habituation * c.plasticity * m), f = (1 - e) / (1 - q * e);
      return f * (1 - Math.pow(q * e, steps));
    }) };
  }

  function experience(c, signs, move, seconds, after, dt = 0.1) {   // rings cut, quasi-static
    const A = body(c, signs), { K } = smoother(c), n = A.length;
    const v = [0.05 * Math.cos(move * Math.PI / 180), -0.05 * Math.sin(move * Math.PI / 180)];
    const { q, t } = trace(c, A, v, Math.round(seconds / dt), dt);
    const one = new Float64Array(n).fill(1), Ss = sum(A, mul(K, one)), T = sum(A, mul(K, t));
    const fade = Math.pow(q, Math.round(after / dt));
    return { hold: Math.hypot(...T) / Math.hypot(...Ss), during: deg([Ss[0] - T[0], Ss[1] - T[1]]),
             now: deg([Ss[0] - fade * T[0], Ss[1] - fade * T[1]]), T, Ss };
  }

  function design(c, target) {
    const A = body(c), g = [Math.cos(-target * Math.PI / 180), Math.sin(-target * Math.PI / 180)];
    return A.map(a => (a[0] * g[0] + a[1] * g[1] >= 0 ? 1 : -1));
  }

  function balance(c) {
    const A = body(c), order = A.map((a, k) => k).sort((p, q) => Math.hypot(...A[q]) - Math.hypot(...A[p]) || p - q);
    const s = new Array(A.length).fill(0); let S = [0, 0];
    for (const k of order) {
      const plus = Math.hypot(S[0] + A[k][0], S[1] + A[k][1]), minus = Math.hypot(S[0] - A[k][0], S[1] - A[k][1]);
      s[k] = plus <= minus ? 1 : -1; S = [S[0] + s[k] * A[k][0], S[1] + s[k] * A[k][1]];
    }
    return s;
  }

  const api = { deg, body, birth, command, experience, design, balance, smoother };
  if (typeof module !== 'undefined') module.exports = api; else root.HeadingLaw = api;
})(typeof window !== 'undefined' ? window : globalThis);
