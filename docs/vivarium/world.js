/* world.js: grows a layered floating island from a seed (owner, 2026-12-09: "levels, overlaps", "practical but not realistic, dreamy",
   "use what makes sense" of the owner's procedural-landscape rules).
   The island is a set of FLOORS: each a chunk of land with its own outline and height, flat enough to walk on, with its own ground
   (grass, moss, sand, clay, mud, stone) and, sometimes, a raised terrace with cliffs or a sunken pond. Floors sit beside, above or below
   each other; a floor above another must leave room to walk underneath. LINKS join floors: earth ramps, rope bridges, floating stairs.
   Rules taken from the landscape project (see docs/vivarium/README.md): noise (here seeded random) for the static layout; the
   ground of each floor chosen by a small collapse step that keeps neighbours compatible and follows wetness (lower = wetter);
   the material shapes the cliffs (granite rounded, sandstone in beds, slate in tilted plates, basalt in columns).
   Pure data: no drawing here, so the same world can drive a simulation (node) and the page. */
(function (root) {
  'use strict';
  const TAU = Math.PI * 2;
  function rng(seed) { let a = (seed >>> 0) || 1; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  // an outline: radius per angle, a few slow waves (no sharp spikes: it must stay walkable)
  function rimOf(R, r, k = 0.14, N = 48) { const p = [r() * TAU, r() * TAU, r() * TAU], A = [k * (0.6 + 0.4 * r()), k * 0.5 * r(), k * 0.3 * r()], rad = [];
    for (let i = 0; i < N; i++) { const a = i / N * TAU; rad.push(R * (1 + A[0] * Math.sin(2 * a + p[0]) + A[1] * Math.sin(3 * a + p[1]) + A[2] * Math.sin(5 * a + p[2]))); } return rad; }
  const radAt = (rad, a) => { const N = rad.length, f = ((a / TAU) % 1 + 1) % 1 * N, i = Math.floor(f), u = f - i; return rad[i % N] * (1 - u) + rad[(i + 1) % N] * u; };
  const insideF = (F, x, y, m = 0) => { const dx = x - F.c[0], dy = y - F.c[1]; return Math.hypot(dx, dy) < radAt(F.rad, Math.atan2(dy, dx)) - m; };
  const edgePt = (F, a, m = 0) => { const r = radAt(F.rad, a) - m; return [F.c[0] + r * Math.cos(a), F.c[1] + r * Math.sin(a)]; };

  // grounds and what may lie next to what (a floor's ground must be compatible with every floor it is linked to)
  const GROUNDS = ['grass', 'moss', 'sand', 'clay', 'mud', 'stone'];
  const OK = { grass: ['grass', 'moss', 'mud', 'sand', 'stone'], moss: ['grass', 'moss', 'mud', 'stone'], sand: ['sand', 'clay', 'stone', 'grass'],
               clay: ['clay', 'sand', 'stone'], mud: ['mud', 'grass', 'moss'], stone: GROUNDS };
  const WET = { mud: 1, moss: 0.75, grass: 0.5, stone: 0.3, clay: 0.2, sand: 0 };   // how wet each ground likes to be
  const MATERIAL = { grass: 'granite', moss: 'granite', sand: 'sandstone', clay: 'sandstone', mud: 'slate', stone: 'basalt' };

  function grow(seed, o = {}) {
    const r = rng(seed), U = (a, b) => a + (b - a) * r(), pick = A => A[Math.floor(r() * A.length)];
    const floors = [], links = [];
    // o.base: a given ground floor (the critters toy's own island: { rad, R, depth, gap }); the grown floors then sit round and over it
    const B = o.base, k = o.scale ?? 1;
    const F0 = B ? { id: 0, c: [0, 0], z: 0, R: B.R, rad: B.rad, depth: B.depth, rel: 'ground', parent: -1, base: true, ground: 'grass' } : { id: 0, c: [0, 0], z: 0, R: U(18, 23), rel: 'ground', parent: -1 };
    if (!B) { F0.rad = rimOf(F0.R, r); F0.depth = U(26, 34); } floors.push(F0);
    // does a new floor's volume (top z, down to z - depth) collide with another's?
    const clash = (G) => floors.some(F => { const d = Math.hypot(G.c[0] - F.c[0], G.c[1] - F.c[1]), apart = d > G.R * 1.15 + F.R * 1.15 + 3;
      if (apart) return false; const gTop = G.z, gBot = G.z - G.depth, fTop = F.z, fBot = F.z - F.depth;
      if (gBot > fTop + 3.5) return false;   // G floats above F, with room to walk beneath
      if (fBot > gTop + 3.5) return false;   // F floats above G
      return true; });
    const n = o.n ?? 4 + Math.floor(r() * 3);
    for (let tries = 0; floors.length < n + 1 && tries < 400; tries++) {
      const P = floors[Math.floor(r() * floors.length)], rel = P.z > 14 ? pick(['beside', 'below']) : pick(['beside', 'beside', 'above', 'above', 'below']), a = r() * TAU, R = U(6, 12) * k, gap = P.base ? B.gap || 0 : 0;
      let c, z, depth;
      if (rel === 'above') { const d = U(0.25, 0.75) * P.R; c = [P.c[0] + d * Math.cos(a), P.c[1] + d * Math.sin(a)]; z = P.z + U(13, 18); depth = Math.min(U(8, 12), z - P.z - 4.5); }
      else { const d = radAt(P.rad, a) + gap + R + U(3, 9); c = [P.c[0] + d * Math.cos(a), P.c[1] + d * Math.sin(a)]; z = P.z + (rel === 'below' ? -U(6, 13) : U(-4, 9)); depth = U(R * 1.1, R * 1.8); }
      const G = { id: floors.length, c, z, R, rel, parent: P.id, depth }; G.rad = rimOf(R, r, 0.16);
      if (Math.hypot(c[0], c[1]) > (B ? B.R + B.gap + 40 * k : 46) || z > 30 || z < -16 || clash(G)) continue;
      floors.push(G);
    }
    // links: every floor to its parent; a floor above gets floating stairs (or a long ramp), one beside a bridge or a ramp
    for (const G of floors) { if (G.parent < 0) continue; const P = floors[G.parent], a = Math.atan2(G.c[1] - P.c[1], G.c[0] - P.c[0]);
      if (G.rel === 'above') { const b = a + Math.PI * U(0.6, 1.4) * (r() < 0.5 ? 1 : -1), e = edgePt(G, b, 1.2), s = [e[0] + Math.cos(b) * 5, e[1] + Math.sin(b) * 5];
        const kind = insideF(P, s[0], s[1], 2) ? (r() < 0.6 ? 'stairs' : 'ramp') : 'stairs';
        links.push({ a: P.id, b: G.id, kind, from: [...(insideF(P, s[0], s[1], 2) ? s : edgePt(P, a + 0.4, 2.5)), P.z], to: [...e, G.z], w: kind === 'stairs' ? 1.4 : 2 }); }
      else { const pa = edgePt(P, a, P.base ? 2 : 1), gb = edgePt(G, a + Math.PI, 1), dz = Math.abs(G.z - P.z), L = Math.hypot(gb[0] - pa[0], gb[1] - pa[1]);
        const kind = dz / Math.max(1, L) > 0.9 ? 'stairs' : L < 5 && dz < 3 ? 'ramp' : 'bridge';
        links.push({ a: P.id, b: G.id, kind, from: [...pa, P.z], to: [...gb, G.z], w: kind === 'bridge' ? 2.2 : 2 }); } }
    // grounds by a small collapse: wetness from height (lower = wetter), ground must agree with linked floors; most constrained first
    const zs = floors.map(F => F.z), zmin = Math.min(...zs), zmax = Math.max(...zs), nb = floors.map(() => []);
    for (const L of links) { nb[L.a].push(L.b); nb[L.b].push(L.a); }
    const jit = floors.map(() => r()), wetWant = F => 0.65 * (zmax > zmin ? 1 - (F.z - zmin) / (zmax - zmin) : 0.5) + 0.35 * jit[F.id];
    const todo = floors.filter(F => !F.ground).map(F => F.id);
    while (todo.length) {
      const opts = id => GROUNDS.filter(gr => nb[id].every(j => !floors[j].ground || OK[floors[j].ground].includes(gr) && OK[gr].includes(floors[j].ground)));
      todo.sort((p, q) => opts(p).length - opts(q).length); const id = todo.shift(), F = floors[id], O = opts(id).length ? opts(id) : ['stone'];
      const w = O.map(gr => Math.exp(-6 * (WET[gr] - wetWant(F)) ** 2) * (nb[id].some(j => floors[j].ground === gr) ? 0.5 : 1));   // prefer variety
      let t = r() * w.reduce((s, v) => s + v, 0), k = 0; while (k < O.length - 1 && (t -= w[k]) > 0) k++; F.ground = O[k]; F.material = MATERIAL[F.ground];
    }
    // features on each floor: a raised terrace (cliffs of the floor's material) and/or a sunken pond (wet grounds)
    for (const F of floors) { F.levels = []; if (F.base) continue;
      const free = (c, R0) => links.every(L => { for (const p of [L.from, L.to]) if (Math.abs(p[2] - F.z) < 0.5 && Math.hypot(p[0] - c[0], p[1] - c[1]) < R0 + 3) return false; return true; });
      if (F.R > 9 && r() < 0.8) for (let t = 0; t < 20; t++) { const a = r() * TAU, d = U(0.2, 0.5) * F.R, c = [F.c[0] + d * Math.cos(a), F.c[1] + d * Math.sin(a)], R0 = U(0.25 * F.R, 0.4 * F.R);
        if (!free(c, R0)) continue; const T = { c, z: F.z + U(1.8, 3.6), R: R0, kind: 'terrace', ground: F.ground === 'mud' ? 'moss' : F.ground === 'sand' ? 'clay' : 'stone', material: F.material }; T.rad = rimOf(R0, r, 0.2, 32);
        // a ramp up the terrace, on its side facing the floor's middle
        const b = Math.atan2(F.c[1] - c[1], F.c[0] - c[0]) + U(-0.6, 0.6), e = [c[0] + (radAt(T.rad, b) - 0.6) * Math.cos(b), c[1] + (radAt(T.rad, b) - 0.6) * Math.sin(b)], s = [e[0] + Math.cos(b) * 5, e[1] + Math.sin(b) * 5];
        if (!insideF(F, s[0], s[1], 1)) continue; T.ramp = { from: [...s, F.z], to: [...e, T.z], w: 1.6 }; F.levels.push(T); break; }
      if ((WET[F.ground] >= 0.5 || r() < 0.25) && F.R > 8) for (let t = 0; t < 20; t++) { const a = r() * TAU, d = U(0.2, 0.55) * F.R, c = [F.c[0] + d * Math.cos(a), F.c[1] + d * Math.sin(a)], R0 = U(2.5, 0.28 * F.R);
        if (!free(c, R0 + 1.5) || F.levels.some(T => Math.hypot(T.c[0] - c[0], T.c[1] - c[1]) < T.R + R0 + 2.5)) continue;
        const W = { c, z: F.z - 1.4, R: R0, kind: 'pond', ground: 'water' }; W.rad = rimOf(R0, r, 0.2, 32); const B = { c, z: F.z - 0.35, R: R0 + 1.4, kind: 'bank', ground: 'mud' }; B.rad = W.rad.map(v => v + 1.4); F.levels.push(B, W);
        // dreamy: if a floor hangs above this pond, the pond rains upwards into it
        const up = floors.find(G => G.z > F.z + 5 && insideF(G, c[0], c[1], -2)); if (up) W.rainsTo = up.id; break; }
    }
    return { seed, floors, links };
  }
  const api = { grow, rng, radAt, insideF, edgePt, GROUNDS, MATERIAL, WET };
  if (typeof module !== 'undefined') module.exports = api; else root.VivWorld = api;
})(typeof window !== 'undefined' ? window : globalThis);
