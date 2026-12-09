// The habituating ring, live: frozen startle part + schooled link rule (neurons/habit_school.py) run in JS (engine.js) on its exported
// numbers (ring.js), drawn in the owner's pyrography style (docs/style/pyro.js). Click the board to touch the ring there.
(function () {
'use strict';
const H = window.HABIT, E = window.HabitEngine, N = H.meta.N, C = H.meta.C, PON = H.meta.PON;
const cv = document.getElementById('cv'), ctx = cv.getContext('2d'), PY = Pyro.kit(ctx);
const KIND = [{ name: 'puff', tint: 'sea' }, { name: 'prod', tint: 'ochre' }];
let rule = H.meta.rule, dens = 0, R = new E.Ring(H.rings[dens], rule), speed = 1, paused = false;
let kind = 0, place = 0.6, keep = true, gap = 7, t = 0, nextTap = 4, tapOn = -1, tapK = 0, tapA = 0, acc_r = 0, acc_n = 0;
let o = new Array(N).fill(0), x = [], taps = [];               // taps: {k, a, r, t}
const $ = id => document.getElementById(id);
function bump(a) { const out = []; for (let i = 0; i < N; i++) { const p = 2 * Math.PI * i / N; let d = ((p - a + 3 * Math.PI) % (2 * Math.PI)) - Math.PI; d /= 2 * Math.PI / N; out.push(Math.exp(-d * d / (2 * H.meta.sig * H.meta.sig))); } return out; }
function tap(k, a) { tapOn = t; tapK = k; tapA = a; acc_r = 0; acc_n = 0; }
function tick() {
  if (keep && t >= nextTap) { tap(kind, place); nextTap = t + PON + gap; }
  const on = tapOn >= 0 && t - tapOn < PON, b = on ? bump(tapA) : null;
  x = []; for (let i = 0; i < N; i++) { const v = [0, 0]; if (on) v[tapK] = b[i]; x.push(v); }
  o = R.step(x); t++;
  if (tapOn >= 0 && t - tapOn >= 2 && t - tapOn <= PON + 1) {          // response = read-out bump height on ticks on+1 .. on+PON
    const u = bump(tapA); let num = 0, den = 0; for (let i = 0; i < N; i++) { num += o[i] * u[i]; den += u[i] * u[i]; } acc_r += num / den; acc_n++;
    if (t - tapOn === PON + 1) { taps.push({ k: tapK, a: tapA, r: acc_r / acc_n, t }); if (taps.length > 60) taps.shift(); }
  }
}
function sel(attr, fn) { document.querySelectorAll('[' + attr + ']').forEach(b => b.addEventListener('click', () => { document.querySelectorAll('[' + attr + ']').forEach(y => y.classList.remove('on')); b.classList.add('on'); fn(b.getAttribute(attr)); })); }
sel('data-k', v => { kind = +v; });
sel('data-d', v => { dens = +v; R = new E.Ring(H.rings[dens], rule); taps = []; });
sel('data-r', v => { rule = (H.meta.rules || {})[v] || H.meta.rule; R = new E.Ring(H.rings[dens], rule); taps = []; });
sel('data-v', v => { speed = +v; });
sel('data-g', v => { gap = +v; });
$('keep').onclick = e => { keep = !keep; e.target.classList.toggle('on', keep); e.target.textContent = keep ? 'keep tapping' : 'resting'; nextTap = t + 2; };
$('once').onclick = () => tap(kind, place);
$('move').onclick = () => { place = (place + Math.PI * (0.6 + 0.8 * Math.random())) % (2 * Math.PI); };
$('reset').onclick = () => { R.reset(); taps = []; };
$('pause').onclick = e => { paused = !paused; e.target.classList.toggle('on', paused); e.target.textContent = paused ? 'play' : 'pause'; };
function size() { const r = cv.getBoundingClientRect(), d = devicePixelRatio || 1; cv.width = Math.round(r.width * d); cv.height = Math.round(r.height * d); }
new ResizeObserver(size).observe(cv); size();
function geom() { const W = cv.width, H2 = cv.height; return { W, H2, cx: W / 2, cy: H2 * 0.40, R0: Math.min(W, H2 * 0.8) * 0.25 }; }
cv.addEventListener('click', ev => { const r = cv.getBoundingClientRect(), d = devicePixelRatio || 1, g = geom();
  const px = (ev.clientX - r.left) * d - g.cx, py = (ev.clientY - r.top) * d - g.cy; if (Math.hypot(px, py) < g.R0 * 0.3) return;
  place = (Math.atan2(-py, px) + 2 * Math.PI) % (2 * Math.PI); tap(kind, place); nextTap = t + PON + gap; });
function draw() {
  const d = devicePixelRatio || 1, g = geom(), { W, H2, cx, cy, R0 } = g, ring = H.rings[dens];
  PY.ground(W, H2, 11);
  // the volume: every point at its learned place
  const h = R.h;
  for (let k = 0; k < ring.n; k++) {
    const a = -2 * Math.PI * ring.s[k] / N, rr = R0 + ring.x[k] * R0 * 0.32, px = cx + rr * Math.cos(a), py = cy + rr * Math.sin(a), v = h[k];
    PY.wash(q => q.arc(px, py, 2.8 * d, 0, 7), v >= 0 ? 'ember' : 'ash', 0.2 + 0.6 * Math.min(1, Math.abs(v))); if (v > 0.2) PY.knot(px, py, 1.6 * d);
  }
  // the skin: two bead rings outside, one per kind; a bead is the column's input links of that kind, its size their strength (1 + tanh s)
  for (let c = 0; c < C; c++) for (let i = 0; i < N; i++) {
    const a = -2 * Math.PI * i / N, rr = R0 * (1.45 + 0.17 * c), f = R.factor(i, c), px = cx + rr * Math.cos(a), py = cy + rr * Math.sin(a), rad = (1.5 + 3.2 * f) * d;
    PY.wash(q => q.arc(px, py, rad, 0, 7), KIND[c].tint, 0.15 + 0.35 * f); PY.circle(px, py, rad, { seed: 100 * c + i, w: 0.7 * d, a: 0.25 + 0.4 * f });
  }
  PY.label('puff links (inner)', cx - R0 * 1.75, cy - R0 * 1.75, { size: 11 * d, align: 'center', a: 0.6 });
  PY.label('prod links (outer)', cx + R0 * 1.75, cy - R0 * 1.75, { size: 11 * d, align: 'center', a: 0.6 });
  // the finger: where the next tap lands; burnt while touching
  const on = tapOn >= 0 && t - tapOn < PON, fa = on ? tapA : place, fr = R0 * 2.05;
  PY.arrow(cx + fr * 1.18 * Math.cos(-fa), cy + fr * 1.18 * Math.sin(-fa), cx + fr * Math.cos(-fa), cy + fr * Math.sin(-fa), { w: (on ? 3 : 1.4) * d, a: on ? 0.95 : 0.45 });
  PY.label(KIND[on ? tapK : kind].name, cx + fr * 1.28 * Math.cos(-fa), cy + fr * 1.28 * Math.sin(-fa) + 4 * d, { size: 12 * d, align: 'center', a: 0.7 });
  // read-out per column: a burnt spoke inward (the startle), and the inner rim flinches with the strongest one
  const flinch = Math.max(0, ...o), rim = []; for (let i = 0; i <= 64; i++) { const a = 2 * Math.PI * i / 64; rim.push([cx + R0 * (0.62 + 0.06 * flinch) * Math.cos(a), cy + R0 * (0.62 + 0.06 * flinch) * Math.sin(a)]); }
  PY.line(rim, { w: (0.8 + 1.6 * flinch) * d, a: 0.25 + 0.5 * Math.min(1, flinch), seed: 7, ends: false });
  if (flinch > 0.15) PY.smudge(cx, cy, R0 * 0.5 * Math.min(1, flinch), R0 * 0.5 * Math.min(1, flinch), { a: 0.12 * Math.min(1, flinch) });
  for (let i = 0; i < N; i++) { const a = -2 * Math.PI * i / N, v = Math.max(0, o[i]), r1 = R0 * 0.58, r2 = r1 - v * R0 * 0.5;
    if (v > 0.02) PY.seg(cx + r1 * Math.cos(a), cy + r1 * Math.sin(a), cx + r2 * Math.cos(a), cy + r2 * Math.sin(a), { w: 3.2 * d, a: 0.3 + 0.65 * Math.min(1, v) }); }
  PY.knot(cx, cy, 3 * d);
  // strip chart: one bar per tap, its height the startle, washed by kind
  const x0 = W * 0.06, x1 = W * 0.94, yb = H2 * 0.95, hh = H2 * 0.17, bw = (x1 - x0) / 60;
  PY.seg(x0, yb, x1, yb, { w: 1 * d, a: 0.5 }); PY.seg(x0, yb - hh, x1, yb - hh, { w: 0.5 * d, a: 0.2, ends: false });
  PY.label('startle per tap (line = a fresh tap)', x0, yb - hh - 6 * d, { size: 11 * d, a: 0.6 });
  taps.forEach((p, i) => { const bx = x0 + i * bw, v = Math.max(0, Math.min(1.1, p.r)) * hh;
    PY.wash(q => q.rect(bx + bw * 0.15, yb - v, bw * 0.7, v), KIND[p.k].tint, 0.45); PY.seg(bx + bw * 0.5, yb, bx + bw * 0.5, yb - v, { w: 0.8 * d, a: 0.5, ends: false }); });
  const last = taps[taps.length - 1];
  $('r1').textContent = last ? `last startle ${last.r.toFixed(2)}` : 'tap the ring';
  $('r2').textContent = `${KIND[kind].name} links here: ${(R.factor(Math.round(place / (2 * Math.PI) * N) % N, kind)).toFixed(2)} of fresh · other kind here: ${(R.factor(Math.round(place / (2 * Math.PI) * N) % N, 1 - kind)).toFixed(2)} · ${ring.n} points (${dens ? '2×' : '1×'})`;
}
let accT = 0, lastT = performance.now();
function loop(now) { const dt = Math.min(100, now - lastT); lastT = now;
  if (!paused) { accT += dt * speed * 12 / 1000; while (accT >= 1) { tick(); accT -= 1; } }
  draw(); requestAnimationFrame(loop); }
requestAnimationFrame(loop);
})();
