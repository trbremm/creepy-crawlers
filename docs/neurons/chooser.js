// The chooser ring, live: the trained typed ring (neurons/chooser_school.py) run in JS (engine.js) on its exported numbers (ring.js),
// drawn in the owner's pyrography style (docs/style/pyro.js).
(function () {
'use strict';
const C = window.CHOOSER, E = window.ChooserEngine, N = C.meta.N;
const cv = document.getElementById('cv'), ctx = cv.getContext('2d'), PY = Pyro.kit(ctx);
let dens = 0, R = new E.Ring(C.rings[dens]), flick = true, speed = 1, paused = false, noise = 0;
let peaks = [], f = new Array(N).fill(0), o = new Array(N).fill(0), t = 0, offT = -1, pickHist = [], lastPick = -1, switches = 0, sinceOn = 0;
const $ = id => document.getElementById(id);
function rnd(a, b) { return a + (b - a) * Math.random(); }
function scene(kind) {
  const k = kind === 'two' ? 2 : kind === 'three' ? 3 : 1 + Math.floor(Math.random() * 5); peaks = [];
  const top = rnd(0.55, 1.0);
  for (let i = 0; i < k; i++) {
    let c; do { c = rnd(0, 2 * Math.PI); } while (peaks.some(p => Math.abs(((c - p.c + 3 * Math.PI) % (2 * Math.PI)) - Math.PI) < 0.9));
    const tied = kind === 'two' || kind === 'three' || (kind === 'rand' && i < 2 && Math.random() < 0.6);
    peaks.push({ c, w: rnd(0.6, 2.0) * 2 * Math.PI / N, h: tied ? top * (1 - 0.05 * Math.random()) : rnd(0.25, 1.0), hh: 0 });
  }
  peaks.forEach(p => { p.hh = p.h; }); offT = -1; switches = 0; lastPick = -1; sinceOn = 0;
}
function release() { peaks = []; offT = 0; }
function field() {
  if (flick && t % C.meta.school.FLICK === 0) peaks.forEach(p => { p.hh = p.h * (1 + C.meta.school.FL * rnd(-1, 1)); });
  for (let i = 0; i < N; i++) { const a = 2 * Math.PI * i / N; let v = 0;
    peaks.forEach(p => { const d = ((a - p.c + 3 * Math.PI) % (2 * Math.PI)) - Math.PI; v = Math.max(v, (flick ? p.hh : p.h) * Math.exp(-d * d / (2 * p.w * p.w))); }); f[i] = v; }
}
function tick() {
  field(); o = R.step(f, noise); t++; if (peaks.length) sinceOn++;
  const ar = E.arrow(o), len = Math.hypot(ar[0], ar[1]);
  let pick = -1; if (peaks.length && len > 0.15) { const g = Math.atan2(ar[1], ar[0]); let best = 1e9;
    peaks.forEach((p, i) => { const d = Math.abs(((g - p.c + 3 * Math.PI) % (2 * Math.PI)) - Math.PI); if (d < best) { best = d; pick = i; } }); if (best > 2 * Math.PI / N) pick = -1; }
  if (sinceOn > 8 && pick >= 0 && lastPick >= 0 && pick !== lastPick) switches++;
  if (pick >= 0) lastPick = pick;
  if (offT >= 0 && ++offT > 50 && $('auto').classList.contains('on')) scene('rand');
}
function sel(attr, fn) { document.querySelectorAll('[' + attr + ']').forEach(b => b.addEventListener('click', () => { document.querySelectorAll('[' + attr + ']').forEach(x => x.classList.remove('on')); b.classList.add('on'); fn(b.getAttribute(attr)); })); }
sel('data-d', v => { dens = +v; R = new E.Ring(C.rings[dens]); });
sel('data-v', v => { speed = +v; });
$('sRand').onclick = () => scene('rand'); $('sTwo').onclick = () => scene('two'); $('sThree').onclick = () => scene('three'); $('rel').onclick = release;
$('flick').onclick = e => { flick = !flick; e.target.classList.toggle('on', flick); };
$('noise').onclick = e => { noise = noise ? 0 : 0.05; e.target.classList.toggle('on', !!noise); };
$('pause').onclick = e => { paused = !paused; e.target.classList.toggle('on', paused); e.target.textContent = paused ? 'play' : 'pause'; };
$('auto').onclick = e => e.target.classList.toggle('on');
scene('two');
function size() { const r = cv.getBoundingClientRect(), d = devicePixelRatio || 1; cv.width = Math.round(r.width * d); cv.height = Math.round(r.height * d); }
new ResizeObserver(size).observe(cv); size();
function draw() {
  const W = cv.width, H = cv.height, d = devicePixelRatio || 1, cx = W / 2, cy = H * 0.47, R0 = Math.min(W, H) * 0.27, ring = C.rings[dens];
  PY.ground(W, H, 9);
  // the field: a thread outside the ring, lifted by the options
  const fp = []; for (let i = 0; i <= 96; i++) { const a = 2 * Math.PI * i / 96, j = (a / (2 * Math.PI)) * N, i0 = Math.floor(j) % N, i1 = (i0 + 1) % N, u = j - Math.floor(j), v = f[i0] * (1 - u) + f[i1] * u;
    const rr = R0 * 1.33 + v * R0 * 0.38; fp.push([cx + rr * Math.cos(-a), cy + rr * Math.sin(-a)]); }
  PY.line(fp, { w: 1.6 * d, a: 0.75, seed: 3, ends: false, wob: 0.4 * d });
  const base = []; for (let i = 0; i <= 64; i++) { const a = 2 * Math.PI * i / 64; base.push([cx + R0 * 1.33 * Math.cos(a), cy + R0 * 1.33 * Math.sin(a)]); }
  PY.line(base, { w: 0.6 * d, a: 0.2, seed: 4, ends: false });
  peaks.forEach((p, i) => { const rr = R0 * 1.33 + (flick ? p.hh : p.h) * R0 * 0.38 + 12 * d; PY.label(String.fromCharCode(65 + i), cx + rr * Math.cos(-p.c), cy + rr * Math.sin(-p.c) + 4 * d, { size: 12 * d, align: 'center', a: 0.7 }); });
  // the volume: every point at its learned place (angle from its place along the ring, radius from its place across it)
  const h = R.h;
  for (let k = 0; k < ring.n; k++) {
    const a = -2 * Math.PI * ring.s[k] / N, rr = R0 + ring.x[k] * R0 * 0.32, px = cx + rr * Math.cos(a), py = cy + rr * Math.sin(a), v = h[k];
    if (ring.inh[k]) { PY.wash(g => g.arc(px, py, 3.6 * d, 0, 7), 'plum', 0.15 + 0.7 * Math.min(1, v)); PY.circle(px, py, 3.6 * d, { seed: k, w: 0.8 * d, a: 0.55 }); }
    else { PY.wash(g => g.arc(px, py, 2.4 * d, 0, 7), v >= 0 ? 'ember' : 'ash', 0.08 + 0.55 * Math.min(1, Math.abs(v))); if (v > 0.3) PY.knot(px, py, 1.4 * d); }
  }
  // read-out per column: a burnt tick inward, and the ring's arrow
  for (let i = 0; i < N; i++) { const a = -2 * Math.PI * i / N, v = Math.max(0, o[i]), r1 = R0 * 0.62, r2 = r1 - v * R0 * 0.3;
    PY.seg(cx + r1 * Math.cos(a), cy + r1 * Math.sin(a), cx + r2 * Math.cos(a), cy + r2 * Math.sin(a), { w: 2.2 * d, a: 0.25 + 0.6 * Math.min(1, v) }); }
  const ar = E.arrow(o), L = Math.hypot(ar[0], ar[1]);
  if (L > 0.03) { const s = Math.min(1, L / 0.3) * R0 * 0.85 / L; PY.arrow(cx, cy, cx + ar[0] * s, cy - ar[1] * s, { w: 2.6 * d, a: 0.9 }); }
  PY.knot(cx, cy, 3 * d);
  const P = R.pool(R.h);
  PY.label('pool ' + P.toFixed(2), cx, cy + R0 * 0.45, { size: 12 * d, align: 'center', a: 0.6 });
  $('r1').textContent = peaks.length ? (lastPick >= 0 ? `holding ${String.fromCharCode(65 + lastPick)}` : 'choosing…') : (offT >= 0 ? 'released' : '');
  $('r2').textContent = `${peaks.length} option${peaks.length === 1 ? '' : 's'} · switches after settling: ${switches} · arrow length ${L.toFixed(2)} · ${ring.n} points (${dens ? '2×' : '1×'} density)`;
}
let acc = 0, last = performance.now();
function loop(now) { const dt = Math.min(100, now - last); last = now;
  if (!paused) { acc += dt * speed * 12 / 1000; while (acc >= 1) { tick(); acc -= 1; } }
  draw(); requestAnimationFrame(loop); }
requestAnimationFrame(loop);
})();
