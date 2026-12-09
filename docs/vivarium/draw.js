/* draw.js: draws a grown island (world.js) on a canvas in the owner's pen style: each floor a floating chunk with hatched soil,
   its ground texture, terraces with cliffs shaped by their rock, sunken ponds, ramps, rope bridges and floating stairs, and the
   shade a floor above throws on the floor below. Lifted out of docs/vivarium/index.html so the critters toy draws the same floors.
   Use: const D = VivDraw; const { CH, RAMPS } = D.fromWorld(world, seed); D.use(g, V, Vivarium.kit(g), CH, RAMPS); D.drawChunk(C, t); D.ramp(R, seed)
   V is a Vivarium view ({ sc, ca, cb, W, H, CT, TT, UX, UY, RC, RS, dpr, rot }); drawing is in screen pixels (identity transform). */
(function (root) {
'use strict';
const TAU = Math.PI * 2, hn = (...a) => root.Pyro.hn(...a);
let g = null, V = null, P = null, CH = [], RAMPS = [];
function use(ctx, view, kit, ch, ramps) { g = ctx; V = view; P = kit; if (ch) CH = ch; if (ramps) RAMPS = ramps; }
const blob = (r, seed, k = 0.12) => a => r * (1 + k * Math.sin(3 * a + seed) + 0.6 * k * Math.sin(5 * a + seed * 2) + 0.4 * k * Math.sin(9 * a + seed * 3));
const polyOf = (cx, cy, rim, n = 40) => { const P = []; for (let i = 0; i < n; i++) { const a = i / n * TAU, r = rim(a); P.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); } return P; };
const inside = (P, x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [xi, yi] = P[i], [xj, yj] = P[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; };

// ---------- the world: chunks (floating pieces) with terraces (raised or sunken levels) and ramps ----------
// the world comes from world.js: floors, their terraces and ponds, and the links between them
function fromWorld(WORLD, seed) {      // world.js output -> chunks (CH) and ramps (RAMPS) to draw
  const rf = rad => a => VivWorld.radAt(rad, a);
  const CH = WORLD.floors.map(F => ({ c: F.c, z: F.z, rim: rf(F.rad), tex: F.ground, material: F.material, depth: F.depth, seed: seed * 50 + F.id * 7 + 3, id: F.id, base: !!F.base,
    levels: F.levels.map(L => ({ c: L.c, z: L.z, rim: rf(L.rad), tex: L.ground, material: L.material, sunk: L.kind !== 'terrace', under: L.kind === 'bank', ramp: L.ramp, rainsTo: L.rainsTo })) }));
  const RAMPS = WORLD.links.map(L => [L.from[0], L.from[1], L.from[2], L.to[0], L.to[1], L.to[2], L.w, L.kind === 'stairs' ? 'float' : L.kind === 'bridge' ? 'bridge' : 'earth-bridge']);
  for (const C of CH) for (const L of C.levels) if (L.ramp) RAMPS.push([L.ramp.from[0], L.ramp.from[1], L.ramp.from[2], L.ramp.to[0], L.ramp.to[1], L.ramp.to[2], L.ramp.w, 'earth']);
  for (const C of CH) { C.P = polyOf(C.c[0], C.c[1], C.rim); for (const L of C.levels) L.P = polyOf(L.c[0], L.c[1], L.rim); C.rings = Vivarium.ringsFor({ rim: C.rim, depth: C.depth, K: 9, N: 48, seed: C.seed }); }
  return { CH, RAMPS };
}

// ---------- drawing order (owner 12-09: "inconsistent Z levels") ----------
// Each piece is a vertical prism: a footprint P (world x, y), a top zt and a bottom zb. The camera looks down along +b (away)
// and -z, so along any line of sight b grows. Two pieces whose footprints overlap: the higher one is nearer (drawn later).
// Two pieces with separate footprints: in each column of a (screen across) the one with the smaller b is met first, whatever
// their heights. Only pieces that overlap on screen get an edge; the edges are then sorted (Kahn); a cycle falls back to depth.
function rampPiece(R, chunks, trim = 1.6) {     // a ramp's footprint without its ends: each end is cut back until it leaves the floor it rests on
  const dx = R[3] - R[0], dy = R[4] - R[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, w = (R[6] || 1.6) / 2 + 0.3;
  const cut = (x, y, z, sx) => { const C = (chunks || CH).find(C => Math.abs(C.z - z) < 3 && inside(C.P, x, y)); let t = Math.min(trim, L * 0.3);
    if (C) while (t < L * 0.45 && inside(C.P, x + sx * ux * t, y + sx * uy * t)) t += 0.25; return t + (C ? 0.3 : 0); };
  const t0 = cut(R[0], R[1], R[2], 1), t1 = cut(R[3], R[4], R[5], -1), a = [R[0] + ux * t0, R[1] + uy * t0], b = [R[3] - ux * t1, R[4] - uy * t1];
  return { P: [[a[0] - uy * w, a[1] + ux * w], [b[0] - uy * w, b[1] + ux * w], [b[0] + uy * w, b[1] - ux * w], [a[0] + uy * w, a[1] - ux * w]],
    zt: Math.max(R[2], R[5]) + 0.5, zb: Math.min(R[2], R[5]) - 1.5,
    zAt: (x, y) => { const u = Math.max(0, Math.min(1, ((x - R[0]) * ux + (y - R[1]) * uy) / L)); return R[2] + (R[5] - R[2]) * u + 0.5; } };   // a ramp slopes: its top along its length
}
function chunkPiece(C) { return { P: C.P, zt: Math.max(C.z, ...C.levels.filter(L => !L.sunk).map(L => L.z)), zb: C.z - C.depth }; }
function order(items, view) {          // items: [{ P, zt, zb, ... }] -> the same items, back to front
  const W = view || V, ab = q => [W.RC * q[0] + W.RS * q[1], -W.RS * q[0] + W.RC * q[1]];
  const n = items.length, A = items.map(it => it.P.map(ab));
  const box = items.map((it, i) => { let a0 = 1e9, a1 = -1e9, y0 = 1e9, y1 = -1e9; for (const q of A[i]) { a0 = Math.min(a0, q[0]); a1 = Math.max(a1, q[0]);
    for (const z of [it.zt, it.zb]) { const y = q[1] + z * W.TT; y0 = Math.min(y0, y); y1 = Math.max(y1, y); } } return { a0, a1, y0, y1 }; });
  const segX = (Q, a) => { let lo = Infinity, hi = -Infinity; for (let i = 0, j = Q.length - 1; i < Q.length; j = i++) { const p = Q[j], q = Q[i];
    if ((p[0] <= a) !== (q[0] <= a)) { const b = p[1] + (a - p[0]) / (q[0] - p[0]) * (q[1] - p[1]); lo = Math.min(lo, b); hi = Math.max(hi, b); } } return lo <= hi ? [lo, hi] : null; };
  const overlapXY = (i, j) => { const pts = items[i].P.filter(q => inside(items[j].P, q[0], q[1])).concat(items[j].P.filter(q => inside(items[i].P, q[0], q[1]))); return pts.length ? pts : null; };
  const before = Array.from({ length: n }, () => new Set());     // before[j]: pieces to draw before j
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
    const bi = box[i], bj = box[j]; if (bi.a1 <= bj.a0 || bj.a1 <= bi.a0 || bi.y1 <= bj.y0 || bj.y1 <= bi.y0) continue;
    let front = 0;     // +1: j in front of i, -1: i in front of j
    const sh = overlapXY(i, j); if (sh) { const zi = q => items[i].zAt ? items[i].zAt(q[0], q[1]) : items[i].zt, zj = q => items[j].zAt ? items[j].zAt(q[0], q[1]) : items[j].zt; let v = 0;
      for (const q of sh) v += zj(q) - zi(q); front = v > 0 ? 1 : v < 0 ? -1 : 0; }   // stacked: the higher one where they overlap is nearer
    else { const a0 = Math.max(bi.a0, bj.a0), a1 = Math.min(bi.a1, bj.a1); let v = 0;
      for (let k = 1; k < 8; k++) { const a = a0 + (a1 - a0) * k / 8, si = segX(A[i], a), sj = segX(A[j], a); if (si && sj) v += (si[0] + si[1]) - (sj[0] + sj[1]); }
      front = v > 0 ? 1 : v < 0 ? -1 : 0; }
    if (front > 0) before[j].add(i); else if (front < 0) before[i].add(j); }
  const fall = (i) => { const it = items[i], c = A[i].reduce((s, q) => [s[0] + q[0], s[1] + q[1]], [0, 0]); return c[1] / A[i].length - it.zt / W.TT; };   // plain depth, for ties and cycles
  const out = [], done = new Array(n).fill(false);
  while (out.length < n) { let pick = -1, best = -Infinity;
    for (let i = 0; i < n; i++) if (!done[i] && [...before[i]].every(k => done[k])) { const d = fall(i); if (d > best) { best = d; pick = i; } }
    if (pick < 0) for (let i = 0; i < n; i++) if (!done[i]) { const d = fall(i); if (d > best) { best = d; pick = i; } }    // a cycle: farthest first
    done[pick] = true; out.push(items[pick]); }
  return out;
}

// ---------- drawing ----------
const pr = (x, y, z) => Vivarium.proj(V, x, y, z), dep = (x, y) => Vivarium.depth(V, x, y);
const path = pts => { g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); };
const LIGHT = [-0.6, 0.8];     // light from the upper left of the board: a wall facing that way is lit
function litOf(nx, ny) { const a = V.RC * nx + V.RS * ny, b = -V.RS * nx + V.RC * ny; return -0.75 * a + 0.4 * b; }   // > 0: lit

// a cliff: the walls of outline Q between heights z0 (foot) and z1 (top), only the ones that face the eye, back to front
function cliffs(Q, z0, z1, seed, mat) {
  const n = Q.length, walls = [];
  for (let i = 0; i < n; i++) { const a = Q[i], b = Q[(i + 1) % n], ex = b[0] - a[0], ey = b[1] - a[1], L = Math.hypot(ex, ey) || 1, nx = ey / L, ny = -ex / L;
    const out = (a[0] + b[0]) / 2 * nx + (a[1] + b[1]) / 2 * ny;   // outline goes counter-clockwise round its middle: (ey, -ex) points out
    if (dep(nx, ny) > 0.02) continue; walls.push({ a, b, nx, ny, d: dep((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) }); }
  walls.sort((p, q) => q.d - p.d);
  const hgt = Math.abs(z1 - z0);
  for (const w of walls) { const quad = [pr(w.a[0], w.a[1], z1), pr(w.b[0], w.b[1], z1), pr(w.b[0], w.b[1], z0), pr(w.a[0], w.a[1], z0)], lit = litOf(w.nx, w.ny), dark = Math.max(0, Math.min(1, 0.45 - 0.6 * lit + 0.04 * hgt));
    const tintOf = { granite: 'ash', sandstone: 'clay', slate: 'sea', basalt: 'ash' }[mat] || 'rust';
    path(quad); g.fillStyle = 'rgb(226,206,170)'; g.fill(); g.fillStyle = Pyro.tint(tintOf, 0.08 + 0.22 * dark); g.fill();
    const at = (u, z) => pr(w.a[0] + (w.b[0] - w.a[0]) * u, w.a[1] + (w.b[1] - w.a[1]) * u, z), px = V.dpr, view = [V.W, V.H], sd = seed + (w.d * 100 | 0);
    if (Math.abs(quad[0][1] - quad[3][1]) < 3) continue;
    // the material shapes the face (the owner's Stone Builder rules)
    if (mat === 'sandstone') {        // horizontal beds, a few vertical joints
      P.hatchPoly(quad, { gap: (8 - 4 * dark) * px, ang: Math.PI / 2, a: 0.2 + 0.35 * dark, w: 0.7 * px, seed: sd, broken: 0.6, view });
      for (let zz = z0 + 0.7; zz < z1 - 0.2; zz += 0.7 + 0.5 * hn(sd + zz)) P.line([at(0, zz), at(0.5, zz + 0.05), at(1, zz)], { w: 0.9 * px, a: 0.55, seed: sd + zz * 10, wob: 1.4, ends: false });
      if (hn(sd) < 0.5) { const u = 0.2 + 0.6 * hn(sd + 1); P.line([at(u, z1), at(u + 0.02, z0)], { w: 0.9 * px, a: 0.6, seed: sd + 3 }); } }
    else if (mat === 'basalt') {      // columns: straight vertical splits, evenly spaced, dark between
      const L = Math.hypot(w.b[0] - w.a[0], w.b[1] - w.a[1]), m = Math.max(1, Math.round(L / 0.9));
      for (let k = 0; k <= m; k++) { const u = k / m; P.line([at(u, z1), at(u, z0)], { w: (1 + 0.6 * dark) * px, a: 0.75, seed: sd + k, ends: false }); }
      P.hatchPoly(quad, { gap: (6 - 3.5 * dark) * px, ang: Math.PI / 2, cross: dark > 0.5 ? 0.6 : 0, a: 0.25 + 0.4 * dark, w: 0.7 * px, seed: sd + 50, view });
      for (let k = 0; k < m; k++) if (hn(sd + k * 3) < 0.4) { const u = (k + 0.5) / m, zz = z0 + (z1 - z0) * hn(sd + k * 7); P.line([at(u - 0.5 / m, zz), at(u + 0.5 / m, zz + 0.1)], { w: 0.8 * px, a: 0.6, seed: sd + k * 11, ends: false }); } }
    else if (mat === 'slate') {       // thin plates along one slant
      P.hatchPoly(quad, { gap: (4.5 - 2 * dark) * px, ang: Math.PI / 2 + 0.55, cross: 0, a: 0.35 + 0.45 * dark, w: 0.9 * px, seed: sd, broken: 0.2, view }); }
    else {                            // granite: rounded blocks, curved fractures
      P.hatchPoly(quad, { gap: (7 - 4.5 * dark) * px, ang: Math.PI / 2 + (hn(sd) - 0.5) * 0.3, cross: dark > 0.6 ? (dark - 0.6) * 2 : 0, a: 0.3 + 0.5 * dark, w: 0.8 * px, seed: sd, broken: 0.4, view });
      for (let k = 0; k < 2; k++) { const u = 0.15 + 0.7 * hn(sd + k * 5), zz = z0 + (z1 - z0) * (0.3 + 0.4 * hn(sd + k * 9)); P.line([at(u - 0.12, zz - 0.3), at(u, zz + 0.25), at(u + 0.14, zz - 0.2)], { w: 0.9 * px, a: 0.65, seed: sd + k }); } }
  }
  // the cliff's foot and its top edge, re-stroked
  const front = Q.filter((q, i) => { const b = Q[(i + 1) % n], ex = b[0] - q[0], ey = b[1] - q[1], L = Math.hypot(ex, ey) || 1; return dep(ey / L, -ex / L) <= 0.02; });
}

// ground textures, scattered over an outline at world points (so they lie down in perspective)
function texture(Q, z, kind, seed, clipQ) {
  const S = Q.map(q => pr(q[0], q[1], z)); g.save(); path(S); g.clip();
  const wash = { grass: ['moss', 0.16], stone: ['ash', 0.12], sand: ['ochre', 0.2], mud: ['clay', 0.22], moss: ['moss', 0.3], clay: ['rust', 0.18], water: ['sea', 0.3] }[kind];
  path(S); g.fillStyle = 'rgb(236,222,190)'; g.fill(); g.fillStyle = Pyro.tint(wash[0], wash[1]); g.fill();
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity; for (const q of Q) { x0 = Math.min(x0, q[0]); x1 = Math.max(x1, q[0]); y0 = Math.min(y0, q[1]); y1 = Math.max(y1, q[1]); }
  const step = { grass: 1.3, stone: 1.6, sand: 0.9, mud: 1.5, moss: 1.1, clay: 2.6, water: 1.8 }[kind], px = V.dpr;
  g.strokeStyle = Pyro.ink(0.6); g.lineWidth = 0.9 * px; g.lineCap = 'round';
  for (let gx = Math.floor(x0 / step); gx * step < x1; gx++) for (let gy = Math.floor(y0 / step); gy * step < y1; gy++) {
    const u = hn(seed + gx * 131 + gy * 17), v = hn(seed + gx * 7 + gy * 151), x = (gx + u) * step, y = (gy + v) * step;
    if (!inside(Q, x, y) || (clipQ && clipQ.some(C => inside(C, x, y)))) continue;
    const q = pr(x, y, z), s = V.sc;
    if (kind === 'grass') { if (u < 0.5) { const h = (0.35 + 0.4 * v) * s; g.beginPath(); for (const d of [-1, 0, 1]) { g.moveTo(q[0] + d * 0.12 * s, q[1]); g.quadraticCurveTo(q[0] + d * 0.15 * s, q[1] - h * 0.6, q[0] + d * 0.3 * s + 0.1 * s, q[1] - h * (d ? 0.8 : 1)); } g.stroke(); } else if (u > 0.93) P.scribble(q[0], q[1], 0.7 * s, { seed: gx * 3 + gy, a: 0.55, w: 0.8 * px, flat: 0.55 }); }
    else if (kind === 'stone') { const r = (0.18 + 0.45 * v * v) * s; if (u < 0.6) P.ball(q[0], q[1] - r * 0.3, r, { ry: r * 0.7, seed: gx * 5 + gy, w: 0.9 * px, n: 10 }); }
    else if (kind === 'sand') { g.fillStyle = Pyro.ink(0.45); g.fillRect(q[0], q[1], 1.1 * px, 1.1 * px); if (u < 0.08) { g.beginPath(); g.moveTo(q[0] - 1.2 * s, q[1]); g.quadraticCurveTo(q[0], q[1] - 0.35 * s, q[0] + 1.2 * s, q[1]); g.stroke(); } }
    else if (kind === 'mud') { g.beginPath(); g.ellipse(q[0], q[1], (0.3 + 0.4 * v) * s, (0.3 + 0.4 * v) * s * V.CT, 0, 0.3, 2.9); g.stroke(); if (u < 0.3) { g.fillStyle = Pyro.ink(0.6); g.fillRect(q[0] + 0.4 * s, q[1], 1.3 * px, 1.3 * px); } }
    else if (kind === 'moss') { P.scribble(q[0], q[1], (0.35 + 0.35 * v) * s, { seed: gx * 7 + gy * 3, a: 0.45, w: 0.8 * px, flat: 0.6, n: 5 }); }
    else if (kind === 'clay') { g.beginPath(); g.moveTo(q[0], q[1]); const a = u * TAU; let p0 = q; for (let k = 0; k < 3; k++) { const b = a + k * 2.1, e = pr(x + Math.cos(b) * step * 0.6, y + Math.sin(b) * step * 0.6, z); g.moveTo(q[0], q[1]); g.lineTo(e[0], e[1]); } g.stroke(); }
    else if (kind === 'water') { g.beginPath(); g.moveTo(q[0] - 0.8 * s, q[1]); g.quadraticCurveTo(q[0], q[1] + 0.12 * s, q[0] + 0.8 * s, q[1]); g.strokeStyle = Pyro.ink(0.4); g.stroke(); g.strokeStyle = Pyro.ink(0.6); }
  }
  g.restore();
  P.nervous(S.concat([S[0]]), { w: 1.2 * px, a: kind === 'water' ? 0.5 : 0.85, seed, jit: 1 * px, ends: false });
}

function banks(Q, z0, z1, seed) {   // the inside of a hollow: the walls that face the eye are the far ones
  const n = Q.length; for (let i = 0; i < n; i++) { const a = Q[i], b = Q[(i + 1) % n], ex = b[0] - a[0], ey = b[1] - a[1], L = Math.hypot(ex, ey) || 1, nx = ey / L, ny = -ex / L; if (dep(nx, ny) < 0.02) continue;
    const quad = [pr(a[0], a[1], z1), pr(b[0], b[1], z1), pr(b[0], b[1], z0), pr(a[0], a[1], z0)]; path(quad); g.fillStyle = 'rgb(210,184,146)'; g.fill(); P.hatchPoly(quad, { gap: 3.5 * V.dpr, ang: Math.PI / 2, a: 0.55, w: 0.8 * V.dpr, seed: seed + i, view: [V.W, V.H] }); }
}
function ramp(R, seed) {
  const [x0, y0, z0, x1, y1, z1, w, kind] = R, dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy), nx = -dy / L * w / 2, ny = dx / L * w / 2;
  const top = [pr(x0 + nx, y0 + ny, z0), pr(x1 + nx, y1 + ny, z1), pr(x1 - nx, y1 - ny, z1), pr(x0 - nx, y0 - ny, z0)];
  if (kind === 'float') { const n = 9; for (let k = 0; k < n; k++) { const u = (k + 0.5) / n, cx = x0 + dx * u + Math.sin(u * 5) * 1.5, cy = y0 + dy * u + Math.cos(u * 5) * 1.5, z = z0 + (z1 - z0) * u, r = 0.9;
      const stone = Vivarium.ringsFor({ rim: () => r, depth: 1.2, K: 3, N: 12, seed: seed + k }); Vivarium.chunk(g, V, stone, cx, cy, z, seed + k, 0);
      const S = stone[0].pts.map(p => pr(cx + p[0], cy + p[1], z)); path(S); g.fillStyle = 'rgb(236,222,190)'; g.fill(); P.line(S.concat([S[0]]), { w: 1 * V.dpr, a: 0.85, seed: seed + k, ends: false }); } return; }
  const bridge = kind.includes('bridge'), th = bridge ? (kind === 'bridge' ? 0.5 : 1.6) : 0;
  // the side that faces the eye
  const sd = dep(nx, ny) < 0 ? 1 : -1, sx = nx * sd, sy = ny * sd;
  const side = bridge ? [pr(x0 + sx, y0 + sy, z0), pr(x1 + sx, y1 + sy, z1), pr(x1 + sx, y1 + sy, z1 - th), pr(x0 + sx, y0 + sy, z0 - th)]
                      : [pr(x0 + sx, y0 + sy, z0), pr(x1 + sx, y1 + sy, z1), pr(x1 + sx, y1 + sy, Math.min(z0, z1)), pr(x0 + sx, y0 + sy, Math.min(z0, z1))];
  if (bridge && kind === 'bridge') { for (let k = 0; k < 6; k++) { const u = (k + 0.5) / 6, m = pr(x0 + dx * u, y0 + dy * u, z0 + (z1 - z0) * u - th); P.line([m, [m[0] + (hn(seed + k) - 0.5) * 6 * V.dpr, m[1] + (8 + 20 * hn(seed + k * 3)) * V.dpr]], { w: 0.8 * V.dpr, a: 0.6, seed: seed + k }); } }   // roots and rope ends hanging
  path(side); g.fillStyle = 'rgb(214,190,150)'; g.fill(); P.hatchPoly(side, { gap: 3 * V.dpr, ang: Math.PI / 2, cross: 0.3, a: 0.6, w: 0.8 * V.dpr, seed, view: [V.W, V.H] }); P.line(side.concat([side[0]]), { w: 1 * V.dpr, a: 0.8, seed, ends: false });
  path(top); g.fillStyle = kind === 'bridge' ? 'rgb(222,196,150)' : 'rgb(232,214,178)'; g.fill(); if (!bridge || kind !== 'bridge') { g.fillStyle = Pyro.tint('clay', 0.15); g.fill(); }
  const n = Math.max(3, Math.round(L / (kind === 'steps' ? 0.7 : kind === 'bridge' ? 0.8 : 1.4)));
  for (let k = 1; k < n; k++) { const u = k / n, a = pr(x0 + dx * u + nx, y0 + dy * u + ny, z0 + (z1 - z0) * u), b = pr(x0 + dx * u - nx, y0 + dy * u - ny, z0 + (z1 - z0) * u); P.line([a, b], { w: (kind === 'bridge' ? 1.1 : 0.8) * V.dpr, a: kind === 'bridge' ? 0.75 : 0.4, seed: seed + k, ends: false }); }
  if (kind === 'bridge') for (const s of [1, -1]) { const pts = []; for (let k = 0; k <= 10; k++) { const u = k / 10; pts.push(pr(x0 + dx * u + nx * s * 1.05, y0 + dy * u + ny * s * 1.05, z0 + (z1 - z0) * u + 1.1 - 0.5 * Math.sin(u * Math.PI))); } P.line(pts, { w: 0.9 * V.dpr, a: 0.7, seed: seed + s }); for (const k of [0, 10]) P.line([pts[k], pr(x0 + dx * k / 10 + nx * s * 1.05, y0 + dy * k / 10 + ny * s * 1.05, z0 + (z1 - z0) * k / 10)], { w: 1.3 * V.dpr, a: 0.9, seed: seed + k }); }   // rope rails on posts
  P.line([top[0], top[1]], { w: 1.1 * V.dpr, a: 0.85, seed, ends: false }); P.line([top[3], top[2]], { w: 1.1 * V.dpr, a: 0.85, seed: seed + 1, ends: false });
}

function drawChunk(C, t) {
  Vivarium.chunk(g, V, C.rings, C.c[0], C.c[1], C.z, C.seed, t);
  texture(C.P, C.z, C.tex, C.seed, C.levels.filter(L => !L.under).map(L => L.P));
  // levels: sunken ones first (their walls go down), then raised ones from the lowest up
  const lv = C.levels.slice().sort((a, b) => a.z - b.z);
  for (const L of lv.filter(M => M.sunk).sort((a, b) => b.z - a.z)) {    // a hollow: its far banks show, going down from the ground round it
    const top = lv.filter(M => M.sunk && M.z > L.z && inside(M.P, L.c[0], L.c[1])).reduce((m, M) => Math.min(m, M.z), C.z);
    banks(L.P, L.z, top, C.seed + 5); texture(L.P, L.z, L.tex, C.seed + 7, null); }
  for (const L of lv) { if (L.sunk) continue; const base = lv.filter(M => !M.sunk && M.z < L.z && inside(M.P, L.c[0], L.c[1])).reduce((m, M) => Math.max(m, M.z), C.z);
    cliffs(L.P, base, L.z, C.seed + 13, L.material || C.material); texture(L.P, L.z, L.tex, C.seed + 17, lv.filter(M => !M.sunk && M.z > L.z).map(M => M.P)); }
  RAMPS.forEach((R, k) => { if (R[2] === C.z && R[5] !== C.z && false) return; if (inside(C.P, R[0], R[1]) && inside(C.P, R[3], R[4]) && Math.abs(R[2] - C.z) < 6 && Math.abs(R[5] - C.z) < 6) ramp(R, 700 + k * 31); });
  // shade: every chunk that floats above this one throws its outline down on it, straight down, as a hatched patch
  for (const U of CH) if (U !== C && U.z > C.z + 2) { const Q = U.P.map(q => pr(q[0] - 0.12 * (U.z - C.z), q[1] + 0.08 * (U.z - C.z), C.z)); g.save(); path(C.P.map(q => pr(q[0], q[1], C.z))); g.clip();
    path(Q); g.fillStyle = Pyro.ink(0.1); g.fill(); P.hatchPoly(Q, { gap: 4 * V.dpr, ang: -0.6, a: 0.35, w: 0.8 * V.dpr, seed: U.seed + C.seed, broken: 0.5, view: [V.W, V.H] }); g.restore(); }
}
function drawUpsideDown(C, t) {   // surreal: a meadow hanging grass-down, its soil pointing at the sky
  const rings = C.rings.map(R => ({ ...R, z: -R.z }));
  texture(C.P, C.z, 'grass', C.seed, null);
  Vivarium.chunk(g, V, rings.slice().reverse().map((R, k, A) => ({ ...R, s: 1 - R.s })), C.c[0], C.c[1], C.z, C.seed, t);
}

root.VivDraw = { order, rampPiece, chunkPiece, use, fromWorld, drawChunk, ramp, cliffs, texture, inside, polyOf, pr: (x, y, z) => pr(x, y, z), dep: (x, y) => dep(x, y) };
})(typeof window !== 'undefined' ? window : globalThis);
