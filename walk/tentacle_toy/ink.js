// ---------- drawing in the owner's pyrography style (docs/style/STYLE.md): pale wood, burnt sepia lines that wobble a little,
// outlined tubes with knots at the joints, stippled shading, short hatching (here: muscle effort), web-like threads ----------
const BURN = '#3a2210', BURN2 = 'rgba(58,34,16,', WOOD = '#ead6ab';
const hn = i => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); };
const BG = (() => {   // the board: wood colour, darker towards the edges, faint grain, a knot
  const c = document.createElement('canvas'); c.width = W; c.height = Hh; const q = c.getContext('2d');
  const gr = q.createRadialGradient(W * 0.5, Hh * 0.45, Hh * 0.2, W * 0.5, Hh * 0.5, W * 0.62); gr.addColorStop(0, '#efdcb2'); gr.addColorStop(1, '#d6b984'); q.fillStyle = gr; q.fillRect(0, 0, W, Hh);
  for (let i = 0; i < 90; i++) { const y0 = hn(i) * Hh, a = 0.03 + hn(i + 7) * 0.06; q.strokeStyle = `rgba(140,98,50,${a})`; q.lineWidth = 0.6 + hn(i + 3) * 1.4; q.beginPath();
    for (let x = -10; x <= W + 10; x += 20) { const y = y0 + Math.sin(x * 0.004 + i) * 6 + Math.sin(x * 0.013 + i * 3) * 2; x < 0 ? q.moveTo(x, y) : q.lineTo(x, y); } q.stroke(); }
  q.strokeStyle = 'rgba(120,80,40,.06)'; for (let r = 4; r < 26; r += 5) { q.beginPath(); q.ellipse(W * 0.83, Hh * 0.7, r * 2.2, r, 0.1, 0, 7); q.stroke(); }
  return c; })();
function wline(pts, w = 1.4, alpha = 0.9, seed = 1, ends = true) {   // a burnt line: slight wobble, darker dots where it ends
  if (pts.length < 2) return; g.strokeStyle = BURN2 + alpha + ')'; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
  pts.forEach((p, i) => { const j = (hn(seed * 31 + i) - 0.5) * 0.9; i ? g.lineTo(p[0] + j, p[1] - j) : g.moveTo(p[0], p[1]); }); g.stroke();
  if (ends) { g.fillStyle = BURN2 + Math.min(1, alpha + 0.1) + ')'; for (const p of [pts[0], pts[pts.length - 1]]) { g.beginPath(); g.arc(p[0], p[1], w * 0.9, 0, 7); g.fill(); } }
}
function dots(cx, cy, r, num, seed, dark = 0.75, lx = -0.6, ly = -0.8) {   // stippling inside a disc, denser away from the light (upper left)
  g.fillStyle = BURN2 + dark + ')';
  for (let j = 0; j < num; j++) { const a = hn(seed + j * 3.1) * 6.283, rr = Math.sqrt(hn(seed + j * 7.7)) * r, dx = Math.cos(a), dy = Math.sin(a), sh = -(dx * lx + dy * ly);
    if (hn(seed + j * 1.3) > 0.12 + 0.88 * Math.max(0, sh) * (rr / r)) continue; g.fillRect(cx + dx * rr, cy + dy * rr, 1.3, 1.3); }
}
function circleW(cx, cy, r, seed, w = 1.5) { const pts = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * 6.283, rr = r * (1 + (hn(seed + (i % 24)) - 0.5) * 0.06); pts.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } wline(pts, w, 0.9, seed, false); }
function inkObj(b, x, y, sc, ax2) {   // one object at screen x, y; ax2 = its long axis on screen (rods)
  const seed = (b.kind || 'ball').length * 101 + (b.r * 1000 | 0);
  if (b.kind === 'rod') { const hx = ax2[0] * b.half * sc, hy = ax2[1] * b.half * sc, r = Math.max(3, b.r * sc), L2 = Math.hypot(hx, hy) || 1, nx = -hy / L2 * r, ny = hx / L2 * r;
    g.fillStyle = 'rgba(244,228,196,.9)'; g.beginPath(); g.moveTo(x + hx + nx, y + hy + ny); g.lineTo(x - hx + nx, y - hy + ny); g.arc(x - hx, y - hy, r, Math.atan2(ny, nx), Math.atan2(ny, nx) + Math.PI); g.lineTo(x + hx - nx, y + hy - ny); g.arc(x + hx, y + hy, r, Math.atan2(-ny, -nx), Math.atan2(-ny, -nx) + Math.PI); g.fill();
    for (let j = 0; j < 40; j++) { const u = hn(seed + j) * 2 - 1, v = Math.sqrt(hn(seed + j * 5)); if (hn(seed + j * 9) > v) continue; g.fillStyle = BURN2 + '.7)'; g.fillRect(x + hx * u - nx * v, y + hy * u - ny * v, 1.2, 1.2); }
    wline([[x + hx + nx, y + hy + ny], [x - hx + nx, y - hy + ny]], 1.4, 0.9, seed); wline([[x + hx - nx, y + hy - ny], [x - hx - nx, y - hy - ny]], 1.4, 0.9, seed + 1);
    for (const s of [1, -1]) { g.strokeStyle = BURN2 + '.9)'; g.lineWidth = 1.4; g.beginPath(); g.arc(x + s * hx, y + s * hy, r, 0, 7); g.stroke(); }
    return; }
  const r = Math.max(3, b.r * sc);
  if (b.kind === 'box') { g.fillStyle = 'rgba(244,228,196,.92)'; g.fillRect(x - r, y - r, 2 * r, 2 * r);
    g.strokeStyle = BURN2 + '.55)'; g.lineWidth = 1; for (let i = 0; i < 2 * r; i += 4) { g.beginPath(); g.moveTo(x + r - 2, y - r + i); g.lineTo(x + r - 2 - Math.min(r * 0.5, 2 * r - i), y - r + i + Math.min(r * 0.5, 2 * r - i)); g.stroke(); }
    dots(x + r * 0.4, y + r * 0.4, r * 0.7, 30, seed);
    wline([[x - r, y - r], [x + r, y - r], [x + r, y + r], [x - r, y + r], [x - r, y - r]], 1.5, 0.9, seed);
    wline([[x - r, y - r], [x - r + 5, y - r - 5], [x + r + 5, y - r - 5], [x + r, y - r]], 1.1, 0.7, seed + 2, false); wline([[x + r + 5, y - r - 5], [x + r + 5, y + r - 5], [x + r, y + r]], 1.1, 0.7, seed + 3, false); return; }
  g.fillStyle = 'rgba(244,228,196,.92)'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  dots(x, y, r, Math.round(16 + r * r * 1.1), seed);
  circleW(x, y, r, seed, b.kind === 'big' ? 1.8 : 1.4);
}
function tube(P, rad, opt = {}) {   // the tentacle: an outlined tube, knots at the joints, stippled shadow side, hatching where a muscle pulls
  const N = P.length, nr = [];
  for (let i = 0; i < N; i++) { const a = P[Math.max(0, i - 1)], b = P[Math.min(N - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; nr.push([-dy / l, dx / l]); }
  const Lft = P.map((p, i) => [p[0] + nr[i][0] * rad[i], p[1] + nr[i][1] * rad[i]]), Rgt = P.map((p, i) => [p[0] - nr[i][0] * rad[i], p[1] - nr[i][1] * rad[i]]);
  g.fillStyle = opt.fill || 'rgba(232,206,170,.95)'; g.beginPath(); Lft.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); for (let i = N - 1; i >= 0; i--) g.lineTo(Rgt[i][0], Rgt[i][1]); g.closePath(); g.fill();
  // stipple: the side facing away from the light (upper left) gets the dots
  for (let k = 0; k < N - 1; k++) { const a = P[k], b = P[k + 1], n0 = nr[k], shadeSide = (n0[0] * -0.6 + n0[1] * -0.8) > 0 ? -1 : 1, rk = rad[k];
    g.fillStyle = BURN2 + '.7)';
    for (let j = 0; j < 48; j++) { const u = hn(k * 97 + j), v = Math.pow(hn(k * 53 + j * 3), 0.6); if (hn(k * 11 + j * 7) > v) continue; const s = shadeSide * v * 0.95;
      g.fillRect(a[0] + (b[0] - a[0]) * u + n0[0] * rk * s, a[1] + (b[1] - a[1]) * u + n0[1] * rk * s, 1.25, 1.25); }
    { const cnt = 4; g.strokeStyle = BURN2 + '.35)'; g.lineWidth = 0.9;   // a light hatch along the shadow side, always
      for (let j = 0; j < cnt; j++) { const u = (j + 0.25) / cnt, ex = a[0] + (b[0] - a[0]) * u + n0[0] * rk * shadeSide, ey = a[1] + (b[1] - a[1]) * u + n0[1] * rk * shadeSide;
        g.beginPath(); g.moveTo(ex, ey); g.lineTo(ex - n0[0] * rk * shadeSide * 0.4 + (b[0] - a[0]) * 0.08, ey - n0[1] * rk * shadeSide * 0.4 + (b[1] - a[1]) * 0.08); g.stroke(); } }
    if (opt.act && opt.act[k]) {   // hatching: short burnt strokes from the edge of the pulling side, more when it pulls harder
      for (const [side, val] of [[1, opt.act[k][0]], [-1, opt.act[k][1]]]) { const cnt = Math.round(val * 6); g.strokeStyle = BURN2 + (0.35 + 0.5 * val) + ')'; g.lineWidth = 1;
        for (let j = 0; j < cnt; j++) { const u = (j + 0.5) / cnt, ex = a[0] + (b[0] - a[0]) * u + n0[0] * rk * side, ey = a[1] + (b[1] - a[1]) * u + n0[1] * rk * side;
          g.beginPath(); g.moveTo(ex, ey); g.lineTo(ex - n0[0] * rk * side * 0.55 + (b[0] - a[0]) * 0.04, ey - n0[1] * rk * side * 0.55 + (b[1] - a[1]) * 0.04); g.stroke(); } } }
  }
  wline(Lft, 1.6, 0.92, 11); wline(Rgt, 1.6, 0.92, 23);
  for (let i = 1; i < N - 1; i++) { wline([Lft[i], Rgt[i]], 1.1, 0.55, 40 + i, false); g.fillStyle = BURN2 + '.9)'; g.beginPath(); g.arc(Lft[i][0], Lft[i][1], 1.7, 0, 7); g.arc(Rgt[i][0], Rgt[i][1], 1.7, 0, 7); g.fill(); }
  g.strokeStyle = BURN2 + '.92)'; g.lineWidth = 1.6; g.beginPath(); g.arc(P[N - 1][0], P[N - 1][1], rad[N - 1], 0, 7); g.stroke();
  if (opt.suck) for (let k = 0; k < N - 1; k++) { if (k < (N - 1) >> 1) continue; const a = P[k], b = P[k + 1], n0 = nr[k], m = [(a[0] + b[0]) / 2 - n0[0] * rad[k] * 0.55, (a[1] + b[1]) / 2 - n0[1] * rad[k] * 0.55];
    g.strokeStyle = BURN2 + '.8)'; g.lineWidth = 1; g.beginPath(); g.arc(m[0], m[1], Math.max(1.6, rad[k] * 0.28), 0, 7); g.stroke(); if (opt.suck[k]) { g.fillStyle = BURN2 + '.85)'; g.fill(); } }
}
function mouthInk(x, y, sc, on) {
  g.fillStyle = 'rgba(58,34,16,.88)'; g.beginPath(); g.ellipse(x, y, 30 * sc, 15 * sc, 0, 0, 7); g.fill();
  g.fillStyle = '#efdcb2'; for (let i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(x + i * 10 * sc - 4 * sc, y - 12 * sc); g.lineTo(x + i * 10 * sc + 4 * sc, y - 12 * sc); g.lineTo(x + i * 10 * sc, y - 2 * sc); g.fill(); }
  g.strokeStyle = BURN2 + '.6)'; g.lineWidth = 1; for (let i = -26; i <= 26; i += 5) { g.beginPath(); g.moveTo(x + i * sc, y + 14 * sc); g.lineTo(x + i * sc + 4, y + 19 * sc); g.stroke(); }
  g.strokeStyle = BURN2 + (on ? '.75)' : '.3)'); g.setLineDash([2, 5]); g.lineWidth = 1.2; g.beginPath(); g.arc(x, y, 0.2 * (sc * SC), 0, 7); g.stroke(); g.setLineDash([]);
  g.fillStyle = BURN; g.font = 'italic 15px Georgia,serif'; g.fillText('mouth', x + 34 * sc, y + 4);
}
function lostInk() {
  const age = S.t - S.lostT; if (!(age < 1.2 && S.lostAt)) return; const a = 1 - age / 1.2;
  const q = S.dims === 3 ? prj(S.lostAt) : [px(S.lostAt[0]), pz(S.lostAt[1])], x = Math.max(30, Math.min(W - 30, q[0])), y = Math.max(30, Math.min(Hh - 30, q[1]));
  g.strokeStyle = `rgba(140,40,15,${a})`; g.lineWidth = 3; g.beginPath(); g.arc(x, y, 12 + 40 * age, 0, 7); g.stroke();
  g.fillStyle = `rgba(140,40,15,${a})`; g.font = '700 22px Georgia,serif'; g.fillText('−' + PUN, x + 14, y - 14);
}
function caption(txt) { g.fillStyle = BURN2 + '.8)'; g.font = 'italic 14px Georgia,serif'; g.fillText(txt, 12, Hh - 12); }
// ----- 2-D: the side view
function draw() {
  g.drawImage(BG, 0, 0);
  // roof: a burnt edge with hatching above it
  const rz = pz(2.26); g.strokeStyle = BURN2 + '.5)'; g.lineWidth = 1; for (let x = -10; x < W; x += 6) { g.beginPath(); g.moveTo(x, rz - 2); g.lineTo(x + 10, rz - 20); g.stroke(); }
  wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, rz + Math.sin(i * 1.7) * 2.5]), 2, 0.95, 5, false);
  // floor: a burnt line with stipple under it
  const fz = pz(0.4); wline(Array.from({ length: 49 }, (_, i) => [i * W / 48, fz + Math.sin(i * 2.3) * 1.5]), 1.8, 0.9, 9, false);
  g.fillStyle = BURN2 + '.45)'; for (let j = 0; j < 260; j++) { const x = hn(j * 3) * W, y = fz + 3 + Math.pow(hn(j * 7), 1.6) * (Hh - fz - 3); g.fillRect(x, y, 1.2, 1.2); }
  // reach: a thin thread
  g.strokeStyle = BURN2 + '.22)'; g.lineWidth = 1; g.setLineDash([3, 7]); g.beginPath(); g.arc(px(0), pz(2.2), 1.6 * SC, 0, Math.PI); g.stroke(); g.setLineDash([]);
  // the tip's trail, stippled
  g.fillStyle = BURN2 + '.25)'; trail.forEach((p, i) => { if (i % 2) return; g.fillRect(px(p[0]), pz(p[1]), 1.5, 1.5); });
  for (const M of (S.twoMouths ? S.MOUTHS : [S.MOUTHS[0]])) mouthInk(px(M[0]), pz(M[1]), 1, S.held >= 0 && M === S.MOUTH);
  // drifting objects leave smudged trails; then the objects
  for (const b of S.ball) if (b.on && b.flow) { const dd = -Math.sign(b.flow); for (let j = 0; j < 4; j++) wline([[px(b.x + dd * (b.r + 0.03 + j * 0.05)), pz(b.z) + (j - 1.5) * 3], [px(b.x + dd * (b.r + 0.06 + j * 0.05)), pz(b.z) + (j - 1.5) * 3]], 1.2, 0.45 - j * 0.08, 70 + j, false); }
  for (const b of S.ball) if (b.on) inkObj(b, px(b.x), pz(b.z), SC, [b.ax[0], -b.ax[1]]);
  // the tentacle
  const P = S.P.map(p => [px(p[0]), pz(p[1])]), rad = P.map((_, i) => (0.05 - 0.028 * i / S.n) * SC);
  tube(P, rad, { act: S.act, suck: S.suck });
  g.fillStyle = BURN; g.beginPath(); g.arc(P[0][0], P[0][1], 6, 0, 7); g.fill();
  if (S.stage === 'reach' || S.stage === 'mouth') { const tx = px(S.tgt[0]), tz = pz(S.tgt[1]); wline([[tx - 6, tz - 6], [tx + 6, tz + 6]], 1.6, 0.8, 91, false); wline([[tx + 6, tz - 6], [tx - 6, tz + 6]], 1.6, 0.8, 92, false); }
  lostInk();
  caption(`${brain === 'hand' ? 'hand-written brain' : 'limp'} · side view · ${S.n} segments${fast ? ' · fast ×8' : slow ? ' · slow motion' : ''}`);
}
// ----- 3-D: an angled room, drag to turn it
let yaw = -0.55; const EL = 0.42, SC3 = 205, CX = 480, CY = 566, cE = Math.cos(EL), sE = Math.sin(EL);
function prj(p) { const c = Math.cos(yaw), s = Math.sin(yaw), x = p[0] * c - p[1] * s, y = p[0] * s + p[1] * c; return [CX + SC3 * x, CY - SC3 * ((p[2] - 0.4) * cE + y * sE), y * cE - (p[2] - 0.4) * sE]; }
{ let drag = null; cv.addEventListener('pointerdown', e => { drag = e.clientX; cv.setPointerCapture(e.pointerId); });
  cv.addEventListener('pointermove', e => { if (drag === null || dims !== 3) return; yaw += (e.clientX - drag) * 0.008 * (W / cv.clientWidth); drag = e.clientX; });
  cv.addEventListener('pointerup', () => { drag = null; }); cv.addEventListener('pointercancel', () => { drag = null; }); }
function thread(a, b, seed, alpha = 0.3) { const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 4 + hn(seed) * 4]; g.strokeStyle = BURN2 + alpha + ')'; g.lineWidth = 0.9; g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(m[0], m[1], b[0], b[1]); g.stroke(); }
function draw3() {
  g.drawImage(BG, 0, 0);
  for (let i = -4; i <= 4; i++) { thread(prj([i * 0.5, -2, 0.4]), prj([i * 0.5, 2, 0.4]), i + 10); thread(prj([-2, i * 0.5, 0.4]), prj([2, i * 0.5, 0.4]), i + 30); }   // floor threads, like a web
  const rf = [[-2, -2], [2, -2], [2, 2], [-2, 2]].map(q => prj([q[0], q[1], 2.3])); for (let i = 0; i < 4; i++) thread(rf[i], rf[(i + 1) % 4], 50 + i, 0.4);
  const P3 = S.P, Pp = P3.map(prj);
  // stippled shadows on the floor
  g.fillStyle = BURN2 + '.4)'; for (let k = 0; k < P3.length - 1; k++) for (let j = 0; j < 10; j++) { const u = hn(k * 13 + j), p = [P3[k][0] + (P3[k + 1][0] - P3[k][0]) * u, P3[k][1] + (P3[k + 1][1] - P3[k][1]) * u, 0.4], q = prj(p); g.fillRect(q[0] + (hn(j * 5 + k) - 0.5) * 10, q[1] + (hn(j * 9 + k) - 0.5) * 5, 1.2, 1.2); }
  for (const b of S.ball) if (b.on) { const q = prj([b.x, b.y, 0.4]); g.fillStyle = BURN2 + '.4)'; for (let j = 0; j < 30; j++) { const a = hn(j * 3.3) * 6.283, r = Math.sqrt(hn(j * 7.1)); g.fillRect(q[0] + Math.cos(a) * r * (8 + b.r * 90), q[1] + Math.sin(a) * r * (3 + b.r * 40), 1.2, 1.2); } }
  // back to front: objects behind the arm, the arm, objects in front; the mouth by its depth
  const armZ = Pp.reduce((a, q) => a + q[2], 0) / Pp.length, items = [];
  const M = S.MOUTH, mq = prj(M); items.push({ z: mq[2], f: () => { const fq = prj([M[0], M[1], 0.4]); thread([mq[0], mq[1] + 15], fq, 77, 0.35); mouthInk(mq[0], mq[1], 0.85, S.held >= 0); } });
  for (const b of S.ball) if (b.on) { const q = prj([b.x, b.y, b.z]); items.push({ z: q[2], f: () => {
    const fq = prj([b.x, b.y, 0.4]); g.strokeStyle = BURN2 + '.3)'; g.lineWidth = 0.9; g.setLineDash([2, 4]); g.beginPath(); g.moveTo(q[0], q[1]); g.lineTo(fq[0], fq[1]); g.stroke(); g.setLineDash([]);
    if (b.flow) { const dd = -Math.sign(b.flow); for (let j = 0; j < 3; j++) { const t1 = prj([b.x + dd * (b.r + 0.04 + j * 0.06), b.y, b.z]), t2 = prj([b.x + dd * (b.r + 0.08 + j * 0.06), b.y, b.z]); wline([[t1[0], t1[1] + (j - 1) * 3], [t2[0], t2[1] + (j - 1) * 3]], 1.1, 0.4 - j * 0.1, 80 + j, false); } }
    let ax2 = [1, 0]; if (b.kind === 'rod') { const e1 = prj([b.x + b.ax[0], b.y + b.ax[1], b.z + b.ax[2]]); ax2 = [(e1[0] - q[0]) / SC3, (e1[1] - q[1]) / SC3]; }
    inkObj(b, q[0], q[1], SC3, ax2); } }); }
  items.push({ z: armZ, f: () => { const rad = Pp.map((_, i) => (0.05 - 0.028 * i / S.n) * SC3); const act = S.act ? Array.from({ length: S.n }, (_, k) => { const a = S.act[2 * k], b = S.act[2 * k + 1]; return [Math.max(a[0], b[0]), Math.max(a[1], b[1])]; }) : null;
    tube(Pp, rad, { act, suck: S.suck }); g.fillStyle = BURN; g.beginPath(); g.arc(Pp[0][0], Pp[0][1], 6, 0, 7); g.fill(); } });
  items.sort((p, q) => q.z - p.z).forEach(it => it.f());
  if (S.stage === 'reach' || S.stage === 'mouth') { const t3 = prj(S.tgt); wline([[t3[0] - 6, t3[1] - 6], [t3[0] + 6, t3[1] + 6]], 1.6, 0.8, 91, false); wline([[t3[0] + 6, t3[1] - 6], [t3[0] - 6, t3[1] + 6]], 1.6, 0.8, 92, false); }
  lostInk();
  caption(`${brain === 'hand' ? 'hand-written brain' : 'limp'} · 3-D, two hinges per joint · ${S.n} segments${fast ? ' · fast ×8' : slow ? ' · slow motion' : ''} · drag to turn`);
}
