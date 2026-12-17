<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<script src="../style/pyro.js"></script>
<script src="../style/vivarium.js"></script>
<style>html,body{margin:0;background:#16130f}canvas{display:block;width:100vw;height:100vh}</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<canvas id="c"></canvas>
<div id="rope">
  <div data-material="Bridge ropes">Pull twice at one spot, release, then move along the bridge. Q and E turn the view.</div>
  <label>@@AG:fields:label@@ <input id="post" type="range" min="1" max="9" value="@@AG:initial:post@@"></label>
  <button id="pull">@@AG:fields:button@@</button> <button id="letGo">@@AG:fields:button-2@@</button>
  <div><label><input id="names" type="checkbox"> Show map labels</label></div>
</div>
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-bench.js"></script>
<script>
/* A concept sketch (owner, 2026-12-09 08:23: "I want ramps connecting different chunks of the island, with cliffs, different ground
   textures, etc. Make a sketch to show you understand"). Not a simulation: a drawing of the level layout the vivarium could have.
   A few floating chunks at different heights, each with its own soil underneath; terraces on them end in cliffs; ramps join levels
   and chunks; each surface has its own ground (grass, stone, sand, mud, moss, cracked clay, water). Drawn with pyro.js + vivarium.js. */
const cv = document.getElementById('c'), g = cv.getContext('2d');
const hn = Pyro.hn, TAU = Math.PI * 2;
let ROT = +(new URLSearchParams(location.search).get('rot') || 0.55);
function view() {
  const dpr = Math.min(2, devicePixelRatio || 1), W = cv.width = Math.round(innerWidth * dpr), H = cv.height = Math.round(innerHeight * dpr);
  const CT = Math.cos(0.9553), TT = Math.tan(0.9553), sc = Math.min(W / 80, H / 62);
  return { sc, ca: -3, cb: 8, W, H, CT, TT, RC: Math.cos(ROT), RS: Math.sin(ROT), UX: -Math.sin(ROT), UY: Math.cos(ROT), dpr, rot: ROT };
}
const blob = (r, seed, k = 0.12) => a => r * (1 + k * Math.sin(3 * a + seed) + 0.6 * k * Math.sin(5 * a + seed * 2) + 0.4 * k * Math.sin(9 * a + seed * 3));
const polyOf = (cx, cy, rim, n = 40) => { const P = []; for (let i = 0; i < n; i++) { const a = i / n * TAU, r = rim(a); P.push([cx + r * Math.cos(a), cy + r * Math.sin(a)]); } return P; };
const inside = (P, x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [xi, yi] = P[i], [xj, yj] = P[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c; } return c; };

// ---------- the world: chunks (floating pieces) with terraces (raised or sunken levels) and ramps ----------
const CH = [   // stacked: chunks float over other chunks, so there is ground under ground (owner 08:26: "levels, overlaps")
  { name: 'meadow', c: [0, 0], z: 0, rim: blob(22, 1), tex: 'grass', depth: 30, seed: 11,
    levels: [ { c: [-11, 9], z: 4, rim: blob(6, 4, 0.18), tex: 'stone' }, { c: [9, -9], z: -1.6, rim: blob(4.5, 6, 0.15), tex: 'water', sunk: true }, { c: [9.5, -8.5], z: -0.4, rim: blob(6.8, 6, 0.12), tex: 'mud', sunk: true, under: true } ] },
  { name: 'dune', c: [7, 7], z: 12, rim: blob(10, 2), tex: 'sand', depth: 9, seed: 23, levels: [ { c: [9, 9], z: 15, rim: blob(5, 8, 0.2), tex: 'clay' } ] },
  { name: 'moss top', c: [-2, 16], z: 24, rim: blob(5.5, 5), tex: 'moss', depth: 6, seed: 41, levels: [] },
  { name: 'fen', c: [-24, -16], z: -13, rim: blob(12, 3), tex: 'mud', depth: 14, seed: 37, levels: [ { c: [-25, -17], z: -14, rim: blob(4.5, 5, 0.2), tex: 'water', sunk: true } ] },
  { name: 'ledge', c: [-19, 2], z: 7, rim: blob(6, 9), tex: 'stone', depth: 5, seed: 53, levels: [] },
];
const RAMPS = [   // [x0, y0, z0, x1, y1, z1, width, kind]
  [-4.5, 6, 0, -8.5, 7.5, 4, 2.0, 'earth'],                  // meadow up to the stone step
  [-14, 7, 4, -16.5, 4, 7, 1.6, 'earth'],                    // stone step up to the ledge
  [-15, -1, 7, -6, -1.5, 12, 2.0, 'bridge'],                 // ledge across to the dune, over the meadow
  [3, 15, 15, 0, 13, 24, 1.4, 'float'],                      // floating stairs: dune up to the moss top, no support
  [-14, -12, 0, -20, -10, -13, 2.6, 'earth'],                // down the meadow's side to the fen
];
for (const C of CH) { C.P = polyOf(C.c[0], C.c[1], C.rim); for (const L of C.levels) L.P = polyOf(L.c[0], L.c[1], L.rim); C.rings = Vivarium.ringsFor({ rim: C.rim, depth: C.depth, K: 9, N: 48, seed: C.seed }); }

// ---------- drawing ----------
let V, P;
const pr = (x, y, z) => Vivarium.proj(V, x, y, z), dep = (x, y) => Vivarium.depth(V, x, y);
const path = pts => { g.beginPath(); pts.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.closePath(); };
const LIGHT = [-0.6, 0.8];     // light from the upper left of the board: a wall facing that way is lit
function litOf(nx, ny) { const a = V.RC * nx + V.RS * ny, b = -V.RS * nx + V.RC * ny; return -0.75 * a + 0.4 * b; }   // > 0: lit

// a cliff: the walls of outline Q between heights z0 (foot) and z1 (top), only the ones that face the eye, back to front
function cliffs(Q, z0, z1, seed, soft) {
  const n = Q.length, walls = [];
  for (let i = 0; i < n; i++) { const a = Q[i], b = Q[(i + 1) % n], ex = b[0] - a[0], ey = b[1] - a[1], L = Math.hypot(ex, ey) || 1, nx = ey / L, ny = -ex / L;
    const out = (a[0] + b[0]) / 2 * nx + (a[1] + b[1]) / 2 * ny;   // outline goes counter-clockwise round its middle: (ey, -ex) points out
    if (dep(nx, ny) > 0.02) continue; walls.push({ a, b, nx, ny, d: dep((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) }); }
  walls.sort((p, q) => q.d - p.d);
  const hgt = Math.abs(z1 - z0);
  for (const w of walls) { const quad = [pr(w.a[0], w.a[1], z1), pr(w.b[0], w.b[1], z1), pr(w.b[0], w.b[1], z0), pr(w.a[0], w.a[1], z0)], lit = litOf(w.nx, w.ny), dark = Math.max(0, Math.min(1, 0.45 - 0.6 * lit + 0.04 * hgt));
    path(quad); g.fillStyle = 'rgb(226,206,170)'; g.fill(); g.fillStyle = Pyro.tint(soft ? 'clay' : 'rust', 0.06 + 0.2 * dark); g.fill();
    if (Math.abs(quad[0][1] - quad[3][1]) > 3) P.hatchPoly(quad, { gap: (7 - 4.5 * dark) * V.dpr, ang: Math.PI / 2 + (hn(seed + w.d) - 0.5) * 0.3, cross: dark > 0.6 ? (dark - 0.6) * 2 : 0, a: 0.3 + 0.5 * dark, w: 0.8 * V.dpr, seed: seed + (w.d * 100 | 0), broken: 0.4, view: [V.W, V.H] });
    if (hgt > 2 && hn(seed + w.d * 3) < 0.35) { const u = 0.3 + 0.4 * hn(seed + w.d), m = [w.a[0] + (w.b[0] - w.a[0]) * u, w.a[1] + (w.b[1] - w.a[1]) * u]; P.line([pr(m[0], m[1], z1), pr(m[0] + 0.2, m[1], (z1 + z0) / 2 + 0.3), pr(m[0] - 0.1, m[1], z0 + hgt * 0.2)], { w: 0.9 * V.dpr, a: 0.7, seed: seed + 9 }); }   // a crack down the face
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
// A pair of rails share the strain along the bridge. End posts are fixed.
const rails=new Float64Array(11), post=document.getElementById('post');
function strain(count,force){
  const load=rails.map((_,k)=>force*Math.max(0,1-Math.abs(k-post.value)/3));
  for(let i=0;i<count;i++)rails.set(HyperBench.sites(rails,load,
    ()=>Array.from(rails,(_,k)=>({x:.25*k,y:0,z:0}))));
  if(still)frame(0);
}
document.getElementById('pull').onclick=()=>strain(16,1);
document.getElementById('letGo').onclick=()=>strain(40,0);
document.querySelector('[data-material]').addEventListener('materialclear',()=>{
  rails.fill(0);
  if(still)frame(0);
});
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
  if (kind === 'bridge') for (const s of [1, -1]) { const pts = []; for (let k = 0; k <= 10; k++) { const u = k / 10; pts.push(pr(x0 + dx * u + nx * s * 1.05, y0 + dy * u + ny * s * 1.05, z0 + (z1 - z0) * u + 1.1 - (0.5 - 90*rails[k]) * Math.sin(u * Math.PI))); } if(R===RAMPS[2]){g.fillStyle=Pyro.ink(.95);g.beginPath();g.arc(...pts[+post.value],3*V.dpr,0,TAU);g.fill();} P.line(pts, { w: 0.9 * V.dpr, a: 0.7, seed: seed + s }); for (const k of [0, 10]) P.line([pts[k], pr(x0 + dx * k / 10 + nx * s * 1.05, y0 + dy * k / 10 + ny * s * 1.05, z0 + (z1 - z0) * k / 10)], { w: 1.3 * V.dpr, a: 0.9, seed: seed + k }); }   // rope rails on posts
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
    cliffs(L.P, base, L.z, C.seed + 13, false); texture(L.P, L.z, L.tex, C.seed + 17, lv.filter(M => !M.sunk && M.z > L.z).map(M => M.P)); }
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

function frame(t) {
  V = view(); P = Vivarium.kit(g);
  g.setTransform(1, 0, 0, 1, 0, 0); Vivarium.sky(g, V, SKY, t);
  const items = [];
  for (const C of CH) items.push({ d: dep(C.c[0], C.c[1]) - C.z * 3, f: () => drawChunk(C, t) });
  RAMPS.forEach((R, k) => !CH.some(C => inside(C.P, R[0], R[1]) && inside(C.P, R[3], R[4]) && Math.abs(R[2] - C.z) < 6 && Math.abs(R[5] - C.z) < 6) && items.push({ d: dep((R[0] + R[3]) / 2, (R[1] + R[4]) / 2) - Math.max(R[2], R[5]) * 3 + 0.5, f: () => ramp(R, 700 + k * 31) }));
  items.sort((a, b) => b.d - a.d); for (const it of items) it.f();
  // the pond rains upwards: drops leave the water and rise into the dune's soil
  for (let k = 0; k < 60; k++) { const u = (t * 0.08 + hn(k * 3.3)) % 1, x = 9 + (hn(k) - 0.5) * 6, y = -9 + (hn(k + 9) - 0.5) * 5 + u * 12, z = -1.6 + u * 11, q = pr(x, y, z);
    g.fillStyle = Pyro.tint('sea', 0.75 * Math.sin(u * Math.PI)); g.beginPath(); g.ellipse(q[0], q[1], 1.6 * V.dpr, 3 * V.dpr, 0, 0, TAU); g.fill(); }
  if(!names.checked)return;
  g.globalAlpha = 0.9;
  const lab = (s, x, y, z) => { const q = pr(x, y, z); g.font = `700 italic ${17 * V.dpr}px Georgia, serif`; const w = g.measureText(s).width; g.fillStyle = 'rgba(244,230,200,.75)'; g.fillRect(q[0] - w / 2 - 4 * V.dpr, q[1] - 15 * V.dpr, w + 8 * V.dpr, 20 * V.dpr); P.label(s, q[0], q[1], { size: 17 * V.dpr, align: 'center', bold: true }); };
  lab('meadow (ground floor)', -8, -12, 0.5); lab('dune, floating over the meadow', 9, 3, 19); lab('moss top', -2, 16, 28); lab('floating stairs', 5, 15, 21);
  lab('fen, below', -24, -24, -12); lab('ledge', -20, 0, 10); lab('bridge over the meadow', -11, -4, 13); lab('the pond rains upwards', 13, -13, 2); lab('shade of the dune', 6, 0, 0.5);
  g.globalAlpha = 1;
}
const SKY = { seed: 5, sky: null };
const still = new URLSearchParams(location.search).has('still');
const names=document.getElementById('names');
names.checked=still;
names.onchange=post.oninput=()=>{if(still)frame(0)};
function loop(ts) { frame(ts / 1000); if (!still) requestAnimationFrame(loop); }
requestAnimationFrame(loop);
addEventListener('keydown', e => { if (e.key === 'q') ROT -= 0.2; if (e.key === 'e') ROT += 0.2; });
</script>
</body>
</html>
