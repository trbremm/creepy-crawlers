/* smell.js: food gives off a smell (owner, 2026-12-09: "should food give off a smell?" ... "do it").
   One smell field per floor of a floors.js world, on a 1 m grid over the floor's walkable cells, and a 1-D chain of cells along every
   stair, ramp and bridge, joined to the floors at its two ends. Each tick:
     sources   every food item puts Q into the cell under it;
     spread    each cell exchanges D x (neighbour - self) with its walkable neighbours (no flow over an edge, into a pond or a wall);
     fade      every cell loses LAM of its smell, so a smell reaches about L = sqrt(D / LAM) metres (12 m by default);
     wind      the field drifts with a slow wind made of two crossing waves (the landscape rule: moire for motion), so trails bend
               and pulse instead of lying as perfect rings.
   A link's chain carries smell up the stairs: a bug at a stair foot smells the floor above, with no special rule (the "window").
   No drawing; runs under node and in pages. Reading: at(A, x, y) for a floors.js walker A (its floor, or its link). */
(function (root) {
  'use strict';
  function make(F, o = {}) {
    o = Object.assign({ cell: 1, D: 0.2, L: 12, Q: 1, wind: 0.25, windK: 0.11, windW: 0.05, Lc: 0, foot: 1, patch: 0 }, o);
    const LAM = o.D / (o.L * o.L), LAMc = o.Lc ? o.D / (o.Lc * o.Lc) : LAM, h = o.cell, grids = [], chains = [];
    for (const r of F.regs) {
      const R = r.base ? Math.max(...r.rad) + 2 : r.R * 1.35 + 2, x0 = r.c[0] - R, y0 = r.c[1] - R, n = Math.ceil(2 * R / h) + 1;
      const m = new Uint8Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) m[i + j * n] = F.walkable(r, x0 + i * h, y0 + j * h) ? 1 : 0;
      const nb = new Uint8Array(n * n); for (let j = 1; j < n - 1; j++) for (let i = 1; i < n - 1; i++) { const k = i + j * n; if (m[k]) nb[k] = m[k - 1] + m[k + 1] + m[k - n] + m[k + n]; }
      grids.push({ r, x0, y0, n, m, nb, c: new Float32Array(n * n), t: new Float32Array(n * n) });
    }
    const cellOf = (G, x, y) => { const i = Math.round((x - G.x0) / h), j = Math.round((y - G.y0) / h); if (i < 1 || j < 1 || i >= G.n - 1 || j >= G.n - 1) return -1; const k = i + j * G.n; return G.m[k] ? k : -1; };
    const nearCell = (G, x, y) => { let k = cellOf(G, x, y); if (k >= 0) return k; for (let d = 1; d < 4 && k < 0; d++) for (const [dx, dy] of [[d, 0], [-d, 0], [0, d], [0, -d], [d, d], [-d, -d], [d, -d], [-d, d]]) { k = cellOf(G, x + dx * h, y + dy * h); if (k >= 0) return k; } return -1; };
    // a link's ends meet its floors over a patch of cells (radius o.patch m) round the foot: a stairwell opens onto the floor, not one point
    const footCells = (G, x, y) => { const k0 = nearCell(G, x, y); if (k0 < 0) return []; const out = [k0]; const R = Math.round(o.patch / h);
      for (let dj = -R; dj <= R; dj++) for (let di = -R; di <= R; di++) { if (!di && !dj || di * di + dj * dj > R * R) continue; const k = cellOf(G, x + di * h, y + dj * h); if (k >= 0) out.push(k); } return out; };
    for (const L of F.links) { const n = Math.max(2, Math.ceil(L.len / h)); chains.push({ L, n, c: new Float32Array(n), t: new Float32Array(n), ka: footCells(grids[L.a], L.from[0], L.from[1]), kb: footCells(grids[L.b], L.to[0], L.to[1]) }); }
    let T = 0;
    function step(food) {            // food: [[x, y, regionId], ...]
      T++;
      for (const f of food) { const G = grids[f[2]]; if (!G) continue; const k = nearCell(G, f[0], f[1]); if (k >= 0) G.c[k] += o.Q; }
      const wa = o.windW * T * 0.02, keep = 1 - LAM;
      for (const G of grids) { const { n, m, nb, c, t } = G;
        for (let j = 1; j < n - 1; j++) for (let i = 1; i < n - 1; i++) { const k = i + j * n; if (!m[k]) continue;
          let s = 0; if (m[k - 1]) s += c[k - 1]; if (m[k + 1]) s += c[k + 1]; if (m[k - n]) s += c[k - n]; if (m[k + n]) s += c[k + n];
          let v = c[k] + o.D * (s - nb[k] * c[k]);
          if (o.wind) {               // upwind drift with a wind of two crossing waves
            const x = G.x0 + i * h, y = G.y0 + j * h, wx = o.wind * Math.sin(o.windK * y + wa) , wy = o.wind * Math.sin(o.windK * 0.83 * x - 1.3 * wa), u = wx * 0.02 / h, w = wy * 0.02 / h;
            const cx = u > 0 ? (m[k - 1] ? c[k] - c[k - 1] : 0) : (m[k + 1] ? c[k + 1] - c[k] : 0), cy = w > 0 ? (m[k - n] ? c[k] - c[k - n] : 0) : (m[k + n] ? c[k + n] - c[k] : 0);
            v -= u * cx + w * cy; }
          t[k] = v * keep; }
        for (let k = 0; k < n * n; k++) c[k] = m[k] ? Math.max(0, t[k]) : 0; }
      const keepC = 1 - LAMc, mean = (G, ks) => ks.reduce((a, k) => a + G.c[k], 0) / ks.length;
      for (const C of chains) { const { n, c, t, ka, kb, L } = C, Ga = grids[L.a], Gb = grids[L.b];
        const ea = ka.length ? mean(Ga, ka) : c[0], eb = kb.length ? mean(Gb, kb) : c[n - 1], fk = o.D * o.foot;
        for (let i = 0; i < n; i++) { const l = i ? c[i - 1] : ea, r = i < n - 1 ? c[i + 1] : eb; let v = c[i] + o.D * (l + r - 2 * c[i]);
          if (i === 0) v += (fk - o.D) * (ea - c[0]); if (i === n - 1) v += (fk - o.D) * (eb - c[n - 1]); t[i] = v * keepC; }
        for (const k of ka) Ga.c[k] += fk * (c[0] - ea) / ka.length; for (const k of kb) Gb.c[k] += fk * (c[n - 1] - eb) / kb.length;   // what flows out of the chain lands on the patch (smell is kept)
        for (let i = 0; i < n; i++) c[i] = Math.max(0, t[i]); }
    }
    function atReg(id, x, y) { const G = grids[id]; if (!G) return 0; const fx = (x - G.x0) / h, fy = (y - G.y0) / h, i = Math.floor(fx), j = Math.floor(fy);
      if (i < 0 || j < 0 || i >= G.n - 1 || j >= G.n - 1) return 0; const u = fx - i, v = fy - j, k = i + j * G.n, c = G.c, m = G.m;
      let s = 0, w = 0; for (const [kk, ww] of [[k, (1 - u) * (1 - v)], [k + 1, u * (1 - v)], [k + G.n, (1 - u) * v], [k + G.n + 1, u * v]]) if (m[kk]) { s += c[kk] * ww; w += ww; }
      return w > 0 ? s / w : 0; }
    function atLink(L, x, y) { const C = chains[F.links.indexOf(L)], px = x - L.from[0], py = y - L.from[1], u = Math.max(0, Math.min(1, (px * L.ux + py * L.uy) / L.len)), f = u * (C.n - 1), i = Math.min(C.n - 2, Math.floor(f)), v = f - i;
      return C.c[i] * (1 - v) + C.c[i + 1] * v; }
    // what a walker smells at (x, y): its link's chain, or its floor (a falling walker smells nothing)
    const at = (A, x, y) => A.fall ? 0 : A.link ? atLink(A.link, x, y) : atReg(A.reg, x, y);
    return { step, at, atReg, atLink, grids, chains, o, LAM };
  }
  const api = { make };
  if (typeof module !== 'undefined') module.exports = api; else root.VivSmell = api;
})(typeof window !== 'undefined' ? window : globalThis);
