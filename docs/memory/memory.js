// The memory toy: two rings from shelf parts, run live (engine.js), drawn in the owner's pyrography style (docs/style/pyro.js).
(function () {
'use strict';
const P = window.MEMPARTS; MEMBRAIN.load(P.consts);
const cv = document.getElementById('cv'), ctx = cv.getContext('2d'), PY = Pyro.kit(ctx);
let seam = false, relay = 'relay_avg_s3', nR = 8, nB = 6, wd = 3, speed = 1, paused = false;
let R, B, wR = 0, wRv = 0, wB = 0, wBv = 0; const trR = [], trB = [], TL = 300;
function newR() { R = new MEMBRAIN.RelayRing(P.parts[relay], nR); trR.length = 0; }
function newB() { B = new MEMBRAIN.BitRing(P.parts[P.bits[0]], nB); trB.length = 0; }
newR(); newB();
function sel(attr, fn) { document.querySelectorAll('[' + attr + ']').forEach(b => b.addEventListener('click', () => { document.querySelectorAll('[' + attr + ']').forEach(x => x.classList.remove('on')); b.classList.add('on'); fn(b.getAttribute(attr)); })); }
sel('data-seam', v => { seam = v === '1'; }); sel('data-relay', v => { relay = v; newR(); }); sel('data-wd', v => { wd = +v; }); sel('data-v', v => { speed = +v; });
const $ = id => document.getElementById(id);
$('nR').oninput = e => { nR = +e.target.value; $('nRv').textContent = nR; newR(); };
$('nB').oninput = e => { nB = +e.target.value; $('nBv').textContent = nB; newB(); };
$('wRp').onclick = () => { wR = 12; wRv = 0.9; }; $('wRm').onclick = () => { wR = 12; wRv = -0.9; };
$('wBp').onclick = () => { wB = wd; wBv = 0.9; }; $('wBm').onclick = () => { wB = wd; wBv = -0.9; }; $('wBf').onclick = () => { wB = 3; wBv = (Math.random() < 0.5 ? -1 : 1) * 0.12; };
$('pause').onclick = e => { paused = !paused; e.target.classList.toggle('on', paused); e.target.textContent = paused ? 'play' : 'pause'; };
let xR = new Array(nR).fill(0), xB = new Array(nB).fill(0), cNow = 0;
function tick() {
  xR = R.step(seam, wR > 0 ? wRv : null); if (wR > 0) wR--;
  cNow = wB > 0 ? wBv : 0; xB = B.step(cNow); if (wB > 0) wB--;
  trR.push(xR[Math.floor(nR / 2)]); trB.push(xB[Math.floor(nB / 2)]); if (trR.length > TL) trR.shift(); if (trB.length > TL) trB.shift();
}
// kick the relay ring once so it has something to hold
wR = 12; wRv = 0.9;
function size() { const r = cv.getBoundingClientRect(), d = devicePixelRatio || 1; cv.width = Math.round(r.width * d); cv.height = Math.round(r.height * d); }
new ResizeObserver(size).observe(cv); size();
function ring(cx, cy, rad, xs, o) {
  const n = xs.length, W = cv.width, d = devicePixelRatio || 1, slots = n + 1, br = Math.min(0.06 * W, Math.PI * rad / slots * 0.78);
  const ang = i => -Math.PI / 2 + 2 * Math.PI * i / slots, at = i => [cx + rad * Math.cos(ang(i)), cy + rad * Math.sin(ang(i))];
  const pts = []; for (let i = 0; i <= 64; i++) { const a = 2 * Math.PI * i / 64; pts.push([cx + rad * Math.cos(a), cy + rad * Math.sin(a)]); }
  PY.line(pts, { w: 0.9 * d, a: 0.35, seed: o.seed, ends: false });
  // the join / write slice at slot 0
  const [jx, jy] = at(0); PY.knot(jx, jy, 3.2 * d);
  for (let k = -1; k <= 1; k++) { const a = ang(0) + Math.PI / 2, ox = Math.cos(a) * k * 5 * d, oy = Math.sin(a) * k * 5 * d; PY.seg(jx + ox - 0.6 * Math.cos(ang(0)) * 8 * d, jy + oy - 0.6 * Math.sin(ang(0)) * 8 * d, jx + ox + 0.6 * Math.cos(ang(0)) * 8 * d, jy + oy + 0.6 * Math.sin(ang(0)) * 8 * d, { w: 1.1 * d, a: 0.8, seed: o.seed + k + 5 }); }
  if (o.seam) { const t = ang(0) + Math.PI / 2, u = [Math.cos(t), Math.sin(t)], v = [Math.cos(ang(0)), Math.sin(ang(0))], L = 16 * d;
    PY.curve([[jx - u[0] * L - v[0] * 6 * d, jy - u[1] * L - v[1] * 6 * d], [jx, jy], [jx + u[0] * L + v[0] * 6 * d, jy + u[1] * L + v[1] * 6 * d]], { w: 2 * d, a: 0.85, seed: 91 });
    PY.curve([[jx - u[0] * L + v[0] * 6 * d, jy - u[1] * L + v[1] * 6 * d], [jx, jy], [jx + u[0] * L - v[0] * 6 * d, jy + u[1] * L - v[1] * 6 * d]], { w: 2 * d, a: 0.85, seed: 92 });
    PY.label('half turn', jx, jy - 22 * d, { size: 12 * d, align: 'center' }); }
  if (o.write) { PY.smudge(jx, jy, 14 * d, 14 * d, { a: Math.min(0.5, Math.abs(o.write)) }); }
  xs.forEach((x, i) => { const [bx, by] = at(i + 1), a = Math.min(1, Math.abs(x));
    PY.wash(g => g.arc(bx, by, br, 0, 7), x >= 0 ? 'ash' : 'ember', 0.12 + 0.55 * a);
    if (a > 0.05) PY.stipple(bx, by, br * 0.95, { seed: o.seed * 7 + i, n: Math.round(6 + 40 * a * br / (12 * d)), a: 0.25 + 0.5 * a });
    PY.circle(bx, by, br, { seed: o.seed * 11 + i, w: 1.3 * d, a: 0.85 });
    if (n <= 16) PY.label((x >= 0 ? '+' : '−'), bx, by + 4 * d, { size: Math.max(9, br * 0.9), align: 'center', a: 0.35 + 0.6 * a }); });
}
function trace(x0, y0, w, h, tr, o) {
  const d = devicePixelRatio || 1;
  PY.thread([x0, y0 + h / 2], [x0 + w, y0 + h / 2], { w: 0.7 * d, a: 0.35 });
  PY.thread([x0, y0 + h * 0.1], [x0 + w, y0 + h * 0.1], { w: 0.5 * d, a: 0.18 }); PY.thread([x0, y0 + h * 0.9], [x0 + w, y0 + h * 0.9], { w: 0.5 * d, a: 0.18 });
  PY.label('+1', x0 - 4 * d, y0 + h * 0.1 + 4 * d, { size: 11 * d, align: 'right', a: 0.6 }); PY.label('−1', x0 - 4 * d, y0 + h * 0.9 + 4 * d, { size: 11 * d, align: 'right', a: 0.6 });
  if (tr.length > 1) PY.line(tr.map((v, i) => [x0 + w * (i + TL - tr.length) / TL, y0 + h / 2 - v * h * 0.4]), { w: 1.8 * d, a: 0.9, seed: o.seed, wob: 0.6 * d, ends: false });
  PY.label(o.title, x0, y0 - 6 * d, { size: 13 * d, a: 0.8 });
}
function period(tr) { const z = []; for (let i = Math.max(1, tr.length - 120); i < tr.length; i++) if (Math.sign(tr[i]) !== Math.sign(tr[i - 1]) && Math.abs(tr[i] - tr[i - 1]) > 0.2) z.push(i);
  if (z.length < 3) return 0; let s = 0; for (let i = 1; i < z.length; i++) s += z[i] - z[i - 1]; return 2 * s / (z.length - 1); }
function draw() {
  const W = cv.width, H = cv.height, d = devicePixelRatio || 1; PY.ground(W, H, 5);
  const rad = 0.17 * W;
  PY.label('relay ring (shelf part, no training)', 0.27 * W, 0.06 * H, { size: 15 * d, align: 'center' });
  PY.label('bit ring (bit school)', 0.73 * W, 0.06 * H, { size: 15 * d, align: 'center' });
  ring(0.27 * W, 0.36 * H, rad, xR, { seed: 3, seam, write: wR > 0 ? wRv : 0 });
  ring(0.73 * W, 0.36 * H, rad, xB, { seed: 9, seam: false, write: cNow });
  trace(0.07 * W, 0.72 * H, 0.38 * W, 0.22 * H, trR, { seed: 21, title: 'one slice, last 300 ticks' });
  trace(0.55 * W, 0.72 * H, 0.38 * W, 0.22 * H, trB, { seed: 22, title: 'one slice, last 300 ticks' });
  const pr = period(trR), mR = xR.reduce((a, b) => a + b, 0) / nR, mB = xB.reduce((a, b) => a + b, 0) / nB;
  $('r1').textContent = seam ? (pr ? `Left ticks: period ${pr.toFixed(1)} ticks (2(n+1) = ${2 * (nR + 1)})` : 'Left: starting up…') : `Left holds ${mR >= 0 ? '+' : '−'} (mean ${mR.toFixed(2)})`;
  $('r2').textContent = `Right holds ${mB >= 0 ? '+' : '−'} (mean ${mB.toFixed(2)})${Math.abs(mB) < 0.3 ? ', not yet decided' : ''}. Part ${P.bits[0]}.`;
}
let acc = 0, last = performance.now();
function loop(now) { const dt = Math.min(0.1, (now - last) / 1000); last = now;
  if (!paused) { acc += dt * 30 * speed; let k = 0; while (acc >= 1 && k < 40) { tick(); acc -= 1; k++; } if (k >= 40) acc = 0; }
  draw(); requestAnimationFrame(loop); }
requestAnimationFrame(loop);
})();
