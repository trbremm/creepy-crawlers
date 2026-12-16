/* vivarium.js: a world drawn as a small floating universe (owner, 2026-12-09: "I want to change the view of our toys to an isometric
   angle in 3D. The land one will become a vivarium and the water an aquarium ... this floating isolated universe like my painting").
   The owner's painting: a chunk of land with a tree on it, hanging in a brushed sky; dark soil underneath, roots, crumbs falling off.
   Here the same seen from above at the isometric angle, drawn with the pyrography kit (pyro.js): pale wood sky with brushed washes,
   the chunk's soil in burnt rings (one per layer, the front half outlined), stippling on the shadow side, hanging roots, falling crumbs,
   a waterfall that spills off the rim and never lands, a few small islets drifting round it, one of them upside down, and a big tree.

   Usage (the page owns the world and its projection):
     const isle = Vivarium.make({ rim: a => R(a), seed: 7, depth: 70 });   // rim(a): the chunk's edge at world angle a (metres)
     each frame, with V = { sc, ca, cb, W, H, CT, TT, RC, RS, UX, UY, dpr }   // the page's view: scale, camera (turned coordinates), tilt, turn
       Vivarium.sky(g, V, isle, t);     // screen space: the sky
       Vivarium.below(g, V, isle, t);   // screen space: islets behind, the chunk's underside, roots, waterfall, crumbs, the chunk's top (wood)
       ... the page draws its sea ring and land on top ...
       Vivarium.back(g, V, isle, t);    // screen space, after the sea: the tree when it stands at the back
       Vivarium.front(g, V, isle, t);   // screen space, last: the tree when it stands in front (faint), islets in front
   Ground point (x, y) at height z is drawn at a = RC x + RS y, b = -RS x + RC y:
       X = W/2 + sc (a - ca),  Y = H/2 - sc CT (b - cb + z TT).
   Drawing only: nothing here changes a simulation. */
(function () {
  'use strict';
  const hn = i => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); };
  const TAU = Math.PI * 2;
  const kits = new WeakMap();
  const kitOf = g => { let k = kits.get(g); if (!k) { k = window.Pyro.kit(g); kits.set(g, k); } return k; };
  const ink = a => window.Pyro.ink(a), tint = (n, a) => window.Pyro.tint(n, a);

  function proj(V, x, y, z) {
    const a = V.RC * x + V.RS * y, b = -V.RS * x + V.RC * y;
    return [V.W / 2 + V.sc * (a - V.ca), V.H / 2 - V.sc * V.CT * (b - V.cb + z * V.TT)];
  }
  const depth = (V, x, y) => -V.RS * x + V.RC * y;      // > 0: behind the middle, as seen

  function make(o) {
    const seed = o.seed ?? 7, NA = 120, D = o.depth ?? 70, K = 15;
    const rim = []; for (let i = 0; i < NA; i++) { const a = i / NA * TAU; rim.push(o.rim(a)); }
    const rimAt = a => { const f = ((a / TAU) % 1 + 1) % 1 * NA, i = Math.floor(f), u = f - i; return rim[i % NA] * (1 - u) + rim[(i + 1) % NA] * u; };
    // the underside: rings of soil, narrowing downwards into a lumpy point, each ring its own wobble (the lumps)
    const rings = [];
    for (let k = 0; k <= K; k++) {
      const s = k / K, z = -D * Math.pow(s, 1.15) - (k ? 2.5 : 0), base = Math.pow(1 - s, 0.62) * (1 - 0.03 * s), pts = [];
      for (let i = 0; i < NA; i++) { const a = i / NA * TAU, j = 1 + (0.05 + 0.32 * s) * (Math.sin(a * 3 + seed + k * 0.7) * 0.5 + Math.sin(a * 7 + k * 1.9 + seed * 2) * 0.3 + (hn(seed * 31 + k * 977 + i) - 0.5) * 0.6);
        const r = Math.max(0.5, rim[i] * base * j); pts.push([r * Math.cos(a), r * Math.sin(a)]); }
      rings.push({ z, pts, s });
    }
    // hanging lumps under the point
    const drips = []; for (let j = 0; j < 7; j++) { const a = hn(seed + j * 3.3) * TAU, d = (0.25 + 0.6 * hn(seed + j * 5.1)) * rimAt(a) * 0.45; drips.push({ x: d * Math.cos(a), y: d * Math.sin(a), z: -D * (0.55 + 0.25 * hn(seed + j * 7)), len: 6 + 14 * hn(seed + j * 9), r: 2 + 3 * hn(seed + j * 11) }); }
    // roots: start on a ring, hang down, sway a little
    const roots = []; for (let j = 0; j < 46; j++) { const k = 1 + Math.floor(hn(seed + j * 1.7) * 9), i = Math.floor(hn(seed + j * 2.9) * NA); roots.push({ k, i, len: 6 + 22 * hn(seed + j * 4.1) * (1 - k / 14), curl: (hn(seed + j * 6.3) - 0.5) * 1.6, ph: hn(seed + j * 8.7) * TAU, fork: hn(seed + j * 9.9) < 0.45 }); }
    // crumbs: each falls from a point of the underside, slowly (it is a dream), fades, and starts again
    const crumbs = []; for (let j = 0; j < 140; j++) { const k = Math.floor(hn(seed + j * 3.7) * (K - 1)), i = Math.floor(hn(seed + j * 5.9) * NA); crumbs.push({ k, i, L: 9 + 14 * hn(seed + j * 7.3), off: hn(seed + j * 1.1) * 30, fall: 25 + 50 * hn(seed + j * 2.3), r: 0.25 + 0.9 * Math.pow(hn(seed + j * 4.4), 2), drift: (hn(seed + j * 6.6) - 0.5) * 6, leaf: hn(seed + j * 8.8) < 0.3 }); }
    // the waterfall and the tree stand at the rim, on opposite sides
    const aw = hn(seed + 41) * TAU, at = aw + Math.PI * (0.75 + 0.5 * hn(seed + 43));
    // islets: small chunks drifting round the big one; one hangs upside down
    const islets = [];   // (the tree's own rock was here; owner 08:23: the tree is not needed)
    for (let j = 0; j < 5; j++) { const a = j / 5 * TAU + hn(seed + j * 13) * 0.8, R0 = rimAt(a); islets.push({ a, d: R0 * (1.32 + 0.4 * hn(seed + j * 17)), z: -14 + 40 * hn(seed + j * 19), r: 5 + 8 * hn(seed + j * 23), bob: 1.5 + 2 * hn(seed + j * 29), w: 0.004 + 0.006 * hn(seed + j * 31), inv: j === 2, tree: hn(seed + j * 37) < 0.5, seed: seed * 100 + j }); }
    return { seed, NA, D, K, rim, rimAt, rings, drips, roots, crumbs, aw, at, islets, sky: null };
  }

  // ---------- the sky: the board, brushed with soft washes in long diagonal strokes (as in the painting), a warm sweep up high ----------
  function skyCanvas(V, isle) {
    const w = Math.round(V.W * 2), h = Math.round(V.H), key = w + 'x' + h;
    if (isle.sky && isle.sky.key === key) return isle.sky.c;
    const c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d');
    q.drawImage(window.Pyro.board(w, h, isle.seed), 0, 0);
    const S = isle.seed * 7, stroke = (x, y, L, ang, wd, col) => { for (const dx of [-w, 0, w]) { q.save(); q.translate(x + dx, y); q.rotate(ang); q.fillStyle = col;
        for (let b = 0; b < 7; b++) { const yy = (b - 3) * wd / 7, l0 = L * (0.65 + 0.35 * hn(S + x + b)); q.globalAlpha = 0.5 + 0.5 * hn(S + y + b); q.fillRect(-l0 / 2 + (hn(S + b * 3 + x) - 0.5) * L * 0.2, yy, l0, wd / 9); }
        q.restore(); } };
    for (let i = 0; i < 260; i++) { const x = hn(S + i * 1.3) * w, y = hn(S + i * 2.1) * h, L = (0.08 + 0.18 * hn(S + i * 3.7)) * h * 1.6, ang = -0.55 + (hn(S + i * 4.9) - 0.5) * 0.35, wd = (0.03 + 0.06 * hn(S + i * 5.3)) * h;
      if (hn(S + i * 6.1) < 0.18) continue;                                                     // gaps of bare wood, like the painting's white
      stroke(x, y, L, ang, wd, tint(hn(S + i * 7.7) < 0.7 ? 'sea' : 'ash', 0.05 + 0.07 * hn(S + i * 8.3))); }
    for (let i = 0; i < 40; i++) { const x = w * (0.1 + 0.25 * hn(S + i * 9.1)) + (i % 2) * w / 2, y = h * (0.05 + 0.3 * hn(S + i * 9.7)); stroke(x, y, h * (0.2 + 0.3 * hn(S + i)), -0.25 + 0.2 * hn(S + i * 2), h * 0.04, tint(hn(S + i * 3) < 0.6 ? 'ochre' : 'moss', 0.05 + 0.05 * hn(S + i * 5))); }
    q.globalAlpha = 1; q.fillStyle = window.Pyro.ink(0.25);
    for (let i = 0; i < 900; i++) { const x = hn(S + i * 11.1) * w, y = hn(S + i * 12.7) * h; if (hn(S + i * 13.3) < 0.7) q.fillRect(x, y, 1.1, 1.1); }   // dust in the light
    isle.sky = { key, c }; return c;
  }
  function sky(g, V, isle, t) {
    const c = skyCanvas(V, isle), w = c.width, off = (((-V.rot ?? 0) / TAU * w) % w + w) % w;
    g.drawImage(c, -off, 0); g.drawImage(c, w - off, 0);
  }

  // ---------- one chunk of soil (the big island or an islet), drawn as the owner inks dark masses (the grave drawing): ----------
  // the silhouette filled pale, then each layer between two rings hatched, closer and crossed the deeper it lies and the further it
  // turns from the light (upper left); the rings' front halves are burnt as broken strata lines, and the top edge is a nervous contour.
  function chunk(g, V, isle, P, rings, ox, oy, oz, sk, inv, t) {
    const pr = (x, y, z) => proj(V, ox + x, oy + y, oz + (inv ? -z : z)), N = rings[0].pts.length, px = V.dpr;
    const S = rings.map(R => R.pts.map(p => pr(p[0], p[1], R.z)));
    const front = i => { const p = rings[0].pts[i]; return depth(V, p[0], p[1]) < 0; };
    let i0 = 0; for (let i = 0; i < N; i++) if (front(i) && !front((i + N - 1) % N)) { i0 = i; break; }
    const F = []; for (let j = 0; j < N; j++) { const i = (i0 + j) % N; if (!front(i)) break; F.push(i); }
    // silhouette: every ring filled, from the far end towards the top
    const order = inv ? rings.map((_, k) => k) : rings.map((_, k) => rings.length - 1 - k);
    for (const k of order) { g.beginPath(); S[k].forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = 'rgb(226,206,170)'; g.fill(); }
    if (F.length < 2) return;
    const off = poly => { let a = Infinity, b = Infinity, c = -Infinity, d = -Infinity; for (const p of poly) { if (p[0] < a) a = p[0]; if (p[0] > c) c = p[0]; if (p[1] < b) b = p[1]; if (p[1] > d) d = p[1]; } return c < 0 || a > V.W || d < 0 || b > V.H; };
    const big = Math.abs(S[0][F[0]][0] - S[0][F[F.length - 1]][0]) > 40 * px;
    // hatched layers, in sectors across the front
    const SEC = big ? 10 : 4, per = Math.max(1, Math.floor(F.length / SEC));
    for (let k = 0; k < rings.length - 1; k++) { const s = rings[k].s, s2 = rings[k + 1].s;
      if (s < 0.06) { const band = F.map(i => S[k][i]).concat(F.slice().reverse().map(i => S[k + 1][i])); g.beginPath(); band.forEach((q, j) => j ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = tint('moss', 0.3); g.fill(); continue; }   // the turf
      for (let c = 0; c * per < F.length - 1; c++) { const a = c * per, b = Math.min(F.length - 1, a + per), idx = F.slice(a, b + 1), mid = rings[0].pts[idx[idx.length >> 1]];
        const lit = Math.max(-1, Math.min(1, ((-0.6) * (V.RC * mid[0] + V.RS * mid[1]) + 0.3 * depth(V, mid[0], mid[1])) / (Math.hypot(mid[0], mid[1]) || 1)));   // > 0: turned to the light
        const dark = Math.max(0, Math.min(1, 0.25 + 0.75 * (s + s2) / 2 - 0.35 * lit));
        const band = idx.map(i => S[k][i]).concat(idx.slice().reverse().map(i => S[k + 1][i]));
        if (off(band)) continue; g.beginPath(); band.forEach((q, j) => j ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = tint('rust', 0.05 + 0.18 * dark); g.fill();
        P.hatchPoly(band, { gap: (big ? 9 - 6.5 * dark : 5 - 3 * dark) * px, ang: 1.35 + 0.25 * (hn(sk + k * 7 + c) - 0.5), cross: dark > 0.55 ? (dark - 0.55) * 2.2 : 0, a: 0.35 + 0.5 * dark, w: (0.7 + 0.4 * dark) * px, seed: sk + k * 101 + c * 13, broken: 0.35, view: [V.W, V.H] }); } }
    // strata: the front half of each ring, broken
    for (let k = 1; k < rings.length; k++) { if (hn(sk + k) < 0.35) continue; const pts = F.map(i => S[k][i]); P.line(pts, { w: 0.9 * px, a: 0.35 + 0.3 * rings[k].s, seed: sk + k, wob: 1.6, ends: false }); }
    // the outline: down the two sides and round the bottom, gone over twice
    const lo = []; for (let k = 0; k < rings.length; k++) lo.push(S[k][F[0]]); const ro = []; for (let k = 0; k < rings.length; k++) ro.push(S[k][F[F.length - 1]]);
    P.nervous(lo, { w: 1.3 * px, a: 0.85, seed: sk + 3, jit: 1.5 * px, ends: false }); P.nervous(ro, { w: 1.3 * px, a: 0.85, seed: sk + 5, jit: 1.5 * px, ends: false });
    P.nervous(F.map(i => S[0][i]), { w: (big ? 1.8 : 1.2) * px, a: 0.95, seed: sk + 7, jit: 1.2 * px, ends: false });
  }

  function roots(g, V, isle, P, t, front) {
    const lw = Math.max(0.6, Math.min(1.6, V.sc * 0.04)) * V.dpr / 2 + 0.3;
    for (const r of isle.roots) { const R = isle.rings[r.k], p = R.pts[r.i]; if ((depth(V, p[0], p[1]) < 0) !== front) continue;
      const pts = [], sw = Math.sin(t * 0.4 + r.ph) * 0.6; for (let j = 0; j <= 6; j++) { const u = j / 6, z = R.z - r.len * u, c = r.curl * u * u * 6 + sw * u * u * 2; pts.push(proj(V, p[0] * (1 + 0.02 * u) + c * -p[1] / 60, p[1] * (1 + 0.02 * u) + c * p[0] / 60, z)); }
      P.line(pts, { w: lw, a: 0.75, seed: r.i + r.k * 7, wob: 1.4 });
      if (r.fork) { const m = pts[3], e = pts[6]; P.line([m, [m[0] + (e[0] - m[0]) * 0.5 + (r.curl > 0 ? 1 : -1) * 8 * V.dpr, m[1] + (e[1] - m[1]) * 0.6]], { w: lw * 0.7, a: 0.6, seed: r.i + 3 }); } }
  }

  function waterfall(g, V, isle, P, t) {
    const a = isle.aw, R0 = isle.rimAt(a), x = R0 * Math.cos(a), y = R0 * Math.sin(a), ox = Math.cos(a), oy = Math.sin(a), H = isle.D * 0.9, n = 18;
    const L = [], Rt = [];
    for (let j = 0; j <= n; j++) { const u = j / n, out = 1.5 + 9 * Math.sqrt(u), wd = 2.2 + 3.5 * u, z = -H * u * u * 0.9 - H * 0.1 * u, cx = x + ox * out, cy = y + oy * out;
      L.push(proj(V, cx - oy * wd, cy + ox * wd, z)); Rt.push(proj(V, cx + oy * wd, cy - ox * wd, z)); }
    const grd = g.createLinearGradient(0, L[0][1], 0, L[n][1]); grd.addColorStop(0, tint('sea', 0.22)); grd.addColorStop(0.5, tint('sea', 0.1)); grd.addColorStop(1, tint('sea', 0));
    g.beginPath(); L.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); for (let i = n; i >= 0; i--) g.lineTo(Rt[i][0], Rt[i][1]); g.closePath(); g.fillStyle = grd; g.fill();
    // falling threads: dashes that slide down the sheet
    g.lineCap = 'round';
    for (let s = 0; s < 9; s++) { const v = (s + 0.5) / 9; g.strokeStyle = ink(0.35); g.lineWidth = 0.9 * V.dpr; g.setLineDash([10 * V.dpr, 14 * V.dpr]); g.lineDashOffset = -((t * 60 * V.dpr + s * 37) % (24 * V.dpr));
      g.beginPath(); for (let j = 0; j <= n; j++) { const q = [L[j][0] + (Rt[j][0] - L[j][0]) * v, L[j][1] + (Rt[j][1] - L[j][1]) * v]; j ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); } g.globalAlpha = 1 - 0.6 * Math.abs(v - 0.5); g.stroke(); }
    g.setLineDash([]); g.globalAlpha = 1;
    P.line(L.slice(0, Math.round(n * 0.7)), { w: 1.1 * V.dpr, a: 0.55, seed: 901, ends: false }); P.line(Rt.slice(0, Math.round(n * 0.7)), { w: 1.1 * V.dpr, a: 0.55, seed: 902, ends: false });
    // it never lands: the sheet frays into spray that drifts and fades
    const e = [(L[n][0] + Rt[n][0]) / 2, (L[n][1] + Rt[n][1]) / 2], wpx = Math.abs(Rt[n][0] - L[n][0]) + 10;
    for (let j = 0; j < 40; j++) { const ph = ((t * 0.25 + hn(j * 3.1)) % 1), xx = e[0] + (hn(j * 5.7) - 0.5) * wpx * (1 + ph), yy = e[1] - 30 * V.dpr + ph * 80 * V.dpr; g.fillStyle = tint('sea', 0.45 * (1 - ph)); g.beginPath(); g.arc(xx, yy, (1 + 1.5 * hn(j)) * V.dpr, 0, TAU); g.fill(); }
    P.smudge(e[0], e[1] + 10 * V.dpr, wpx * 0.9, wpx * 0.35, { tint: 'sea', a: 0.12 });
  }

  function crumbs(g, V, isle, P, t, front) {
    for (const c of isle.crumbs) { const R = isle.rings[c.k], p = R.pts[c.i]; if ((depth(V, p[0], p[1]) < 0) !== front) continue;
      const ph = ((t + c.off) % c.L) / c.L, z = R.z - c.fall * ph * ph, dx = c.drift * ph, q = proj(V, p[0] * 1.02 + dx, p[1] * 1.02, z), r = Math.max(0.8 * V.dpr, c.r * V.sc * 0.5), a = Math.min(1, ph * 8) * (1 - ph);
      if (c.leaf) { g.fillStyle = tint('ochre', 0.6 * a); g.beginPath(); g.ellipse(q[0], q[1], r * 1.4, r * 0.6, t * 1.5 + c.i, 0, TAU); g.fill(); }
      else { g.fillStyle = `rgba(226,200,160,${a})`; g.beginPath(); g.arc(q[0], q[1], r, 0, TAU); g.fill(); g.strokeStyle = ink(0.8 * a); g.lineWidth = Math.max(0.6, r * 0.3); g.stroke(); } }
  }

  // ---------- islets: little chunks, grass on top (or underneath, for the upside-down one), a tiny tree on some ----------
  const isletCache = new Map();
  function isletRings(I) {
    let r = isletCache.get(I.seed); if (r) return r; r = [];
    for (let k = 0; k <= 6; k++) { const s = k / 6, z = -I.r * 1.6 * Math.pow(s, 1.1), pts = [];
      for (let i = 0; i < 28; i++) { const a = i / 28 * TAU, j = 1 + (0.08 + 0.3 * s) * (hn(I.seed * 13 + k * 31 + i) - 0.5) * 1.6, rr = Math.max(0.3, I.r * Math.pow(1 - s, 0.6) * j); pts.push([rr * Math.cos(a), rr * Math.sin(a)]); }
      r.push({ z, pts, s }); }
    isletCache.set(I.seed, r); return r;
  }
  function isletPos(I, t) { const a = I.a + t * I.w; return [I.d * Math.cos(a), I.d * Math.sin(a), I.z + I.bob * Math.sin(t * 0.5 + I.seed)]; }
  function islet(g, V, isle, P, I, t) {
    const [x, y, z] = isletPos(I, t), rings = isletRings(I);
    chunk(g, V, isle, P, rings, x, y, z, I.seed, I.inv, t);
    const top = rings[0], S = top.pts.map(p => proj(V, x + p[0], y + p[1], z));
    g.beginPath(); S.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = 'rgb(236,220,186)'; g.fill(); g.fillStyle = tint('moss', 0.18); g.fill();
    P.line(S.concat([S[0]]), { w: 1.2 * V.dpr, a: 0.8, seed: I.seed, ends: false });
    if (I.big) { const a = I.a + t * I.w, R0 = isle.rimAt(a), m = proj(V, (R0 - 2) * Math.cos(a), (R0 - 2) * Math.sin(a), -6);   // roots strung across the gap
      for (let j = 0; j < 7; j++) { const q = proj(V, x + Math.cos(a + Math.PI) * I.r * 0.8 + (hn(j) - 0.5) * 8, y + Math.sin(a + Math.PI) * I.r * 0.8 + (hn(j + 5) - 0.5) * 8, z - 3 - 6 * hn(j + 9)), mm = [m[0] + (hn(j + 2) - 0.5) * 30 * V.dpr, m[1] + hn(j + 3) * 20 * V.dpr];
        P.thread(mm, q, { a: 0.7, w: 1.1 * V.dpr, sag: 10 * V.dpr + 25 * hn(j + 7) * V.dpr, seed: j }); } }
    if (I.tree) tree(g, V, P, x, y, z, I.big ? 34 : I.r * 0.9, I.inv ? -1 : 1, I.seed, t, g.globalAlpha);
    else { for (let j = 0; j < 7; j++) { const p = top.pts[(j * 4) % 28], q = proj(V, x + p[0] * 0.6, y + p[1] * 0.6, z), h = (4 + 6 * hn(I.seed + j)) * V.dpr * (I.inv ? -1 : 1); P.line([q, [q[0] + 2 * V.dpr, q[1] - h]], { w: 0.9 * V.dpr, a: 0.7, seed: j }); } }
  }

  // ---------- a tree as in the painting: a bent dark trunk, a few crooked limbs, and a crown of soft, wind-blown wash with leaves blowing off ----------
  function tree(g, V, P, x, y, z, hgt, dir, seed, t, alpha) {
    const pr = (dx, dy, dz) => proj(V, x + dx, y + dy, z + dir * dz), sway = Math.sin(t * 0.6 + seed) * 0.04 * hgt;
    const trunk = []; for (let j = 0; j <= 6; j++) { const u = j / 6; trunk.push(pr(-0.25 * hgt * Math.sin(u * 1.9) + sway * u * u, 0, hgt * u)); }
    const rad = trunk.map((_, j) => Math.max(1.2, hgt * V.sc * 0.035 * (1.25 - j / 6) * V.CT));
    g.globalAlpha = alpha;
    const top = trunk[6], cr = hgt * V.sc * 0.7, wind = Math.sin(t * 0.3 + seed) * 0.1;
    // crown wash first, the trunk goes over it
    P.smudge(top[0] - cr * 0.6, top[1] + cr * 0.05 * dir, cr * 1.5, cr * 0.7, { tint: 'ochre', a: 0.6, rot: -0.2 + wind }); P.smudge(top[0] - cr * 0.2, top[1], cr * 0.7, cr * 0.5, { tint: 'ochre', a: 0.5 });
    P.smudge(top[0] - cr * 1.1, top[1] - cr * 0.15 * dir, cr * 0.9, cr * 0.35, { tint: 'moss', a: 0.28, rot: -0.1 + wind });
    for (let j = 0; j < 40; j++) { const u = hn(seed + j * 3.3), v = hn(seed + j * 5.1), xx = top[0] - cr * (0.1 + 1.3 * u * u) + Math.sin(t * 0.7 + j) * 2 * V.dpr, yy = top[1] + dir * cr * (v - 0.55) * 0.75 * (1 - 0.4 * u);   // the crown: scribbled loops, the owner's foliage
      P.scribble(xx, yy, cr * (0.12 + 0.12 * hn(seed + j * 7)), { seed: seed + j * 19, a: 0.3 * (1 - 0.6 * u), w: 0.9 * V.dpr, flat: 0.7 }); }
    P.tube(trunk, rad, { seed, knots: false, fill: 'rgba(120,90,60,.95)' });
    for (let b = 0; b < 4; b++) { const j = 3 + (b % 3), s = trunk[j], ang = (b % 2 ? -1 : 1) * (0.5 + 0.5 * hn(seed + b)) - 0.3, L = hgt * V.sc * (0.25 + 0.2 * hn(seed + b * 7)) * V.CT;
      const m = [s[0] - Math.cos(ang) * L * 0.5 * (b % 2 ? -1 : 1), s[1] - dir * L * 0.35], e = [m[0] - Math.cos(ang) * L * 0.5 * (b % 2 ? -1 : 1) + wind * 20, m[1] - dir * L * (0.15 + 0.3 * hn(seed + b))];
      P.line([s, m, e], { w: Math.max(1, rad[j] * 0.5), a: 0.85, seed: seed + b }); }
    // leaves blowing off the crown, to the left (the wind of the painting)
    for (let j = 0; j < 26; j++) { const ph = (t * 0.07 + hn(seed + j * 9.1)) % 1, xx = top[0] - cr * (0.3 + 3.2 * ph), yy = top[1] + dir * (cr * (hn(seed + j * 2.2) - 0.5) * 0.9 + Math.sin(ph * 9 + j) * cr * 0.1);
      g.fillStyle = tint(j % 3 ? 'ochre' : 'moss', 0.7 * (1 - ph)); g.beginPath(); g.ellipse(xx, yy, 3 * V.dpr, 1.4 * V.dpr, ph * 12 + j, 0, TAU); g.fill(); }
    g.globalAlpha = 1;
  }
  function bigTree(g, V, isle, t, alpha) {
    const P = kitOf(g), a = isle.at, R0 = isle.rimAt(a) - 7, x = R0 * Math.cos(a), y = R0 * Math.sin(a), b = proj(V, x, y, 0), rr = 6 * V.sc;
    g.globalAlpha = alpha; g.fillStyle = 'rgb(214,190,150)'; g.beginPath(); g.ellipse(b[0], b[1], rr, rr * V.CT, 0, 0, TAU); g.fill(); P.circle(b[0], b[1], rr, { ry: rr * V.CT, a: 0.6, w: 1.2 * V.dpr, seed: 77 }); g.globalAlpha = 1;
    tree(g, V, P, x, y, 0, 34, 1, isle.seed + 5, t, alpha);
  }

  function below(g, V, isle, t) {
    const P = kitOf(g);
    const order = isle.islets.map(I => [depth(V, ...isletPos(I, t)), I]).sort((p, q) => q[0] - p[0]);
    for (const [d, I] of order) if (d >= 0) islet(g, V, isle, P, I, t);
    const wf = (() => { const a = isle.aw; return depth(V, Math.cos(a), Math.sin(a)) < 0; })();
    crumbs(g, V, isle, P, t, false); roots(g, V, isle, P, t, false);
    if (!wf) waterfall(g, V, isle, P, t);
    for (const D of isle.drips) { const q0 = proj(V, D.x, D.y, D.z), q1 = proj(V, D.x, D.y, D.z - D.len), r = D.r * V.sc; g.fillStyle = 'rgb(150,112,78)'; g.beginPath(); g.moveTo(q0[0] - r, q0[1]); g.quadraticCurveTo(q1[0] - r * 0.3, q1[1] - r, q1[0], q1[1]); g.quadraticCurveTo(q1[0] + r * 0.3, q1[1] - r, q0[0] + r, q0[1]); g.fill(); P.line([[q0[0] - r, q0[1]], [q1[0], q1[1]], [q0[0] + r, q0[1]]], { w: 1 * V.dpr, a: 0.7, seed: D.r * 9 }); }
    chunk(g, V, isle, P, isle.rings, 0, 0, 0, isle.seed, false, t);
    roots(g, V, isle, P, t, true); crumbs(g, V, isle, P, t, true);
    if (wf) waterfall(g, V, isle, P, t);
    // the top: pale wood where the page's land and sea will be drawn
    const S = isle.rings[0].pts.map(p => proj(V, p[0], p[1], 0));
    g.beginPath(); S.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); g.fillStyle = '#ece2cc'; g.fill();
  }
  function back(g, V, isle, t) {
    const S = isle.rings[0].pts.map(p => proj(V, p[0], p[1], 0)); kitOf(g).line(S.concat([S[0]]), { w: 1.6 * V.dpr, a: 0.85, seed: 3, wob: 1.2, ends: false });
  }
  function front(g, V, isle, t) {
    const P = kitOf(g), fade = Math.max(0.25, Math.min(1, 1.6 - V.sc / (5 * V.dpr)));   // close up, what floats in front is only a ghost
    for (const I of isle.islets) if (depth(V, ...isletPos(I, t)) < 0) { g.globalAlpha = fade; islet(g, V, isle, P, I, t); g.globalAlpha = 1; }
  }

  // rings of soil under any outline: o.rim(a) = edge radius at angle a; o.depth (metres below the top); o.K rings; o.N points per ring
  function ringsFor(o) {
    const K = o.K ?? 8, N = o.N ?? 48, D = o.depth, seed = o.seed ?? 1, rings = [];
    for (let k = 0; k <= K; k++) { const s = k / K, z = -D * Math.pow(s, 1.1), base = Math.pow(1 - s, 0.6), pts = [];
      for (let i = 0; i < N; i++) { const a = i / N * TAU, j = 1 + (0.04 + 0.3 * s) * (Math.sin(a * 3 + seed + k) * 0.5 + (hn(seed * 31 + k * 977 + i) - 0.5) * 0.7); const r = Math.max(0.3, o.rim(a) * base * j); pts.push([r * Math.cos(a), r * Math.sin(a)]); }
      rings.push({ z, pts, s }); }
    return rings;
  }
  const chunkAt = (g, V, rings, ox, oy, oz, seed, t) => chunk(g, V, null, kitOf(g), rings, ox, oy, oz, seed, false, t || 0);
  const api = { make, sky, below, back, front, proj, ringsFor, chunk: chunkAt, kit: kitOf, depth };
  if (typeof window !== 'undefined') window.Vivarium = api;
})();
