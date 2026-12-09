/* inkbug.js: the critters toy's bug renderer (walk/web/page.html: inkBody, limb, drawLeg3, spiderLeg, drawMilli, refined from the
   owner's spider drawings and pyrography board), lifted out so other toys draw the SAME bugs (owner, 2026-12-09: "I want the bugs to
   look like the main critters toy"). The function bodies below are copied unchanged by docs/style/inkbug_build.py; only the globals
   they read (canvas g, scale sc, pixel px, the height lift P3, the look, the frame) come from InkBug.milli's arguments.
   Use: InkBug.bug(g, body, (or InkBug.milli) { sc, frame, lift: [ux, uy] (world vector per metre of height, U*tan(tilt)), look })
   with g already set to the world transform (metres), as the critters toy does, and body a VBUG.VMilli. */
(function (root) {
'use strict';
let curType = 'libbug', g = null, sc = 40, px = 1 / 40, frame = 0, look = null, env = null, LX = 0, LY = 0;
const have = new Set(), rhythm = false, ctl = null, phaseCol = () => null, drawAntennae = () => {};
const P3 = (x, y, z) => [x + LX * z, y + LY * z];
const LIGHT = [0.35, 0.45];
const PAPER = root.Pyro ? root.Pyro.PALE : '#efe6d2';
const ink = a => `rgba(${look.ink[0]},${look.ink[1]},${look.ink[2]},${a})`;
const hsh = (a, b, c = 0) => { let h = (a * 374761393 + b * 668265263 + c * 2147483647) ^ look.id; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const boil = () => Math.floor(frame / 6);
// ---- copied from walk/web/page.html ----
function path(pts, wob, id) {
  g.beginPath();
  for (let k = 0; k < pts.length; k++) {
    let [x, y] = pts[k];
    if (wob) { const j = (hsh(id, k, boil()) - 0.5) * 2 * wob * px, j2 = (hsh(id + 7, k, boil()) - 0.5) * 2 * wob * px; x += j; y += j2; }
    k ? g.lineTo(x, y) : g.moveTo(x, y);
  }
}
function stroke(pts, wpx, col, id, wob = 0.5) { path(pts, wob, id); g.lineWidth = wpx * px; g.strokeStyle = col; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); }
function dots(n, fn, id, col, sz = 1.2) { g.fillStyle = col; for (let k = 0; k < n; k++) { const [x, y, s] = fn(hsh(id, k), hsh(id, k + 991), hsh(id, k + 1777)); const d = (sz * (0.6 + 0.8 * (s ?? 0.5))) * px; g.fillRect(x - d / 2, y - d / 2, d, d); } }
function resample(pts, step) {                     // evenly spaced points along a polyline
  const out = [pts[0]]; let carry = 0;
  for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], L = Math.hypot(b[0] - a[0], b[1] - a[1]); let t = step - carry;
    while (t <= L) { out.push([a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L]); t += step; } carry = L - (t - step); }
  out.push(pts[pts.length - 1]); return out;
}
function spineNormals(sp) { return sp.map((p, i) => { const a = sp[Math.max(0, i - 1)], b = sp[Math.min(sp.length - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1; return [-dy / L, dx / L]; }); }
function softMax(vals, p = 5) { let s = 0; for (const v of vals) if (v > 0) s += v ** p; return s ** (1 / p); }
function outline(spine, nrm, rad, z) {            // closed outline from a spine (world xy), unit normals and radii
  const L = [], Rr = [];
  for (let i = 0; i < spine.length; i++) { const [x, y] = spine[i], [nx, ny] = nrm[i], r = rad[i]; L.push(P3(x + nx * r, y + ny * r, z)); Rr.push(P3(x - nx * r, y - ny * r, z)); }
  return L.concat(Rr.reverse());
}
const WH = (a, b) => { let h = Math.imul(a | 0, 374761393) ^ Math.imul(b | 0, 668265263); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };   // a hash that does not depend on the watched bug's look
function burnShade(P, dark = 1, path = null) {    // P: the shadow's outline, already the current path (or given as a kept path)
  if (sc < 14) { g.fillStyle = `rgba(60,38,18,${0.3 * dark})`; path ? g.fill(path) : g.fill(); return; }     // from far away: a flat dark, no hatching (detail by level)
  g.fillStyle = `rgba(70,44,22,${0.12 * dark})`; path ? g.fill(path) : g.fill();
  const L = Math.hypot(LIGHT[0], LIGHT[1]), ux = LIGHT[0] / L, uy = -LIGHT[1] / L, nx = -uy, ny = ux; let t0 = Infinity, t1 = -Infinity, s0 = Infinity, s1 = -Infinity;
  for (const [x, y] of P) { const t = x * nx + y * ny, q = x * ux + y * uy; t0 = Math.min(t0, t); t1 = Math.max(t1, t); s0 = Math.min(s0, q); s1 = Math.max(s1, q); }
  const gap = Math.max(3.2 * px, 0.045); if ((t1 - t0) / gap > 400) return;
  g.save(); path ? g.clip(path) : g.clip(); g.beginPath();
  for (let k = Math.ceil(t0 / gap); k * gap <= t1; k++) { const t = k * gap, j = (WH(k, 7) - 0.5) * gap * 0.5, a0 = s0 + WH(k, 1) * 0.3, cut = WH(k, 3) < 0.35 ? s0 + (s1 - s0) * WH(k, 5) : null;   // each line a little off true, some lifted once
    g.moveTo((t + j) * nx + a0 * ux, (t + j) * ny + a0 * uy);
    if (cut !== null) { g.lineTo((t + j) * nx + cut * ux, (t + j) * ny + cut * uy); g.moveTo((t + j) * nx + (cut + 0.12) * ux, (t + j) * ny + (cut + 0.12) * uy); }
    g.lineTo((t - j) * nx + s1 * ux, (t - j) * ny + s1 * uy); }
  g.lineWidth = 1.05 * px; g.strokeStyle = `rgba(60,36,16,${0.4 * dark})`; g.lineCap = 'round'; g.stroke(); g.restore();
}
function shadowOf(spine, nrm, rad) {
  const L = [], Rr = []; for (let i = 0; i < spine.length; i++) { const [x, y] = spine[i], [nx, ny] = nrm[i], r = rad[i] * 1.05; L.push([x + nx * r + LIGHT[0], y + ny * r - LIGHT[1]]); Rr.push([x - nx * r + LIGHT[0], y - ny * r - LIGHT[1]]); }
  const p = L.concat(Rr.reverse()); g.beginPath(); p.forEach((q, k) => k ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); burnShade(p);
}
function inkBody(poly0, id, spineFlat, rad, opt = {}) {
  // Drawn after the owner's pyrography board (docs/style/STYLE.md): a contour that wanders a little like a hand-held burner (fixed per
  // bug, it does not boil), a heavier burnt line on the shadow side, stippling packed against the rim and thinning inwards, short curved
  // hatching across the shadow half so each segment reads as round, and a fringe of short hairs.
  const n = spineFlat.length, m = poly0.length, LX = 0.61, LY = -0.79, ph = [hsh(id, 1) * 6.28, hsh(id, 2) * 6.28, hsh(id, 3) * 6.28];
  const si = k => k < n ? k : Math.max(0, 2 * n - 1 - k), out = [], shade = [];
  const poly = poly0.map((q, k) => { const i = si(k), c = spineFlat[i]; let ox = q[0] - c[0], oy = q[1] - c[1]; const L = Math.hypot(ox, oy) || 1; ox /= L; oy /= L; out.push([ox, oy]); shade.push(Math.max(0, ox * LX + oy * LY));
    const w = (0.55 * Math.sin(k * 0.21 + ph[0]) + 0.3 * Math.sin(k * 0.47 + ph[1]) + 0.15 * Math.sin(k * 0.93 + ph[2])) * Math.min(0.03, 0.09 * rad[i]); return [q[0] + ox * w, q[1] + oy * w]; });
  const mid = (P, k) => { const a = P[(k + m) % m], b = P[(k + 1) % m]; return [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; };
  const curve = P => { g.beginPath(); const s0 = mid(P, -1); g.moveTo(s0[0], s0[1]); for (let k = 0; k < m; k++) { const q = mid(P, k); g.quadraticCurveTo(P[k][0], P[k][1], q[0], q[1]); } g.closePath(); };   // a smooth closed curve through the contour, not a polygon
  const runs = (test, wpx, col) => { g.beginPath(); for (let k = 0; k < m; k++) if (test(k)) { const a = mid(poly, k - 1), b = mid(poly, k); g.moveTo(a[0], a[1]); g.quadraticCurveTo(poly[k][0], poly[k][1], b[0], b[1]); } g.lineWidth = wpx; g.strokeStyle = col; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); };
  curve(poly);
  g.fillStyle = PAPER; g.fill(); if (look.wash) { g.fillStyle = `rgba(${look.wash[0]},${look.wash[1]},${look.wash[2]},${look.washA || 0.25})`; g.fill(); }
  g.save(); g.clip();
  const rmax = Math.max(...rad);
  g.lineJoin = 'round'; g.strokeStyle = 'rgba(130,85,45,0.26)'; g.lineWidth = rmax * 0.8; g.stroke();          // burned rim
  g.strokeStyle = 'rgba(110,70,35,0.30)'; g.lineWidth = rmax * 0.32; g.stroke();
  runs(k => shade[k] > 0.2, rmax * 1.1, 'rgba(110,70,35,0.20)');                                               // deeper burn on the shadow side
  const step = 3;
  if (sc >= 16) for (let i = 0; i < n; i += step) {     // detail by level: from far away a body is contour and shadow only                                                                    // stipple packed against the rim, thinning inwards, heavier on the shadow side
    const [x, y] = spineFlat[i], r = rad[i], nd = Math.min(34, Math.round(r * sc * 1.15));
    dots(nd, (u, v, w) => { const t = u * 2 * Math.PI, sh = Math.max(0, Math.cos(t) * LX + Math.sin(t) * LY), rr = r * (1 - (0.2 + 0.4 * sh) * v * v); return w < 0.16 + 0.84 * sh ? [x + rr * Math.cos(t), y + rr * Math.sin(t), 0.3 + 0.7 * sh] : [-1e9, -1e9, 0]; }, id * 131 + i, ink(0.62), 1.8);
  }
  if (sc >= 16) { g.beginPath();                                                                          // short curved hatching across the shadow half
    for (let i = 2; i < n - 2; i += 2) { const r = rad[i]; if (r * sc < 5) continue; const a = spineFlat[i - 1], b = spineFlat[i + 1], c = spineFlat[i]; let tx = b[0] - a[0], ty = b[1] - a[1]; const L = Math.hypot(tx, ty) || 1; tx /= L; ty /= L;
      let nx = -ty, ny = tx, d = nx * LX + ny * LY; if (d < 0) { nx = -nx; ny = -ny; d = -d; } if (d < 0.25) continue;
      const len = r * (0.22 + 0.3 * hsh(id + 5, i)) * d, bow = r * 0.1 * (hsh(id + 6, i) - 0.3), j = (hsh(id + 7, i) - 0.5) * 0.05;
      g.moveTo(c[0] + nx * r * 0.97 + tx * j, c[1] + ny * r * 0.97 + ty * j); g.quadraticCurveTo(c[0] + nx * (r * 0.97 - len * 0.5) + tx * (j + bow), c[1] + ny * (r * 0.97 - len * 0.5) + ty * (j + bow), c[0] + nx * (r * 0.97 - len) + tx * j, c[1] + ny * (r * 0.97 - len) + ty * j); }
    g.lineWidth = 1.05 * px; g.strokeStyle = ink(0.42); g.lineCap = 'round'; g.stroke(); }
  if (opt.hatch) { g.beginPath();                                                                         // the 'hatch' coat: ribs across the body that follow its roundness, each a little different
    for (let i = 2; i < n - 2; i += 2) { const r = rad[i]; if (r * sc < 5 || hsh(id + 11, i) < 0.25) continue; const a = spineFlat[i - 1], b = spineFlat[i + 1], c = spineFlat[i]; let tx = b[0] - a[0], ty = b[1] - a[1]; const L = Math.hypot(tx, ty) || 1; tx /= L; ty /= L;
      const nx = -ty, ny = tx, f0 = 0.5 + 0.45 * hsh(id + 12, i), f1 = 0.5 + 0.45 * hsh(id + 13, i), bw = r * 0.3;
      g.moveTo(c[0] + nx * r * f0, c[1] + ny * r * f0); g.quadraticCurveTo(c[0] + tx * bw, c[1] + ty * bw, c[0] - nx * r * f1, c[1] - ny * r * f1); }
    g.lineWidth = 1.0 * px; g.strokeStyle = ink(0.38); g.lineCap = 'round'; g.stroke(); }
  g.restore();
  { const jb = boil(), J = poly.map(([x, y], k) => [x + (hsh(id, k, jb) - 0.5) * 1.2 * px, y + (hsh(id + 7, k, jb) - 0.5) * 1.2 * px]); curve(J); g.lineWidth = 2.0 * px; g.strokeStyle = ink(0.9); g.lineJoin = 'round'; g.stroke(); }
  runs(k => shade[k] > 0.3, 3.4 * px, ink(0.9));                                                              // the line thickens where the burner lingered: the shadow side
  if (sc > 25) { curve(poly.map(([x, y], k) => [x + (1.1 + 0.8 * hsh(id + 3, k)) * px, y - 0.9 * px])); g.lineWidth = 0.9 * px; g.strokeStyle = ink(0.36); g.stroke(); }
  if (opt.fuzz !== false && sc > 24) { g.beginPath();                                                     // a fringe of short hairs, swept back: on the head and chest, or all along a hairy bug
    for (let k = 0; k < m; k += 2) { const i = si(k); if (i < 2 || i >= n - 2 || (!look.hair && i > 0.36 * n) || hsh(id + 8, k) > (look.hair ? 0.85 : 0.6)) continue; const r = rad[i]; if (r * sc < 6) continue;
      const a = spineFlat[i], b = spineFlat[i + 1]; let tx = b[0] - a[0], ty = b[1] - a[1]; const L = Math.hypot(tx, ty) || 1; tx /= L; ty /= L; const len = (0.035 + 0.05 * hsh(id + 9, k)) * Math.min(1, r / 0.22), [ox, oy] = out[k];
      g.moveTo(poly[k][0], poly[k][1]); g.lineTo(poly[k][0] + (ox * 0.85 + tx * 0.55) * len, poly[k][1] + (oy * 0.85 + ty * 0.55) * len); }
    g.lineWidth = 0.95 * px; g.strokeStyle = ink(0.72); g.lineCap = 'round'; g.stroke(); }
}
function limb(a, b, w0, w1, id, col, bow) {  // a leg segment as on the board: a tapered, slightly bowed tube, swollen at its joints, two burnt edges (the shadow edge heavier) and a paper core
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1e-6, nx = -dy / L, ny = dx / L, W0 = Math.max(1.6, w0 * sc) * px, W1 = Math.max(1.0, w1 * sc) * px, N = 6, Lp = [], Rp = [], C = [];
  for (let k = 0; k <= N; k++) { const t = k / N, off = bow * L * 4 * t * (1 - t), cx = a[0] + dx * t + nx * off, cy = a[1] + dy * t + ny * off, w = (W0 + (W1 - W0) * t) * (1 + 0.3 * Math.exp(-((t / 0.14) ** 2)) + 0.24 * Math.exp(-(((1 - t) / 0.14) ** 2))) / 2;
    C.push([cx, cy]); Lp.push([cx + nx * w, cy + ny * w]); Rp.push([cx - nx * w, cy - ny * w]); }
  if (W0 < 3.4 * px || look.solidLegs) { stroke(C, (W0 + W1) / 2 / px + 1.3, col || ink(0.92), id, 0.4); return C; }
  g.beginPath(); Lp.forEach((p, k) => k ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); for (let k = N; k >= 0; k--) g.lineTo(Rp[k][0], Rp[k][1]); g.closePath(); g.fillStyle = PAPER; g.fill();
  const sL = nx * 0.61 - ny * 0.79 > 0, dark = sL ? Lp : Rp, lite = sL ? Rp : Lp;
  stroke(lite, 1.05, col || ink(0.78), id + 1, 0.4); stroke(dark, 1.9, col || ink(0.95), id, 0.4);
  stroke(dark.slice(1, N).map((p, k) => [p[0] + (C[k + 1][0] - p[0]) * 0.4, p[1] + (C[k + 1][1] - p[1]) * 0.4]), 0.75, ink(0.38), id + 2, 0.7);
  return C;
}
function grooves(spine, nrm, rad, z, id) {        // draw a crease only where the outline pinches (a local minimum of the radius)
  for (let i = 2; i < rad.length - 2; i++) {
    if (rad[i] < rad[i - 1] && rad[i] <= rad[i + 1] && rad[i] < 0.92 * Math.max(rad[i - 2], rad[i + 2])) {
      const [x, y] = spine[i], [nx, ny] = nrm[i], r = rad[i] * 0.96, tx = -ny, ty = nx;
      stroke([P3(x + nx * r, y + ny * r, z), P3(x + tx * r * 0.25, y + ty * r * 0.25, z + r * 0.5), P3(x - nx * r, y - ny * r, z)], 1.6, ink(0.6), id + i, 0.5);
    }
  }
}
function knee3(h, f, Lf, Lt) {                      // two-link leg: knee in the vertical plane through hip and foot, bent upward
  const d = [f[0] - h[0], f[1] - h[1], f[2] - h[2]], D = Math.hypot(...d) || 1e-6, u = d.map(v => v / D);
  const dd = Math.min(D, Lf + Lt - 1e-3), a = (Lf * Lf - Lt * Lt + dd * dd) / (2 * dd), hk = Math.sqrt(Math.max(0, Lf * Lf - a * a));
  let up = [-u[2] * u[0], -u[2] * u[1], 1 - u[2] * u[2]]; const n = Math.hypot(...up) || 1; up = up.map(v => v / n);
  return [h[0] + u[0] * a + up[0] * hk, h[1] + u[1] * a + up[1] * hk, h[2] + u[2] * a + up[2] * hk];
}
function drawLeg3(i, h, f, wid) {
  if (look.compact) return spiderLeg(i, h, f, wid);
  const Lf = 0.62 * look.legLen, Lt = 0.74 * look.legLen, k = knee3(h, f, Lf, Lt), col = rhythm ? phaseCol(ctl.phi[i], 0.95) : null, lw = 0.11 * look.legW * wid;
  stroke([[h[0] + LIGHT[0] * 0.6, h[1] - LIGHT[1] * 0.6], [k[0] + LIGHT[0] * (1 + k[2]), k[1] - LIGHT[1] * (1 + k[2])], [f[0] + LIGHT[0] * (0.2 + f[2]), f[1] - LIGHT[1] * (0.2 + f[2])]], lw * sc * 0.7, 'rgba(90,60,30,0.10)', 8000 + i, 0);
  const H = P3(...h), K = P3(...k), F = P3(...f);
  const sg = v => v < 0 ? -1 : 1, kr = Math.max(1.5 * px, lw * 0.62);
  limb(H, K, lw * 1.4, lw * 0.92, 100 + i * 7, col, 0.07 * sg(K[0] - H[0])); const T = limb(K, F, lw * 0.9, lw * 0.36, 200 + i * 7, col, -0.045 * sg(F[0] - K[0]));
  g.fillStyle = col || ink(0.95);                                    // joints as small dark knots: the knee, a lesser one down the shin, and where the leg leaves the body
  for (const [x, y, r] of [[K[0] + (hsh(300 + i, 1) - 0.5) * kr * 0.5, K[1] + (hsh(300 + i, 2) - 0.5) * kr * 0.5, kr], [K[0] - (hsh(300 + i, 1) - 0.5) * kr * 0.6, K[1] + (hsh(300 + i, 3) - 0.5) * kr * 0.6, kr * 0.8], [T[4][0], T[4][1], kr * 0.5], [H[0], H[1], kr * 0.6]]) { g.beginPath(); g.arc(x, y, r, 0, 2 * Math.PI); g.fill(); }
  if (look.hair && sc > 22) for (let q = 1; q < 4; q++) { const t = q / 4, x = K[0] + (F[0] - K[0]) * t, y = K[1] + (F[1] - K[1]) * t; stroke([[x, y], [x + (F[0] - K[0]) * 0.07 + 0.05, y + (F[1] - K[1]) * 0.07 + 0.04]], 0.9, ink(0.7), 400 + i * 5 + q, 0); }
  stroke([F, [F[0] + (F[0] - K[0]) * 0.12, F[1] + (F[1] - K[1]) * 0.12 - 0.03]], 1.4, col || ink(0.95), 450 + i, 0);
  if (f[2] < 0.02) { g.beginPath(); g.arc(F[0], F[1], 1.7 * px, 0, 2 * Math.PI); g.fillStyle = ink(0.95); g.fill(); }
}
function spiderLeg(i, h, f, wid) {               // drawing only: the simulated hip and foot are kept; between them a high knee (from the two-link fit) and a fake ankle that arches the leg
  const L = look.legLen, k = knee3(h, f, 0.72 * L, 0.95 * L), col = rhythm ? phaseCol(ctl.phi[i], 0.95) : null, lw = 0.1 * look.legW * wid;
  const a = [k[0] + (f[0] - k[0]) * 0.55 + (f[0] - h[0]) * 0.06, k[1] + (f[1] - k[1]) * 0.55 + (f[1] - h[1]) * 0.06, k[2] * 0.62 + f[2] * 0.38];
  stroke([[h[0] + LIGHT[0] * 0.6, h[1] - LIGHT[1] * 0.6], [k[0] + LIGHT[0] * (1 + k[2]), k[1] - LIGHT[1] * (1 + k[2])], [a[0] + LIGHT[0] * (1 + a[2]), a[1] - LIGHT[1] * (1 + a[2])], [f[0] + LIGHT[0] * 0.2, f[1] - LIGHT[1] * 0.2]], lw * sc * 0.7, 'rgba(90,60,30,0.10)', 8000 + i, 0);
  const H = P3(...h), K = P3(...k), Aa = P3(...a), F = P3(...f), kr = Math.max(1.5 * px, lw * 0.7);
  limb(H, K, lw * 1.5, lw * 1.15, 100 + i * 7, col, 0.05); limb(K, Aa, lw * 1.1, lw * 0.8, 150 + i * 7, col, 0.04); limb(Aa, F, lw * 0.75, lw * 0.35, 200 + i * 7, col, -0.03);
  g.fillStyle = col || ink(0.95); for (const [x, y, r] of [[K[0], K[1], kr], [Aa[0], Aa[1], kr * 0.75], [H[0], H[1], kr * 0.7]]) { g.beginPath(); g.arc(x, y, r, 0, 2 * Math.PI); g.fill(); }
  if (look.hair && sc > 16) for (const [P0, P1, n] of [[K, Aa, 3], [Aa, F, 3]]) for (let q = 1; q <= n; q++) { const t = q / (n + 1), x = P0[0] + (P1[0] - P0[0]) * t, y = P0[1] + (P1[1] - P0[1]) * t, dx = P1[0] - P0[0], dy = P1[1] - P0[1], Lq = Math.hypot(dx, dy) || 1;
    for (const sd of [1, -1]) stroke([[x, y], [x + dx / Lq * 0.06 - sd * dy / Lq * 0.06, y + dy / Lq * 0.06 + sd * dx / Lq * 0.06]], 0.9, ink(0.75), 400 + i * 9 + q * 2 + sd, 0); }   // bristles
  if (f[2] < 0.02) { g.beginPath(); g.arc(F[0], F[1], 1.7 * px, 0, 2 * Math.PI); g.fillStyle = ink(0.95); g.fill(); }
}
function eyesAt(cx, cy, rot, size, id) {
  const c = Math.cos(rot), s = Math.sin(rot), T = (u, v) => [cx + c * u - s * v, cy + s * u + c * v], n = look.eyes;
  const layout = n === 2 ? [[0, 0.5, 1]] .concat([[0, -0.5, 1]]) : n === 4 ? [[0.1, 0.3, 0.9], [0.1, -0.3, 0.9], [-0.3, 0.6, 0.7], [-0.3, -0.6, 0.7]] :
    [[0.15, 0.18, 1], [0.15, -0.18, 1], [0.05, 0.5, 0.75], [0.05, -0.5, 0.75], [-0.25, 0.3, 0.6], [-0.25, -0.3, 0.6], [-0.3, 0.62, 0.5], [-0.3, -0.62, 0.5]];
  for (const [u, v, r] of layout) { const [x, y] = T(u * size, v * size); g.beginPath(); g.arc(x, y, Math.max(1.4 * px, r * size * 0.22), 0, 2 * Math.PI); g.fillStyle = ink(0.95); g.fill();
    g.beginPath(); g.arc(x + 0.25 * r * size * 0.22, y + 0.25 * r * size * 0.22, Math.max(0.5 * px, r * size * 0.06), 0, 2 * Math.PI); g.fillStyle = PAPER; g.fill(); }
}
function drawMilli() {
  const [cc, psi] = env.shape(env.q), feet = env.feet(), hips = env.hips(), grip = env.grip(), P = env.P, Wd = q => env.world(q), zb = 0.26;
  const pts = [Wd([0.55, 0])].concat(cc.map(Wd)).concat([Wd([cc[P - 1][0] - 0.35 * Math.cos(psi[P - 1]), cc[P - 1][1] - 0.35 * Math.sin(psi[P - 1])])]);
  const sp = resample(pts, 0.07), nrm = spineNormals(sp);
  const pairPos = cc.map(Wd), rad = sp.map((p, j) => { const lobes = pairPos.map(q => 0.3 * Math.sqrt(Math.max(0, 1 - (Math.hypot(p[0] - q[0], p[1] - q[1]) / 0.62) ** 2)));
    const hd = 0.27 * Math.sqrt(Math.max(0, 1 - (Math.hypot(p[0] - pts[0][0], p[1] - pts[0][1]) / 0.42) ** 2)); return Math.max(0.015, softMax(lobes.concat([hd]), 6)); });
  shadowOf(sp, nrm, rad);
  const legs = [];
  for (let i = 0; i < env.n; i++) { if (!env.alive[i]) continue; const k = i >> 1, ang = env.th + psi[k], sd = env.side[i], cw = Wd(cc[k]), hp = [cw[0] - Math.sin(ang) * sd * 0.24, cw[1] + Math.cos(ang) * sd * 0.24], fp = Wd(feet[i]);
    legs.push([i, [hp[0], hp[1], zb], [fp[0], fp[1], grip[i] < 0.5 ? 0.18 * env.h[i] + 0.04 : 0], cw[1]]); }
  for (const L of legs) if (L[2][1] > L[3]) drawLeg3(L[0], L[1], L[2], 0.75);
  inkBody(outline(sp, nrm, rad, zb), 1000, sp.map(p => P3(p[0], p[1], zb)), rad, { hatch: look.pattern === 'hatch' });
  grooves(sp, nrm, rad, zb, 1100);
  for (const L of legs) if (L[2][1] <= L[3]) drawLeg3(L[0], L[1], L[2], 0.75);
  for (const sd of [1, -1]) stroke([Wd([0.6, sd * 0.12]), Wd([0.95, sd * (0.38 + 0.08 * Math.sin(frame * 0.2 + sd))]), Wd([1.3, sd * (0.46 + 0.1 * Math.cos(frame * 0.23))])].map(q => P3(q[0], q[1], zb)), 1.3, ink(0.85), 1310 + sd, 0.3);
  if (have.has('avoid') && !look.spider) drawAntennae(Wd([0.9, 0]));
  const e = Wd([0.5, 0]); eyesAt(...P3(e[0], e[1], zb + 0.08), env.th, 0.22, 1320);
}
function chaikin(P, it) {                             // round off the corners of a polyline (its ends stay put): bends flow instead of kinking at each joint
  for (let r = 0; r < it; r++) { const Q = [P[0]]; for (let i = 0; i < P.length - 1; i++) { const a = P[i], b = P[i + 1]; Q.push([0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]], [0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]]); } Q.push(P[P.length - 1]); P = Q; }
  return P;
}
function blurR(r, w, from = 0) {                     // smooth a radius profile along the spine (from index `from` on): neighbouring segments melt into one another
  if (!w) return r; const out = r.slice();
  for (let i = from; i < r.length; i++) { let s = 0, ws = 0; for (let j = -2 * w; j <= 2 * w; j++) { const k = i + j; if (k < from || k >= r.length) continue; const q = Math.exp(-(j * j) / (w * w)); s += r[k] * q; ws += q; } out[i] = s / ws; }
  return out;
}
const nearIdx = (sp, q) => { let b = 0, bd = Infinity; sp.forEach((p, j) => { const d = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2; if (d < bd) { bd = d; b = j; } }); return b; };
function creaseAt(sp, nrm, rad, j, z, id, wpx, a, bulge = 0.25, f = 0.96) {   // a fake joint: a crease around the body at spine index j, bowed backwards over the round back
  j = Math.max(1, Math.min(sp.length - 2, j)); const [x, y] = sp[j], [nx, ny] = nrm[j], r = rad[j] * f, tx = -ny, ty = nx;
  stroke([P3(x + nx * r, y + ny * r, z), P3(x + nx * r * 0.55 + tx * r * bulge * 0.8, y + ny * r * 0.55 + ty * r * bulge * 0.8, z + r * 0.3), P3(x + tx * r * bulge, y + ty * r * bulge, z + r * 0.45),
    P3(x - nx * r * 0.55 + tx * r * bulge * 0.8, y - ny * r * 0.55 + ty * r * bulge * 0.8, z + r * 0.3), P3(x - nx * r, y - ny * r, z)], wpx, ink(a), id, 0.35);
}
function segForms(segs, kind) {
  const N = segs.length, sup = (u, e) => Math.abs(u) >= 1 ? 0 : Math.sqrt(1 - Math.abs(u) ** e), gs = (u, c, w) => Math.exp(-(((u - c) / w) ** 2));
  const tear = (u, pk) => u >= 1 || u <= -1 ? 0 : u > pk ? Math.sqrt(1 - ((u - pk) / (1 - pk)) ** 2) : (t => Math.pow(1 - t, 0.8) * (1 + 0.8 * t))((pk - u) / (1 + pk));   // round in front, drawn out to a point behind
  const big = look.abdomen * 0.8 + 0.2, lastAb = N > 1 && segs[N - 1].m === 0, plated = kind === 'centi' || kind === 'milli';
  const F = segs.map((sg, k) => { const h = sg.W / 2, m = sg.m;
    const role = k === 0 && m === 0 ? 'head' : k === N - 1 && m === 0 ? 'abdomen' : m === 0 && N <= 6 && k === N - 2 && lastAb ? 'waist' : m === 0 && N <= 6 && k === 1 ? 'neck' : 'trunk';
    if (role === 'head') return kind === 'ant' ? u => h * 1.3 * (1 - 0.28 * u / 1.15) * sup(u / 1.15, 2.2)          // a big heart-shaped head, widest behind
      : plated ? u => h * 1.12 * sup(u / 1.1, 2.6) : kind === 'cater' ? u => h * 0.86 * sup(u / 0.95, 2.1)          // the caterpillar's head: a round capsule, narrower than the body
      : kind === 'insect' ? u => h * 0.92 * (1 - 0.1 * u) * sup((u + 0.15) / 0.95, 2.6)                               // a beetle's head, short and sunk into the shield
      : u => h * 1.05 * (1 - 0.18 * u / 1.1) * sup(u / 1.1, 2.3);
    if (role === 'abdomen') { const e = big + 0.16;
      return look.spider ? u => h * big * (1 - 0.2 * u / e) * sup(u / e, 2.2)                                     // the board's spider: a globe, fuller behind
        : plated ? u => h * 0.8 * tear(u / 1.1, 0.5) : kind === 'cater' ? u => h * 1.0 * sup(u / 1.15, 2.4)
        : kind === 'insect' ? u => h * big * 0.98 * (1 + 0.07 * (u - 0.3) / (e + 0.3)) * sup((u - 0.3) / (e + 0.3), 2.4)   // wing cases: one oval, round behind, reaching forward over the rear of the chest
        : u => h * big * (kind === 'ant' ? 1.08 : 1) * tear(u / e, kind === 'ant' ? 0.2 : 0.35); }
    if (role === 'waist') return kind === 'ant' ? u => h * (0.13 + 0.3 * gs(u, 0.05, 0.42)) * sup(u / 0.95, 2)     // a thin stalk with one knot (the node) on it
      : u => h * 0.42 * sup(u / 0.75, 2);
    if (role === 'neck') return kind === 'ant' ? u => h * 0.36 * (1 - 0.3 * u) * sup(u / 1.2, 2) : u => h * 0.5 * (1 - 0.25 * u) * sup(u / 1.2, 2);
    if (kind === 'ant' && m >= 2) return u => h * 0.74 * (1 + 0.22 * gs(u, 0.5, 0.35) - 0.12 * gs(u, -0.1, 0.25)) * sup(u / 1.04, 2.4);   // a slim chest: a hump in front, a saddle, the rear part
    if (kind === 'insect' && m >= 2) return u => h * (1.25 - 0.3 * Math.max(0, u)) * sup(u / 1.04, 3.2);                              // the shield, widest behind; its rear slips under the wing cases
    return look.spider ? u => h * (1 - 0.2 * u) * sup(u / 1.06, 2.4) : plated ? u => h * (1 - 0.12 * u) * sup(u / 1.02, 8)   // back plates: squarish, a little wider behind
      : kind === 'cater' ? u => h * 1.08 * sup(u / 1.3, 2.2) : m >= 2 ? u => h * (1 + 0.1 * u) * sup(u / 1.06, 3) : u => h * sup(u / 1.08, 2.6); });
  F.p = plated ? 14 : 7; return F;
}
function stubLeg(h, f, len, w, grip, id, pro) {      // a caterpillar's leg, drawn short under the body: it points where the simulated foot is, but stays a stub (true legs: pointed and dark-tipped; prolegs: fat, with a ring of hooks)
  const dx = f[0] - h[0], dy = f[1] - h[1], L = Math.hypot(dx, dy) || 1e-6, ux = dx / L, uy = dy / L, l = Math.min(L, len), up = grip < 0.5 ? 0.06 : 0, zb = h[2];
  const A = P3(h[0], h[1], zb * 0.55), M = P3(h[0] + ux * l * 0.55, h[1] + uy * l * 0.55, up + 0.04), E = P3(h[0] + ux * l, h[1] + uy * l, up);
  if (pro) { limb(A, E, w * 1.15, w * 0.95, id, null, 0.0); const nx = -uy, ny = ux; stroke([[E[0] + nx * w * 0.5, E[1] + ny * w * 0.5], [E[0] + ux * w * 0.25, E[1] + uy * w * 0.25], [E[0] - nx * w * 0.5, E[1] - ny * w * 0.5]], 1.4, ink(0.85), id + 3, 0.2); }
  else { limb(A, M, w, w * 0.7, id, null, 0.05); limb(M, E, w * 0.65, w * 0.25, id + 1, null, -0.05); g.beginPath(); g.arc(E[0], E[1], Math.max(1.2 * px, w * 0.25), 0, 2 * Math.PI); g.fillStyle = ink(0.95); g.fill(); }
}
function abdomenMarks(w2, x, rx, ry) {
  if (look.pattern === 'bands') for (let k = -2; k <= 2; k++) { const u = x + k * rx * 0.32, v = ry * Math.sqrt(Math.max(0, 1 - ((u - x) / rx) ** 2)) * 0.9; stroke([w2([u + 0.04, v]), w2([u - 0.03, 0]), w2([u + 0.04, -v])], 1.6, ink(0.6), 120 + k, 0.6); }
  if (look.pattern === 'chevrons') for (let k = -1; k <= 2; k++) { const u = x + k * rx * 0.3; stroke([w2([u - 0.12, ry * 0.4]), w2([u + 0.06, 0]), w2([u - 0.12, -ry * 0.4])], 2.2, ink(0.75), 130 + k, 0.4); }
  if (look.pattern === 'stipple') { const [cx, cy] = w2([x, 0]); dots(160, (a, b) => { const t = a * 2 * Math.PI, r = Math.pow(b, 0.15); const p = w2([x + Math.cos(t) * rx * r, Math.sin(t) * ry * r]); return [p[0], p[1], 0.8]; }, 140, ink(0.7), 1.8); }
}
function speciesEyes(kd, c, th, hw, z, id) {          // eyes by kind: insects and ants two big compound eyes on the sides of the head, centipedes a cluster of simple eyes, caterpillars a small arc of six
  const cs = Math.cos(th), sn = Math.sin(th), T = (u, v) => P3(c[0] + cs * u - sn * v, c[1] + sn * u + cs * v, z), D = (x, y, r, col) => { g.beginPath(); g.arc(x, y, r, 0, 2 * Math.PI); g.fillStyle = col; g.fill(); };
  for (const sd of [1, -1]) {
    if (kd === 'insect' || kd === 'ant') { const [x, y] = T(kd === 'ant' ? 0.02 : 0.06, sd * hw * 0.78), rx = Math.max(1.6 * px, hw * (kd === 'ant' ? 0.26 : 0.3)), ry = rx * 0.72;
      g.beginPath(); g.ellipse(x, y, rx, ry, th, 0, 2 * Math.PI); g.fillStyle = ink(0.92); g.fill();
      if (sc > 30) dots(10, (a, b) => { const t = a * 2 * Math.PI, rr = Math.sqrt(b) * 0.8; return [x + Math.cos(t) * rx * rr, y + Math.sin(t) * ry * rr, 0.2]; }, id + sd, `rgba(239,230,210,0.5)`, 0.9);   // facets catching the light
      D(x - rx * 0.25, y - ry * 0.3, Math.max(0.5 * px, rx * 0.22), PAPER); }
    else if (kd === 'centi' || kd === 'milli') for (const [u, v] of [[0.0, 0.62], [-0.07, 0.7], [-0.04, 0.8], [-0.12, 0.76]]) { const [x, y] = T(u, sd * hw * v); D(x, y, Math.max(1.0 * px, hw * 0.08), ink(0.92)); }
    else if (kd === 'cater') for (let k = 0; k < 6; k++) { const a = 0.4 + k * 0.22, [x, y] = T(0.1 + 0.55 * hw * Math.cos(a), sd * hw * 0.62 * Math.sin(a) + sd * 0.02); D(x, y, Math.max(0.8 * px, hw * 0.05), ink(0.95)); }
  }
}
function drawBug() {
  const [cc, psi] = env.shape(env.q), feet = env.feet(), hips = env.hips(), grip = env.grip(), segs = env.segs, Wd = q => env.world(q), zb = env.belly ? 0.18 : 0.3, N = segs.length, kd = curType === 'vbug' || curType === 'seebug' || curType === 'libbug' ? 'milli' : curType;
  const dir = k => [Math.cos(psi[k]), Math.sin(psi[k])], end = (k, f) => [cc[k][0] + f * segs[k].L / 2 * dir(k)[0], cc[k][1] + f * segs[k].L / 2 * dir(k)[1]];
  const pts = [Wd(end(0, 1.2))]; for (let k = 0; k < N; k++) { pts.push(Wd(cc[k])); pts.push(Wd(end(k, -1))); }
  pts.push(Wd(end(N - 1, -(N > 1 && segs[N - 1].m === 0 ? Math.max(1.2, look.abdomen * 0.8 + 0.42) : 1.2))));   // the spine runs as far as the abdomen's tip, so its form is not cut off
  const sp = resample(chaikin(pts, 2), 0.06), nrm = spineNormals(sp), cw = cc.map(Wd);
  const forms = segForms(segs, kd), dW = segs.map((sg, k) => [Math.cos(env.th + psi[k]), Math.sin(env.th + psi[k])]);
  let rad = sp.map(p => Math.max(0.04, softMax(segs.map((sg, k) => forms[k](((p[0] - cw[k][0]) * dW[k][0] + (p[1] - cw[k][1]) * dW[k][1]) / (sg.L / 2))), forms.p)));
  const jIdx = cc.slice(0, N - 1).map((_, k) => nearIdx(sp, Wd(end(k, -1))));          // where each joint between segments lies on the spine
  const soft = kd === 'cater', shingled = kd === 'centi' || kd === 'milli';
  if (soft && N > 2) { const j0 = jIdx[0] + 2, tl = rad.length; rad = blurR(rad, 5, j0); for (let j = j0; j < tl; j++) { const t = (j - j0) / Math.max(1, tl - 1 - j0); rad[j] *= 1.32 + 0.16 * Math.sin(Math.PI * Math.min(1, t * 1.15)); } }   // one plump tube, fullest in the middle
  if (shingled) rad = blurR(rad, 1, 0);
  shadowOf(sp, nrm, rad);
  const legs = [], midY = cw.reduce((a, q) => a + q[1], 0) / N, lw = kd === 'ant' ? 0.68 : shingled ? 0.72 : kd === 'insect' ? 0.95 : 0.85;
  for (let i = 0; i < env.n; i++) { if (!env.alive[i]) continue; const k = env.legSeg[i], ax = Wd([cc[k][0] + env.legX[i] * dir(k)[0], cc[k][1] + env.legX[i] * dir(k)[1]]), h0 = Wd(hips[i]), fp = Wd(feet[i]);
    const f = soft ? 1 : Math.min(1, 0.8 * forms[k](env.legX[i] / (segs[k].L / 2)) / (segs[k].W / 2)), hp = [ax[0] + (h0[0] - ax[0]) * f, ax[1] + (h0[1] - ax[1]) * f];   // the leg leaves the body inside the drawn outline
    legs.push([i, [hp[0], hp[1], zb], [fp[0], fp[1], grip[i] < 0.5 ? 0.2 * env.h[i] + 0.05 : 0], cw[k][1]]); }
  if (soft) for (const L of legs) { const k = env.legSeg[L[0]], pro = k > 3;   // all of a caterpillar's legs sit under it; only their ends peek out
      stubLeg(L[1], L[2], pro ? 0.3 : 0.36, pro ? 0.16 : 0.09, grip[L[0]], 1500 + L[0] * 5, pro); }
  else for (const L of legs) if (L[2][1] > L[3]) drawLeg3(L[0], L[1], L[2], lw * env.lens[L[0]]);
  inkBody(outline(sp, nrm, rad, zb), 1000, sp.map(p => P3(p[0], p[1], zb)), rad, { hatch: look.pattern === 'hatch' && !soft });
  const hf = end(0, 1), B3 = pts => pts.map(q => { const w = Wd(q); return P3(w[0], w[1], zb); }), wv = 0.06 * Math.sin(frame * 0.2), wv2 = 0.08 * Math.cos(frame * 0.23), hw = forms[0](0);
  if (soft) {                                                                                      // caterpillar: fake joints. A crease at every real joint, two fainter rings between, a breathing hole on each side, a line down the back
    jIdx.forEach((j, k) => { if (k === 0) return; creaseAt(sp, nrm, rad, j, zb, 1400 + k, 1.5, 0.55, 0.3);
      const j2 = k < jIdx.length - 1 ? jIdx[k + 1] : Math.min(sp.length - 4, j + (j - jIdx[k - 1]));
      if (sc >= 16) for (const f of [1 / 3, 2 / 3]) creaseAt(sp, nrm, rad, Math.round(j + (j2 - j) * f), zb, 1450 + k * 3 + f * 3, 0.9, 0.24, 0.2, 0.9);
      if (k >= 1 && sc >= 16) { const jm = Math.round((j + j2) / 2), [x, y] = sp[jm], [nx, ny] = nrm[jm], r = rad[jm] * 0.74;
        for (const sd of [1, -1]) { const [ex, ey] = P3(x + nx * r * sd, y + ny * r * sd, zb + 0.03); g.beginPath(); g.ellipse(ex, ey, Math.max(1.1 * px, r * 0.08), Math.max(0.8 * px, r * 0.05), env.th + psi[Math.min(N - 1, k)], 0, 2 * Math.PI); g.lineWidth = 1.1 * px; g.strokeStyle = ink(0.8); g.stroke(); } } });
    jIdx.forEach((j, k) => { if (k === 0) return; const j2 = k < jIdx.length - 1 ? jIdx[k + 1] : Math.min(sp.length - 4, j + (j - jIdx[k - 1])), jm = Math.round((j + j2) / 2), [x, y] = sp[jm], [nx, ny] = nrm[jm], [tx, ty] = [-ny, nx], r = rad[jm], Q = (u, v, z = 0.06) => P3(x + tx * u + nx * v, y + ty * u + ny * v, zb + z);
      if (look.pattern === 'bands') { g.beginPath(); g.ellipse(...Q(0, 0), r * 0.5, r * 0.28, env.th + psi[Math.min(N - 1, k)] + Math.PI / 2, 0, 2 * Math.PI); g.fillStyle = ink(0.28); g.fill(); }   // a dark saddle on each ring
      else if (look.pattern === 'chevrons') stroke([Q(-0.05, r * 0.45), Q(0.08, 0), Q(-0.05, -r * 0.45)], 2.0, ink(0.6), 1480 + k, 0.3);
      else if (look.pattern === 'stipple') for (const sd of [1, -1]) { const [ex, ey] = Q(0, sd * r * 0.32); g.beginPath(); g.arc(ex, ey, Math.max(1.2 * px, r * 0.11), 0, 2 * Math.PI); g.fillStyle = ink(0.7); g.fill(); g.beginPath(); g.arc(ex, ey, Math.max(0.6 * px, r * 0.045), 0, 2 * Math.PI); g.fillStyle = PAPER; g.fill(); }   // paired eye-spots
      else stroke([Q(-0.12, r * 0.62), Q(0.12, r * 0.62)], 2.2, ink(0.5), 1485 + k, 0.2); });   // a broken side stripe
    if (sc >= 16) { g.setLineDash([3 * px, 4 * px]); stroke(sp.slice(jIdx[0] + 3, sp.length - 4).filter((_, j) => j % 2 === 0).map(p => P3(p[0], p[1], zb + 0.05)), 1.0, ink(0.3), 1490, 0.3); g.setLineDash([]); }
    { const c0 = cw[0], [x, y] = P3(c0[0], c0[1], zb + 0.02), r = hw * 0.98;                                // the head capsule: darker, with its pale inverted-Y seam
      g.beginPath(); g.ellipse(x, y, r * 1.02, r * 0.98, env.th, 0, 2 * Math.PI); g.fillStyle = ink(0.24); g.fill();
      stroke(B3([[cc[0][0] + 0.18, 0], [cc[0][0] - 0.02, 0], [cc[0][0] - 0.12, 0.09]]), 1.1, 'rgba(239,230,210,0.75)', 1495, 0.2); stroke(B3([[cc[0][0] - 0.02, 0], [cc[0][0] - 0.12, -0.09]]), 1.1, 'rgba(239,230,210,0.75)', 1496, 0.2); }
  } else if (shingled) {                                                                           // centipede: each back plate's rear rim lies over the next, like shingles; a faint line down the middle
    jIdx.forEach((j, k) => { creaseAt(sp, nrm, rad, j, zb, 1400 + k, 2.0, 0.78, 0.32, 0.98); if (sc >= 16) creaseAt(sp, nrm, rad, j + 1, zb, 1460 + k, 0.9, 0.3, 0.32, 0.9); });
    if (sc >= 16) stroke(sp.slice(jIdx[0] + 2, sp.length - 3).filter((_, j) => j % 3 === 0).map(p => P3(p[0], p[1], zb + 0.06)), 0.9, ink(0.28), 1491, 0.3);
  } else grooves(sp, nrm, rad, zb, 1100);
  if (kd === 'ant' && N > 1 && segs[N - 1].m === 0) {                                            // the ant's rear: overlapping bands
    const c = cc[N - 1], d = dir(N - 1), a = segs[N - 1].L / 2 * (look.abdomen * 0.8 + 0.36);
    for (const f of [0.45, 0.05, -0.38]) { const j = nearIdx(sp, Wd([c[0] + d[0] * a * f, c[1] + d[1] * a * f])); creaseAt(sp, nrm, rad, j, zb, 1420 + f * 10, 1.4, 0.55, 0.35, 0.95); }
    const k3 = segs.findIndex(s => s.m >= 2); if (k3 > 0) creaseAt(sp, nrm, rad, nearIdx(sp, Wd(cc[k3])), zb, 1430, 1.0, 0.4, 0.15, 0.85);   // the seam across the chest
  }
  if (!soft && !shingled) segs.forEach((s, k) => { if (s.m === 0 && k > 0 && s.W > 0.8 && kd !== 'insect') { const [c2, s2] = [Math.cos(env.th + psi[k]), Math.sin(env.th + psi[k])]; abdomenMarks(p => { const q = [cw[k][0] + c2 * p[0] - s2 * p[1], cw[k][1] + s2 * p[0] + c2 * p[1]]; return P3(q[0], q[1], zb); }, 0, s.L / 2, s.W / 2); } });
  for (let i = 0; i < env.n; i++) if (!env.alive[i]) { const q = Wd(hips[i]); stroke([P3(q[0], q[1], zb), P3(q[0] + 0.1, q[1] + 0.1, zb)], 3.5, ink(0.9), 60 + i, 0.3); }
  if (!soft) for (const L of legs) if (L[2][1] <= L[3]) drawLeg3(L[0], L[1], L[2], lw * env.lens[L[0]]);
  if (kd === 'insect' && N > 1 && segs[N - 1].m === 0) { const d = dir(N - 1), c = [cc[N - 1][0] + d[0] * 0.3 * segs[N - 1].L / 2, cc[N - 1][1] + d[1] * 0.3 * segs[N - 1].L / 2], e = look.abdomen * 0.8 + 0.66, a = segs[N - 1].L / 2 * e, hW = segs[N - 1].W / 2 * (look.abdomen * 0.8 + 0.2) * 0.98,
      at = (f, sdv) => [c[0] + d[0] * a * f - d[1] * sdv, c[1] + d[1] * a * f + d[0] * sdv];   // wing cases: a seam down the back, a small shield where they meet, the front rim and grooves along each case
    stroke(B3([at(0.86, 0), at(0, 0.008), at(-0.93, 0)]), 1.5, ink(0.75), 1330, 0.4); stroke(B3([at(0.97, 0.12), at(0.74, 0), at(0.97, -0.12)]), 1.3, ink(0.65), 1331, 0.3);
    stroke(B3([at(0.9, hW * 0.92), at(1.0, hW * 0.45), at(1.0, -hW * 0.45), at(0.9, -hW * 0.92)]), 1.4, ink(0.6), 1332, 0.3);
    if (sc >= 16) for (const sd of [1, -1]) for (const v of [0.3, 0.55, 0.78]) { const q = []; for (let f = 0.82; f >= -0.86; f -= 0.12) q.push(at(f, sd * hW * v * Math.sqrt(Math.max(0, 1 - Math.abs(f / 0.98) ** 2.4)))); stroke(B3(q), 0.9, ink(0.32), 1333 + v * 10 + sd, 0.3); }
  }
  if (!look.spider) for (const sd of [1, -1]) {
    const feel = kd === 'ant' ? [[hf[0], sd * 0.1], [hf[0] + 0.12, sd * 0.42], [hf[0] + 0.62, sd * (0.34 + wv * sd)]]                 // elbowed
      : kd === 'centi' || kd === 'milli' ? [[hf[0], sd * 0.1], [hf[0] + 0.5, sd * (0.5 + wv * sd)], [hf[0] + 1.05, sd * (0.72 + wv2)]]   // long
      : kd === 'cater' ? [[hf[0] - 0.02, sd * 0.12], [hf[0] + 0.08, sd * 0.15]] : [[hf[0] - 0.08, sd * 0.13], [hf[0] + 0.3, sd * (0.32 + wv * sd)], [hf[0] + 0.66, sd * (0.42 + wv2)]];
    stroke(B3(feel), kd === 'cater' ? 1.8 : 1.3, ink(0.85), 1310 + sd, 0.3);
    if (kd === 'insect' && sc >= 16) for (let q = 1; q < 6; q++) { const t = q / 6, x = feel[1][0] + (feel[2][0] - feel[1][0]) * t, y = feel[1][1] + (feel[2][1] - feel[1][1]) * t, [px1, py1] = B3([[x, y]])[0]; g.beginPath(); g.arc(px1, py1, Math.max(0.8 * px, 0.014 + 0.006 * q), 0, 2 * Math.PI); g.fillStyle = ink(0.85); g.fill(); }   // beaded feelers
    if (kd === 'insect' || kd === 'ant') stroke(B3([[hf[0] - 0.02, sd * 0.11], [hf[0] + 0.17, sd * 0.13], [hf[0] + 0.23, sd * 0.02]]), 2.1, ink(0.9), 1340 + sd, 0.2);    // jaws
    if (kd === 'cater') stroke(B3([[hf[0] - 0.01, sd * 0.06], [hf[0] + 0.05, sd * 0.03]]), 2.2, ink(0.9), 1345 + sd, 0.2);   // small jaws
    if (kd === 'centi') stroke(B3([[hf[0] - 0.5, sd * 0.3], [hf[0] - 0.12, sd * 0.37], [hf[0] + 0.14, sd * 0.1]]), 2.4, ink(0.9), 1350 + sd, 0.2);                 // poison claws hugging the head
    if (kd === 'centi' || kd === 'milli') { const te = end(N - 1, -1), d = dir(N - 1), q = (f, sdv) => [te[0] - d[0] * f - d[1] * sdv * sd, te[1] - d[1] * f + d[0] * sdv * sd]; stroke(B3([q(-0.1, 0.1), q(0.6, 0.34), q(1.15, 0.28 + wv)]), 1.7, ink(0.85), 1360 + sd, 0.3); }   // trailing last legs
  }
  if (kd === 'cater') { const c = cc[N - 1], d = dir(N - 1), a = Wd(c), b = Wd([c[0] - d[0] * 0.3, c[1] - d[1] * 0.3]); stroke([P3(a[0], a[1], zb + 0.12), P3((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, zb + 0.42), P3(b[0], b[1], zb + 0.5)], 2.2, ink(0.9), 1370, 0.2); }   // a tail horn
  if (have.has('avoid') && !look.spider) drawAntennae(Wd([hf[0] + 0.3, 0]));
  if (!look.spider && ['insect', 'ant', 'centi', 'milli', 'cater'].includes(kd)) speciesEyes(kd, Wd(kd === 'cater' ? [cc[0][0] + 0.06, cc[0][1]] : [hf[0] - 0.16, 0]), env.th, hw, zb + 0.08, 1320);
  else { const e = Wd([hf[0] - 0.12, 0]); eyesAt(...P3(e[0], e[1], zb + 0.08), env.th, 0.2, 1320); }
}
// ---- end of copy ----
const INKS = [[74, 30, 36], [42, 32, 26], [86, 48, 22]];
function lookOf(id) {                       // a look per bug, as the critters toy's newLook, from a seed
  let s = (id * 2654435761) >>> 0 || 1; const rnd = () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296;
  const inks = [root.Pyro ? root.Pyro.INK.slice() : [60, 36, 18]].concat(INKS), T = root.Pyro;
  return { ink: inks[rnd() * inks.length | 0], abdomen: 0.8 + rnd() * 0.7, pattern: ['bands', 'stipple', 'chevrons', 'hatch'][rnd() * 4 | 0],
    eyes: [2, 4, 8, 8][rnd() * 4 | 0], legW: 0.8 + rnd() * 0.5, legLen: 0.8 + rnd() * 0.25, hair: rnd() < 0.5, id: (rnd() * 1e6) | 0,
    wash: T && rnd() < 0.5 ? T.TINT[T.TINT_ORDER[rnd() * T.TINT_ORDER.length | 0]] : null, washA: 0.2 };
}
function set(ctx, body, o) { g = ctx; sc = o.sc; px = 1 / sc; frame = o.frame || 0; look = o.look; env = body; [LX, LY] = o.lift; curType = o.type || 'libbug'; }
function milli(ctx, body, o) { set(ctx, body, o); drawMilli(); }      // the critters toy's millipede drawing
function bug(ctx, body, o) { set(ctx, body, o); drawBug(); }          // the critters toy's main bug drawing (o.type: 'libbug' = plated, or 'insect' | 'ant' | 'centi' | 'cater')
root.InkBug = { milli, bug, lookOf };
})(typeof window !== 'undefined' ? window : globalThis);
