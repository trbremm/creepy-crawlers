<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>/* pyro.css: page colours of the owner's drawing style (docs/style/STYLE.md). Load before a page's own <style>.
   Light: pale wood and burnt sepia. Dark: a charred board with pale ink. Canvases are drawn with pyro.js. */
:root{color-scheme:light dark;
  --bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);
  --dim:light-dark(#7b5a3e,#bfa17e);--mute:light-dark(#6b4c33,#d3bb98);--line:light-dark(#d6bf99,#4a3626);
  --acc:light-dark(#8a3b1e,#e0955f);--ember:light-dark(#b4461a,#ff8a4c);--ash:light-dark(#3f6a8a,#86b6e3);--ok:light-dark(#5d7a2a,#a9cf6a);
  --wood:#ead6ab;--burn:#3a2210}
/* a figure box that looks like the board (for boxes a canvas does not fully cover) */
.pyro-board{background:radial-gradient(ellipse at 50% 45%,#efdcb2 35%,#d6b984 100%);color:#3a2210}
.pyro-board::after{content:"";position:absolute;inset:0;pointer-events:none;border-radius:inherit;
  background:repeating-linear-gradient(176deg,rgba(140,98,50,.05) 0 1px,transparent 1px 9px)}
/* SVG schematics: burnt sepia strokes with the burner's wobble */
svg.pyro{filter:url(#pyro-wobble)}
svg.pyro [stroke]:not([stroke="none"]){stroke-linecap:round;stroke-linejoin:round}
/* an SVG or box drawn on the board in burnt ink in light and dark mode (sets the colour variables inside it) */
.pyro-plate{--ink:#3a2210;--mute:#6b4c33;--acc:#8a3b1e;--part:#8a5a12;--ok:#4d6b1f;--bg:#f1e0bb;--panel:#f4e4c4;--line:#c9ab7c;background:radial-gradient(ellipse at 50% 45%,#efdcb2 35%,#dcc193 100%);color:#3a2210}
.pyro-plate svg,svg.pyro-plate{filter:url(#pyro-wobble)}
</style>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6ebd5;color:#422611;font:16px/1.48 system-ui,sans-serif;color-scheme:light}
main{width:min(1210px,94%);margin:10px auto 55px}
header,footer,.row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
header{margin-bottom:18px;border-bottom:1px solid #c9ab7c;padding-bottom:15px;justify-content:space-between}
h1,h2{font-family:Georgia,serif;margin:0;line-height:1.1}h1{font-size:clamp(35px,5vw,56px);letter-spacing:-.04em}
h2{font-size:25px;margin:6px 0 10px}p{margin:8px 0 14px}
small,.tag{font:700 12px/1.4 system-ui;letter-spacing:.13em;text-transform:uppercase;color:#824120}
section{display:grid;grid-template-columns:minmax(0,2.4fr) minmax(305px,1fr);gap:26px}
figure{margin:0;position:sticky;top:8px;align-self:start;border-radius:16px;overflow:hidden;background:#efdbb6;border:1px solid #b99869;box-shadow:0 6px 20px #59300c14}
canvas{display:block;width:100%;height:auto}
footer{padding:10px 12px;background:#fff7e6;border-top:1px solid #c9ab7c}
button,select{font:bold 15px system-ui;color:#582d18;background:#fff9e9;border:1px solid #a87c52;border-radius:24px;padding:9px 14px;cursor:pointer}
button:hover,select:hover{background:#f5d6a1}button:disabled{opacity:.55;cursor:default}
.primary,button[aria-pressed=true]{color:#fff7e6;background:#843912;border-color:#843912}.primary:hover{background:#602608}
#speed{margin-left:auto}#change{min-height:110px}
aside{padding-top:2px}article{border-top:1px solid #c9ab7c;padding-top:13px;margin-top:12px}
a{color:#813911}details{font-size:15px}summary{cursor:pointer;font-weight:bold}
#events{padding:0;list-style:none;font-size:15px;min-height:120px}li{display:flex;gap:10px;margin-bottom:6px}
li b{min-width:34px;color:#8a3b1e;font-variant-numeric:tabular-nums}
#score{font:19px Georgia,serif;color:#69381c}
@media(max-width:850px){section{display:block}figure{position:relative;top:0}aside{margin-top:14px}main{margin-top:8px}header{gap:10px}footer{gap:5px;padding:8px}button,select{padding:8px 10px;font-size:14px}#change{min-height:0}#events{min-height:0}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>
<main>
<header><div><small>DrFrankenstein &nbsp; / &nbsp; Compiled twin</small><h1>@@AG:fields:h1@@</h1></div>
<div><div class="tag">Beats caught</div><output id="score"></output></div></header>
<section>
<figure id="stage">
<canvas width="1640" height="1120" aria-label="The folded pulse circuit, rolling BOLT and recent beats"></canvas>
<footer><button id="pause" class="primary">@@AG:fields:button@@</button><button id="step">@@AG:fields:button-2@@</button>
<button id="restart">@@AG:fields:button-3@@</button>
<select id="speed" aria-label="Playback speed"><option value="480">@@AG:fields:option@@</option><option value="215" selected>@@AG:fields:option-2@@</option><option value="85">@@AG:fields:option-3@@</option></select></footer>
</figure>
<aside>
<p><a href="rooms.html">Build a light room</a> · <a href="whole.html">Can it hear over itself?</a> · <a href="motion.html">Try your phone</a> · <a href="ear.html">Grow a listening ear</a> · <a href="onestream.html">Talk over the beat</a></p>

<small>Four knocks · one missing</small>
<h2>@@AG:fields:h2@@</h2>
<div class="row"><button data-word="stop">@@AG:fields:button-4@@</button><button data-word="here">@@AG:fields:button-5@@</button>
<button data-word="again">@@AG:fields:button-6@@</button><button data-word="me">@@AG:fields:button-7@@</button></div>
<p><strong id="heard" aria-live="polite"></strong></p>
<p>@@AG:fields:p@@ <b>Stop</b> and change the beacon to 12. Watch the loop grow while the ball rests.
Send <b>Here</b> to release the brake. <b>Again</b> and <b>Me</b> leave it alone.</p>
<small>Change the beacon</small>
<h2>@@AG:fields:h2-2@@</h2>
<div class="row"><button id="auto">@@AG:fields:button-8@@</button><button data-n="8">@@AG:fields:button-9@@</button><button data-n="12">@@AG:fields:button-10@@</button><button data-n="16">@@AG:fields:button-11@@</button><button id="skip">@@AG:fields:button-12@@</button></div>
<p><button id="shift">@@AG:fields:button-13@@</button></p>
<p id="source"></p>
<p><a href="https://github.com/trbremm/creepy-crawlers/tree/research/bolt-nursery/nursery">Wake a local FrankenBOLT</a> and see which light forecast survives until tomorrow.</p>
<article id="change"><small id="state"></small><h2 id="title"></h2><p id="reason"></p></article>
<article><small>Field notes &nbsp; / &nbsp; tick</small><ul id="events"></ul></article>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p><p>@@AG:fields:p-7@@</p></details>
</aside></section></main>
<script>if(location.protocol==='file:' && !location.pathname.includes('/docs/frankenbolt/'))
document.querySelector('.cc-home')?.setAttribute('href','#stage');</script><script>
/* pyro.js: the owner's drawing style for every toy on the site (owner, 2026-12-09: "All toys should have my drawing style").
   The style is the owner's pyrography board (docs/style/STYLE.md, owner_pyrography_spider_and_moth.jpg):
   pale wood, burnt sepia lines that wobble a little and darken where they end, legs as outlined tubes with knots at the joints,
   shading by stippling (denser away from the light, upper left), short hatching, thin curved threads (the web) for grids,
   soft burnt smudges for anything fast, fading trails.

   Usage (canvas):
     <script src="../style/pyro.js"><\/script>
     const P = Pyro.kit(ctx);            // ctx: a 2-D canvas context (any transform; sizes are in its units)
     P.ground(w, h);                     // the wood board, cached per size
     P.line([[x,y],...], {w:1.4, a:.9, seed:3});   P.seg(x0,y0,x1,y1)   P.thread(a, b)   P.grid(x,y,w,h,step)
     P.ball(x, y, r)   P.circle(x,y,r)   P.stipple(x,y,r)   P.hatch(x,y,w,h)   P.tube(pts, radii)   P.leg(pts, r)
     P.knot(x,y)   P.smudge(x,y,rx,ry)   P.trail(pts)   P.arrow(x0,y0,x1,y1)   P.label(text,x,y)   P.wash(pathFn, 'ember', .25)
   Usage (SVG schematics): add class "pyro" to an <svg>; strokes get the burner's wobble (an SVG filter) and the sepia ink.
   Colour: ink only, plus soft washes from Pyro.TINT for things that must differ (species, sign, warm/cold); never bright fills.
   Seeds keep the wobble fixed per thing, so a drawing does not boil from frame to frame.
   The board stays pale wood in dark mode too (a lit board on a dark page); the page around it follows the theme (pyro.css). */
(function () {
  'use strict';
  const INK = [58, 34, 16];
  const ink = (a = 1) => `rgba(${INK[0]},${INK[1]},${INK[2]},${a})`;
  const hn = i => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); };
  const TINT = {          // soft washes, used thin under burnt lines
    ember: [180, 70, 26], ash: [63, 106, 138], moss: [93, 122, 42], ochre: [184, 134, 43],
    plum: [122, 61, 92], rust: [138, 59, 30], sea: [52, 110, 120], clay: [160, 96, 64],
  };
  const TINT_ORDER = ['ember', 'ash', 'moss', 'plum', 'ochre', 'sea', 'rust', 'clay'];
  const tint = (name, a = 0.3) => { const c = TINT[name] || TINT.ember; return `rgba(${c[0]},${c[1]},${c[2]},${a})`; };
  const nthTint = (i, a = 0.3) => tint(TINT_ORDER[((i % TINT_ORDER.length) + TINT_ORDER.length) % TINT_ORDER.length], a);
  const PALE = 'rgba(244,228,196,.93)', WOOD = '#ead6ab', WOOD_HI = '#efdcb2', WOOD_LO = '#d6b984';

  const boards = new Map();
  function board(w, h, seed = 0) {        // the board: wood colour, darker towards the edges, faint grain, one knot
    w = Math.max(1, Math.round(w)); h = Math.max(1, Math.round(h));
    const key = w + 'x' + h + ':' + seed; if (boards.has(key)) return boards.get(key);
    const c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d');
    const gr = q.createRadialGradient(w * 0.5, h * 0.45, Math.min(w, h) * 0.2, w * 0.5, h * 0.5, Math.max(w, h) * 0.66);
    gr.addColorStop(0, WOOD_HI); gr.addColorStop(1, WOOD_LO); q.fillStyle = gr; q.fillRect(0, 0, w, h);
    const lines = Math.round(30 + h / 7);
    for (let i = 0; i < lines; i++) {
      const y0 = hn(i + seed * 101) * h, a = 0.03 + hn(i + 7 + seed) * 0.06;
      q.strokeStyle = `rgba(140,98,50,${a})`; q.lineWidth = 0.6 + hn(i + 3 + seed) * 1.4; q.beginPath();
      for (let x = -20; x <= w + 40; x += 20) { const y = y0 + Math.sin(x * 0.004 + i) * 6 + Math.sin(x * 0.013 + i * 3) * 2; x < 0 ? q.moveTo(x, y) : q.lineTo(x, y); }
      q.stroke();
    }
    q.strokeStyle = 'rgba(120,80,40,.06)';
    const kx = w * (0.75 + 0.15 * hn(seed + 5)), ky = h * (0.6 + 0.25 * hn(seed + 9));
    for (let r = 4; r < 26; r += 5) { q.beginPath(); q.ellipse(kx, ky, r * 2.2, r, 0.1, 0, 7); q.stroke(); }
    if (boards.size > 24) boards.delete(boards.keys().next().value);
    boards.set(key, c); return c;
  }

  function kit(g) {
    const K = {};
    K.ctx = g;
    K.ground = (w, h, seed = 0, x = 0, y = 0) => { g.drawImage(board(w, h, seed), x, y, w, h); };
    // a burnt line through points: slight wobble, round caps, darker dots where it ends
    K.line = (pts, o = {}) => {
      if (!pts || pts.length < 2) return;
      const w = o.w ?? 1.4, a = o.a ?? 0.9, seed = o.seed ?? 1, wob = o.wob ?? 0.9, ends = o.ends ?? true;
      g.strokeStyle = o.col || ink(a); g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
      pts.forEach((p, i) => { const j = (i === 0 || i === pts.length - 1) ? 0 : (hn(seed * 31 + i) - 0.5) * wob; i ? g.lineTo(p[0] + j, p[1] - j) : g.moveTo(p[0], p[1]); });
      if (o.close) g.closePath();
      g.stroke();
      if (ends && !o.close) { g.fillStyle = o.col || ink(Math.min(1, a + 0.1)); for (const p of [pts[0], pts[pts.length - 1]]) { g.beginPath(); g.arc(p[0], p[1], w * 0.85, 0, 7); g.fill(); } }
    };
    // a straight burnt stroke, cut into short pieces so it can wobble
    K.seg = (x0, y0, x1, y1, o = {}) => {
      const L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(1, Math.min(40, Math.round(L / (o.step || 9)))), pts = [];
      for (let i = 0; i <= n; i++) pts.push([x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n]);
      K.line(pts, o);
    };
    // a smooth closed or open curve through points (quadratic through mid points), wobbling slightly
    K.curve = (pts, o = {}) => {
      if (!pts || pts.length < 2) return;
      const seed = o.seed ?? 1, wob = o.wob ?? 0.7, a = o.a ?? 0.9;
      const Q = pts.map((p, i) => [p[0] + (hn(seed * 17 + i) - 0.5) * wob, p[1] + (hn(seed * 23 + i) - 0.5) * wob]);
      g.strokeStyle = o.col || ink(a); g.lineWidth = o.w ?? 1.4; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
      const m = (u, v) => [(u[0] + v[0]) / 2, (u[1] + v[1]) / 2];
      if (o.close) { const n = Q.length, s = m(Q[n - 1], Q[0]); g.moveTo(s[0], s[1]); for (let i = 0; i < n; i++) { const e = m(Q[i], Q[(i + 1) % n]); g.quadraticCurveTo(Q[i][0], Q[i][1], e[0], e[1]); } g.closePath(); }
      else { g.moveTo(Q[0][0], Q[0][1]); for (let i = 1; i < Q.length - 1; i++) { const e = m(Q[i], Q[i + 1]); g.quadraticCurveTo(Q[i][0], Q[i][1], e[0], e[1]); } g.lineTo(Q[Q.length - 1][0], Q[Q.length - 1][1]); }
      if (o.fill) { g.fillStyle = o.fill; g.fill(); }
      g.stroke();
    };
    K.circle = (cx, cy, r, o = {}) => {       // a wobbly burnt circle (or ellipse with o.ry, o.rot)
      const seed = o.seed ?? 1, n = Math.max(12, Math.min(40, Math.round(r * 1.2))), ry = o.ry ?? r, rot = o.rot ?? 0, c = Math.cos(rot), s = Math.sin(rot), pts = [];
      for (let i = 0; i < n; i++) { const t = i / n * 6.2832, k = 1 + (hn(seed + i) - 0.5) * (o.wob ?? Math.min(0.06, 1.2 / Math.max(1, r))), x = Math.cos(t) * r * k, y = Math.sin(t) * ry * k; pts.push([cx + x * c - y * s, cy + x * s + y * c]); }
      K.curve(pts, { ...o, close: true, wob: 0 });
    };
    // stippling inside a disc (or ellipse), denser on the side away from the light (upper left)
    K.stipple = (cx, cy, r, o = {}) => {
      const seed = o.seed ?? 1, num = o.n ?? Math.min(320, Math.round(14 + r * r * 0.9)), ry = o.ry ?? r, lx = o.lx ?? -0.6, ly = o.ly ?? -0.8, d = o.dot ?? 1.25;
      g.fillStyle = o.col || ink(o.a ?? 0.72);
      for (let j = 0; j < num; j++) {
        const t = hn(seed + j * 3.1) * 6.283, rr = Math.sqrt(hn(seed + j * 7.7)), dx = Math.cos(t), dy = Math.sin(t), sh = -(dx * lx + dy * ly);
        if (o.even ? hn(seed + j * 1.3) > 0.6 : hn(seed + j * 1.3) > 0.12 + 0.88 * Math.max(0, sh) * rr) continue;
        g.fillRect(cx + dx * rr * r - d / 2, cy + dy * rr * ry - d / 2, d, d);
      }
    };
    // stippling over a rectangle, thicker towards one edge (o.side: 'bottom' | 'top' | 'left' | 'right' | 'even')
    K.stippleRect = (x, y, w, h, o = {}) => {
      const seed = o.seed ?? 1, num = o.n ?? Math.round(w * h / 60), side = o.side || 'bottom', d = o.dot ?? 1.2;
      g.fillStyle = o.col || ink(o.a ?? 0.5);
      for (let j = 0; j < num; j++) {
        const u = hn(seed + j * 2.7), v = hn(seed + j * 5.3), keep = hn(seed + j * 9.1);
        const t = side === 'bottom' ? v : side === 'top' ? 1 - v : side === 'right' ? u : side === 'left' ? 1 - u : 0.5;
        if (keep > (side === 'even' ? 0.6 : t * t)) continue;
        g.fillRect(x + u * w - d / 2, y + v * h - d / 2, d, d);
      }
    };
    // short parallel strokes across a rectangle (clip to a shape first for other outlines)
    K.hatch = (x, y, w, h, o = {}) => {
      const gap = o.gap ?? 5, ang = o.ang ?? -0.8, len = o.len ?? Math.min(w, h), seed = o.seed ?? 1;
      g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
      g.strokeStyle = o.col || ink(o.a ?? 0.45); g.lineWidth = o.w ?? 0.9; g.lineCap = 'round';
      const dx = Math.cos(ang), dy = Math.sin(ang), span = w + h;
      for (let s = -span, i = 0; s < span; s += gap, i++) {
        const cx = x + w / 2 + s * -dy, cy = y + h / 2 + s * dx, j = (hn(seed + i) - 0.5) * len * 0.3;
        g.beginPath(); g.moveTo(cx - dx * (len / 2 + j), cy - dy * (len / 2 + j)); g.lineTo(cx + dx * (len / 2 - j), cy + dy * (len / 2 - j)); g.stroke();
      }
      g.restore();
    };
    // a ball as on the board: pale fill, stippled shadow side, wobbly outline; o.wash tints it softly
    K.ball = (cx, cy, r, o = {}) => {
      const seed = o.seed ?? 1;
      g.fillStyle = o.fill || PALE; g.beginPath(); g.ellipse(cx, cy, r, o.ry ?? r, o.rot ?? 0, 0, 7); g.fill();
      if (o.wash) { g.fillStyle = o.wash; g.fill(); }
      if (r >= 2.5) K.stipple(cx, cy, r * 0.96, { seed, ry: (o.ry ?? r) * 0.96, n: o.n, a: o.sa });
      K.circle(cx, cy, r, { seed, w: o.w ?? Math.max(0.9, Math.min(1.8, r * 0.18)), a: o.a ?? 0.9, ry: o.ry, rot: o.rot });
    };
    K.knot = (x, y, r = 1.8, a = 0.9) => { g.fillStyle = ink(a); g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
    // an outlined tube along points (legs, tentacles, bodies): two close burnt lines, knots at the joints, stippled shadow side
    K.tube = (P, rad, o = {}) => {
      const N = P.length; if (N < 2) return;
      const R = typeof rad === 'number' ? P.map(() => rad) : rad, nr = [];
      for (let i = 0; i < N; i++) { const a = P[Math.max(0, i - 1)], b = P[Math.min(N - 1, i + 1)], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1; nr.push([-dy / l, dx / l]); }
      const L = P.map((p, i) => [p[0] + nr[i][0] * R[i], p[1] + nr[i][1] * R[i]]), Rt = P.map((p, i) => [p[0] - nr[i][0] * R[i], p[1] - nr[i][1] * R[i]]);
      const seed = o.seed ?? 11;
      g.fillStyle = o.fill || 'rgba(232,206,170,.95)'; g.beginPath(); L.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); for (let i = N - 1; i >= 0; i--) g.lineTo(Rt[i][0], Rt[i][1]); g.closePath(); g.fill();
      if (o.wash) { g.fillStyle = o.wash; g.fill(); }
      const thin = Math.max(...R) < 2.2;
      if (!thin && o.shade !== false) for (let k = 0; k < N - 1; k++) {
        const a = P[k], b = P[k + 1], n0 = nr[k], side = (n0[0] * -0.6 + n0[1] * -0.8) > 0 ? -1 : 1, rk = R[k], cnt = Math.min(48, Math.round(6 + Math.hypot(b[0] - a[0], b[1] - a[1]) * rk * 0.12));
        g.fillStyle = ink(0.7);
        for (let j = 0; j < cnt; j++) { const u = hn(seed + k * 97 + j), v = Math.pow(hn(seed + k * 53 + j * 3), 0.6); if (hn(seed + k * 11 + j * 7) > v) continue; const s = side * v * 0.92;
          g.fillRect(a[0] + (b[0] - a[0]) * u + n0[0] * rk * s - 0.6, a[1] + (b[1] - a[1]) * u + n0[1] * rk * s - 0.6, 1.2, 1.2); }
      }
      const lw = o.w ?? (thin ? 1.1 : 1.5);
      if (thin) { K.line(P, { w: Math.max(lw, R[0] * 2), a: o.a ?? 0.9, seed, ends: false }); }
      else { K.line(L, { w: lw, a: o.a ?? 0.92, seed, ends: false }); K.line(Rt, { w: lw, a: o.a ?? 0.92, seed: seed + 12, ends: false }); }
      if (o.knots !== false) for (let i = (o.knotEnds ? 0 : 1); i < N - (o.knotEnds ? 0 : 1); i++) {
        if (!thin) { K.line([L[i], Rt[i]], { w: 1, a: 0.5, seed: seed + 40 + i, ends: false }); K.knot(L[i][0], L[i][1], 1.5); K.knot(Rt[i][0], Rt[i][1], 1.5); }
        else K.knot(P[i][0], P[i][1], Math.max(1.4, R[i] * 1.6));
      }
      if (o.cap !== false && !thin) { g.strokeStyle = ink(0.9); g.lineWidth = lw; g.beginPath(); g.arc(P[N - 1][0], P[N - 1][1], R[N - 1], 0, 7); g.stroke(); }
    };
    K.leg = (pts, r = 2.2, o = {}) => K.tube(pts, r, { cap: false, ...o });
    // a thin, slightly sagging thread between two points (the web): for grids, room edges, links
    K.thread = (a, b, o = {}) => {
      const seed = o.seed ?? 1, sag = o.sag ?? (2 + hn(seed) * 4);
      const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag];   // threads sag downwards, as on the board
      g.strokeStyle = o.col || ink(o.a ?? 0.3); g.lineWidth = o.w ?? 0.9; g.lineCap = 'round'; g.beginPath(); g.moveTo(a[0], a[1]); g.quadraticCurveTo(m[0], m[1], b[0], b[1]); g.stroke();
    };
    K.grid = (x, y, w, h, step = 40, o = {}) => {
      let i = 0;
      for (let gx = x + (o.offx ?? 0); gx <= x + w + 0.5; gx += step) K.thread([gx, y], [gx, y + h], { a: o.a ?? 0.16, sag: 0, seed: i++, w: o.w ?? 0.8 });
      for (let gy = y + (o.offy ?? 0); gy <= y + h + 0.5; gy += step) K.thread([x, gy], [x + w, gy], { a: o.a ?? 0.16, sag: (hn(i++) - 0.5) * 3, seed: i, w: o.w ?? 0.8 });
    };
    // a soft burnt smudge: wings in motion, glow of an active cell, a scorch
    K.smudge = (x, y, rx, ry = rx, o = {}) => {
      const a = o.a ?? 0.35; g.save(); g.translate(x, y); g.rotate(o.rot ?? 0); g.scale(1, ry / (rx || 1));
      const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx); const c = o.tint ? (TINT[o.tint] || TINT.ember) : INK;
      gr.addColorStop(0, `rgba(${c[0]},${c[1]},${c[2]},${a})`); gr.addColorStop(0.55, `rgba(${c[0]},${c[1]},${c[2]},${a * 0.45})`); gr.addColorStop(1, `rgba(${c[0]},${c[1]},${c[2]},0)`);
      g.fillStyle = gr; g.beginPath(); g.arc(0, 0, rx, 0, 7); g.fill(); g.restore();
    };
    // a fading trail (oldest first): dots of burn that fade into the wood, like an animation smear
    K.trail = (pts, o = {}) => {
      const n = pts.length; if (n < 2) return; const w = o.w ?? 1.6, a = o.a ?? 0.6, every = o.every ?? 1;
      g.lineCap = 'round';
      for (let i = 1; i < n; i += every) { const f = i / (n - 1); g.strokeStyle = o.tint ? tint(o.tint, a * f) : ink(a * f); g.lineWidth = w * (0.4 + 0.6 * f);
        g.beginPath(); g.moveTo(pts[i - every] ? pts[i - every][0] : pts[i - 1][0], pts[i - every] ? pts[i - every][1] : pts[i - 1][1]); g.lineTo(pts[i][0], pts[i][1]); g.stroke(); }
    };
    // a burnt arrow with a small open head
    K.arrow = (x0, y0, x1, y1, o = {}) => {
      K.seg(x0, y0, x1, y1, { ...o, ends: false });
      const t = Math.atan2(y1 - y0, x1 - x0), h = o.head ?? 7, sp = 0.45;
      K.line([[x1 - h * Math.cos(t - sp), y1 - h * Math.sin(t - sp)], [x1, y1], [x1 - h * Math.cos(t + sp), y1 - h * Math.sin(t + sp)]], { ...o, ends: false, wob: 0.3 });
    };
    // a hand label, burnt italic
    K.label = (s, x, y, o = {}) => {
      g.font = `${o.bold ? '700 ' : ''}italic ${o.size ?? 13}px Alegreya, Georgia, serif`; g.textAlign = o.align || 'left'; g.textBaseline = o.base || 'alphabetic';
      g.fillStyle = o.col || ink(o.a ?? 0.85); g.fillText(s, x, y); g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    };
    // a soft tint inside a path built by fn(ctx)
    K.wash = (fn, name = 'ember', a = 0.25) => { g.beginPath(); fn(g); g.fillStyle = Array.isArray(name) ? `rgba(${name[0]},${name[1]},${name[2]},${a})` : tint(name, a); g.fill(); };
    // a framed panel drawn on the board: pale plate with a burnt border (for insets and readouts)
    K.plate = (x, y, w, h, o = {}) => {
      g.fillStyle = o.fill || 'rgba(244,230,200,.7)'; g.fillRect(x, y, w, h);
      K.line([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], { close: true, w: o.w ?? 1.2, a: o.a ?? 0.7, seed: o.seed ?? 5, wob: 0.6 });
    };

    // ---- ink-drawing tools (owner's pen-and-ink sketchbooks, 2026-12-09; see STYLE.md "Ink drawings"): ----
    // hatching clipped to any outline: parallel strokes that break now and then and wobble, a second layer across them where it is dark.
    // o.gap (spacing, px), o.ang (radians), o.cross (0..1: share of the area that gets the crossing layer), o.a, o.w, o.seed, o.broken (0..1)
    K.hatchPoly = (poly, o = {}) => {
      if (!poly || poly.length < 3) return;
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity; for (const p of poly) { if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; if (p[1] < y0) y0 = p[1]; if (p[1] > y1) y1 = p[1]; }
      if (o.view) { x0 = Math.max(x0, -4); y0 = Math.max(y0, -4); x1 = Math.min(x1, o.view[0] + 4); y1 = Math.min(y1, o.view[1] + 4); }   // only what can be seen
      if (x1 - x0 < 1 || y1 - y0 < 1) return;
      const gap = Math.max(1.2, o.gap ?? 5), seed = o.seed ?? 1, br = o.broken ?? 0.25;
      g.save(); g.beginPath(); poly.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); g.clip();
      g.strokeStyle = o.col || ink(o.a ?? 0.6); g.lineWidth = o.w ?? 0.9; g.lineCap = 'round';
      const layer = (ang, sd, frac) => { const dx = Math.cos(ang), dy = Math.sin(ang), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, R = Math.hypot(x1 - x0, y1 - y0) / 2 + 2, n = Math.ceil(2 * R / gap);
        if (n > 900) return; g.beginPath();
        for (let i = 0; i <= n; i++) { const s0 = -R + i * gap + (hn(sd + i) - 0.5) * gap * 0.5, px = cx - dy * s0, py = cy + dx * s0; let t = -R - hn(sd + i * 3) * gap * 2;
          while (t < R) { const L = gap * (3 + 10 * hn(sd + i * 7 + t)), e = Math.min(R, t + L), wj = (hn(sd + i * 11 + t) - 0.5) * gap * 0.35;
            if (hn(sd + i * 5 + t * 1.7) < frac) { g.moveTo(px + dx * t, py + dy * t); g.quadraticCurveTo(px + dx * (t + e) / 2 - dy * wj, py + dy * (t + e) / 2 + dx * wj, px + dx * e, py + dy * e); }
            t = e + gap * br * 4 * hn(sd + i * 13 + t); } }
        g.stroke(); };
      layer(o.ang ?? -0.9, seed, 1);
      if ((o.cross ?? 0) > 0) layer((o.ang ?? -0.9) + 1.25, seed + 500, o.cross);
      g.restore();
    };
    // a nervous contour: the same line burnt two or three times, each pass a little off, as a pen goes back over a shape
    K.nervous = (pts, o = {}) => { const n = o.passes ?? 2, j = o.jit ?? 1.2; for (let k = 0; k < n; k++) K.line(pts.map((p, i) => [p[0] + (hn((o.seed ?? 1) * 7 + k * 31 + i) - 0.5) * j * (k ? 1 : 0.3), p[1] + (hn((o.seed ?? 1) * 13 + k * 17 + i) - 0.5) * j * (k ? 1 : 0.3)]), { ...o, a: (o.a ?? 0.9) * (k ? 0.55 : 1), w: (o.w ?? 1.3) * (k ? 0.7 : 1), seed: (o.seed ?? 1) + k * 3, ends: k === 0 && o.ends !== false }); };
    // scribbled loops (foliage, soil crumbs, nests): small overlapping loops along a path or inside a disc
    K.scribble = (cx, cy, r, o = {}) => { const n = o.n ?? Math.round(6 + r * 0.8), seed = o.seed ?? 1; g.strokeStyle = o.col || ink(o.a ?? 0.7); g.lineWidth = o.w ?? 0.9; g.beginPath();
      for (let k = 0; k < n; k++) { const a = hn(seed + k * 3.1) * 6.283, d = r * Math.sqrt(hn(seed + k * 5.3)), x = cx + d * Math.cos(a), y = cy + d * Math.sin(a) * (o.flat ?? 1), rr = r * (0.12 + 0.2 * hn(seed + k * 7.7)), a0 = hn(seed + k) * 6.283;
        g.moveTo(x + rr * Math.cos(a0), y + rr * Math.sin(a0)); g.ellipse(x, y, rr, rr * (0.6 + 0.4 * hn(seed + k * 9)), a0, a0, a0 + 5 + hn(seed + k * 2)); }
      g.stroke(); };
    return K;
  }

  // SVG: a shared wobble filter, applied by CSS to svg.pyro (pyro.css); injected once
  function svgFilter() {
    if (document.getElementById('pyro-defs')) return;
    const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    s.setAttribute('id', 'pyro-defs'); s.setAttribute('width', '0'); s.setAttribute('height', '0'); s.setAttribute('aria-hidden', 'true');
    s.style.position = 'absolute'; s.style.width = '0'; s.style.height = '0';
    s.innerHTML = '<defs><filter id="pyro-wobble" x="-5%" y="-5%" width="110%" height="110%">' +
      '<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="7" result="n"/>' +
      '<feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G"/></filter></defs>';
    (document.body || document.documentElement).appendChild(s);
    const st = document.createElement('style'); st.id = 'pyro-svg-css';
    st.textContent = 'svg.pyro{filter:url(#pyro-wobble)} svg.pyro *{stroke-linecap:round;stroke-linejoin:round}';
    document.head.appendChild(st);
  }
  if (typeof document !== 'undefined') {
    if (document.body) svgFilter(); else document.addEventListener('DOMContentLoaded', svgFilter);
  }

  const api = { kit, board, ink, tint, nthTint, hn, INK, TINT, TINT_ORDER, PALE, WOOD, WOOD_HI, WOOD_LO, svgFilter };
  if (typeof window !== 'undefined') window.Pyro = api;
  if (typeof module !== 'undefined') module.exports = api;
})();

</script>
<script>
// Generated by python sphero/build_frankenbolt.py from the BOLT twin and genome8.
globalThis.FrankenParts = (() => {
/** Planar rolling-ball bench. Distances are metres, angles radians and time seconds. */
const DEFAULT = Object.freeze({
  radius: 0.036, mass: 0.19, maxSpeed: 0.9, traction: 2.4,
  motorTau: 0.21, rollingDrag: 0.24, restitution: 0.48,
  width: 2.8, height: 1.65, dt: 0.005, observeEvery: 4,
  positionNoise: 0, velocityNoise: 0, accelerationNoise: 0,
});
const EPS = 1e-10;
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const scale = (v, s) => [s * v[0], s * v[1]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1];
const length = v => Math.hypot(...v);
const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
const direction = heading => [Math.cos(heading), Math.sin(heading)];
const finitePair = p => Array.isArray(p) && p.length === 2 && p.every(Number.isFinite);

function random(seed) {
  let state = seed >>> 0;
  return () => {
    state = (Math.imul(state, 1664525) + 1013904223) >>> 0;
    return (state + 0.5) / 4294967296;
  };
}

function sweptCircle(p, v, radius, limit) {
  const b = dot(p, v), a = dot(v, v);
  if (b >= -EPS || a <= EPS) return Infinity;
  const c = dot(p, p) - radius * radius;
  if (c <= EPS) return 0;
  const discriminant = b * b - a * c;
  if (discriminant < 0) return Infinity;
  const time = c / (-b + Math.sqrt(discriminant));
  return time <= limit ? time : Infinity;
}

function earliestHit(robot, target, stones, arena, limit) {
  let best = null;
  if (target) {
    const time = sweptCircle(sub(robot.position, target.position), sub(robot.velocity, target.velocity),
                             robot.radius + target.radius, limit);
    if (Number.isFinite(time)) best = { time, kind: 'target' };
  }

  for (const stone of stones) {
    const time = sweptCircle(sub(robot.position, stone.position), robot.velocity,
                             robot.radius + stone.radius, limit);
    if (Number.isFinite(time) && (!best || time < best.time)) best = { time, kind: 'stone', stone };
  }

  for (let axis = 0; axis < 2; axis++) {
    const v = robot.velocity[axis];
    if (Math.abs(v) <= EPS) continue;
    const edge = v > 0 ? arena[axis] - robot.radius : robot.radius;
    const time = Math.max(0, (edge - robot.position[axis]) / v);
    if (time <= limit && (!best || time < best.time)) {
      const normal = [0, 0];
      normal[axis] = -Math.sign(v);
      best = { time, kind: 'wall', normal };
    }
  }
  return best;
}

// Frictionless resting contacts project onto the common tangent cone.
function fixedContactVelocity(velocity, normals) {
  const feasible = v => normals.every(n => dot(v, n) >= -EPS);
  if (feasible(velocity)) return velocity;
  const choices = [[0, 0], ...normals.map(n => sub(velocity, scale(n, dot(velocity, n))))];
  return choices.filter(feasible).reduce((a, b) =>
    length(sub(a, velocity)) <= length(sub(b, velocity)) ? a : b);
}

function advance(body, dt) {
  if (body) body.position = add(body.position, scale(body.velocity, dt));
}

function validate(settings, start, velocity, target) {
  for (const [key, value] of Object.entries(settings)) {
    if (!Object.hasOwn(DEFAULT, key) || !Number.isFinite(value) || value < 0) {
      throw new RangeError(`Invalid simulator parameter: ${key}`);
    }
  }
  const { radius, mass, dt, motorTau, restitution, width, height, observeEvery } = settings;
  if (!radius || !mass || !dt || !motorTau || restitution > 1 || width <= 2 * radius ||
      height <= 2 * radius || !Number.isSafeInteger(observeEvery) || observeEvery < 1) {
    throw new RangeError('Check the body, arena and clock parameters');
  }
  if (!finitePair(start) || !finitePair(velocity) ||
      start[0] < radius || start[0] > width - radius ||
      start[1] < radius || start[1] > height - radius) {
    throw new RangeError('The robot needs a finite position and velocity inside the arena');
  }
  if (target && (!finitePair(target.position) || !finitePair(target.velocity) ||
      !(target.radius > 0) || !Number.isFinite(target.radius) ||
      (target.mass != null && (!(target.mass > 0) || !Number.isFinite(target.mass))) ||
      length(sub(start, target.position)) < radius + target.radius - EPS)) {
    throw new RangeError('The target needs valid dimensions and a non-overlapping start');
  }
}

function freeRollVelocity(velocity, command, config, surfaceDrag = 0, surfaceAcceleration = [0, 0]) {
  const desired = scale(direction(command.heading), clamp(command.speed, 0, config.maxSpeed));
  const drive = sub(scale(sub(desired, velocity), 1 / config.motorTau), scale(velocity, config.rollingDrag + surfaceDrag));
  const magnitude = length(drive);
  const applied = magnitude > config.traction ? scale(drive, config.traction / magnitude) : drive;
  return add(velocity, scale(add(applied, surfaceAcceleration), config.dt));
}

function createTwin({ parameters = {}, seed = 11, start = [0.42, 0.825],
                             velocity = [0, 0], target = null, stones = [] } = {}) {
  const config = { ...DEFAULT, ...parameters };
  if (!Number.isSafeInteger(seed)) throw new RangeError('The seed must be an integer');
  validate(config, start, velocity, target);
  const robot = { position: [...start], velocity: [...velocity], radius: config.radius };
  const obstacle = target && { ...target, position: [...target.position], velocity: [...target.velocity] };
  const staticStones = stones.map(({ position, radius }) => {
    if (!finitePair(position) || !(radius > 0) || !Number.isFinite(radius) ||
        length(sub(start, position)) < config.radius + radius - EPS) {
      throw new RangeError('A fixed stone needs a valid radius and a non-overlapping start');
    }
    return { position: [...position], radius, velocity: [0, 0] };
  });
  const arena = [config.width, config.height];
  const rand = random(seed);
  const events = [];
  const counts = new Map();
  let tick = 0, command = { speed: 0, heading: 0 };
  let sensorVelocity = [...velocity], sensorTick = 0;
  let observation = observe();

  function noisy(pair, sigma) {
    if (!sigma) return [...pair];
    const radius = sigma * Math.sqrt(-2 * Math.log(rand()));
    const angle = 2 * Math.PI * rand();
    return add(pair, scale(direction(angle), radius));
  }

  function observe() {
    const elapsed = (tick - sensorTick) * config.dt;
    const acceleration = elapsed ? scale(sub(robot.velocity, sensorVelocity), 1 / elapsed) : [0, 0];
    sensorVelocity = [...robot.velocity];
    sensorTick = tick;
    return {
      t: tick * config.dt,
      position: noisy(robot.position, config.positionNoise),
      velocity: noisy(robot.velocity, config.velocityNoise),
      acceleration: noisy(acceleration, config.accelerationNoise),
      command: { ...command },
    };
  }

  function step(next = command, { surfaceDrag = 0, surfaceAcceleration = [0, 0] } = {}) {
    if (!Number.isFinite(next?.speed) || !Number.isFinite(next?.heading)) {
      throw new TypeError('Expected a command with finite speed and heading');
    }
    if (!Number.isFinite(surfaceDrag) || surfaceDrag < 0) {
      throw new RangeError('Surface drag must be finite and nonnegative');
    }
    if (!finitePair(surfaceAcceleration)) throw new TypeError('Expected finite surface acceleration');
    command = { speed: clamp(next.speed, 0, config.maxSpeed), heading: next.heading };
    robot.velocity = freeRollVelocity(robot.velocity, command, config, surfaceDrag, surfaceAcceleration);
    let remaining = config.dt;
    let impacts = 0;
    while (remaining > EPS) {
      const hit = earliestHit(robot, obstacle, staticStones, arena, remaining);
      const duration = hit ? hit.time : remaining;
      advance(robot, duration);
      advance(obstacle, duration);
      remaining -= duration;
      if (!hit) break;
      if (++impacts > 16) throw new RangeError('The robot is trapped between simultaneous contacts');

      const other = hit.stone ?? (hit.kind === 'target' ? obstacle : null);
      const separation = other && sub(robot.position, other.position);
      const normal = other ? scale(separation, 1 / length(separation)) : hit.normal;
      const old = robot.velocity;
      const otherPre = other ? [...other.velocity] : [0, 0];
      const inverseMass = other?.mass == null ? 0 : 1 / other.mass;
      const closingSpeed = -dot(sub(old, otherPre), normal);
      if (closingSpeed <= EPS) continue;
      const simultaneous = hit.stone && staticStones.filter(stone =>
        length(sub(robot.position, stone.position)) <= robot.radius + stone.radius + 1e-7);
      const impulse = (1 + config.restitution) * closingSpeed / (1 / config.mass + inverseMass);
      if (simultaneous && simultaneous.length > 1) {
        const normals = simultaneous.map(stone => {
          const offset = sub(robot.position, stone.position);
          return scale(offset, 1 / length(offset));
        });
        robot.velocity = fixedContactVelocity(old, normals);
      } else {
        robot.velocity = add(old, scale(normal, impulse / config.mass));
      }
      if (inverseMass) other.velocity = sub(other.velocity, scale(normal, impulse * inverseMass));
      counts.set(hit.kind, (counts.get(hit.kind) ?? 0) + 1);
      events.push({
        kind: hit.kind, t: (tick + 1) * config.dt - remaining,
        position: [...robot.position], normal, preVelocity: [...old], postVelocity: [...robot.velocity],
        targetPreVelocity: otherPre, targetPostVelocity: other ? [...other.velocity] : [0, 0],
        closingSpeed, impulse: simultaneous && simultaneous.length > 1
          ? config.mass * length(sub(robot.velocity, old)) : impulse,
      });
    }
    tick++;
    if (tick % config.observeEvery === 0) observation = observe();
    return latest();
  }

  function latest() {
    return structuredClone(observation);
  }

  function snapshot() {
    return {
      t: tick * config.dt,
      robot: { ...robot, position: [...robot.position], velocity: [...robot.velocity] },
      target: obstacle && { ...obstacle, position: [...obstacle.position], velocity: [...obstacle.velocity] },
    };
  }

  return { config: Object.freeze(config), observe: latest, step, snapshot,
    contactCount: kind => counts.get(kind) ?? 0, events: () => structuredClone(events) };
}


return {createTwin,seed:{"version":1,"names":["root/@open","root/c0","root/c1","root/c2","root/c3","root/square","root/sum","root/lamp"],"depth":2,"inputs":{"open":[0,"flag"]},"outputs":{"flash":[7,"scalar"]},"steps":[[1,"half",[[4,1,"-1"]]],[2,"add",[[1,1,"0"],[-1,0,"0"]]],[3,"add",[[2,1,"0"],[-1,0,"0"]]],[5,"mul",[[1,0,"0"],[1,0,"0"]]],[4,"select",[[0,0,false],[-1,0,"0"],[3,1,"0"]]],[6,"add",[[5,0,"0"],[1,0,"0"]]],[7,"mul",[[6,0,"0"],[-1,0,"1/2"]]]]}};
})();

</script>
<script>
/* One signed packet. Only the environment knows the requested interval. */
globalThis.Franken = (() => {
  const {createTwin,seed} = globalThis.FrankenParts;
  const ops = {add:(a,b)=>a+b, mul:(a,b)=>a*b, half:a=>-a, select:(f,a,b)=>f?a:b};
  function value(v){
    if(typeof v!=='string') return v;
    const [a,b=1]=v.split('/');
    return a/b;
  }
  // Expand the compiler's relay instruction at each new site. Keep the gate,
  // seam and positive detector. Renumber their slots after each splice.
  function lower(body,exitSeam=false){
    const n=body.length;
    const indices=body.map((_,i)=>i);
    for(const [i,p] of body.entries()){
      const q=body[(i+1)%n];
      if(Math.abs(p.x-q.x)+Math.abs(p.y-q.y)!==1) throw Error('Open contact');
    }
    const byName = name=>seed.steps.find(([d])=>seed.names[d]==='root/'+name);
    const shift = s=>s>=4?s+n-4:s;
    const steps=['c0','c3','square','sum','lamp'].map(name=>{
      const [d,op,args]=byName(name);
      return [shift(d),op,args.map(([s,k,v])=>[name==='c3' && s===3?n-1:shift(s),k,value(v)])];
    });
    const [,op,args]=byName('c1');
    for(const i of indices.slice(1,-1)){
      steps.push([i+1,op,args.map(([s,k,v])=>[s===1?i:s,k,value(v)])]);
    }
    if(exitSeam){
      // Move the inversion from the incoming to the outgoing edge of
      // the readout site. Both still have exactly one tick of transport.
      const head=steps.find(([d])=>d===1),next=steps.find(([d])=>d===2);
      head[1]='add';head[2].push([-1,0,0]);
      next[1]='half';next[2].length=1;
    }
    return steps;
  }
  const cell=(id,x,y)=>({id,x,y,v:0});
  class Ring {
    constructor(){
      this.body=[cell('A',0,0),cell('B',1,0),cell('C',1,1),cell('D',0,1)];
      this.steps=lower(this.body);
      this.started=false;
      this.spare=[];
      this.serial=4;
    }
    advance(){
      const old=[false,...this.body.map(c=>c.v)], row=[false];
      for(const [dest,op,args] of this.steps){
        row[dest]=ops[op](...args.map(([s,k,v])=>s<0||(!this.started&&k)?v:k?old[s]:row[s]));
      }
      this.started=true;
      this.body.forEach((c,i)=>c.v=row[i+1]);
      return row[this.body.length+3]===1;
    }
    packet(){
      const i=this.body.findIndex(c=>c.v);
      if(i<0) return null;
      const {id,v}=this.body[i];
      return {id,v,i,phase:i+((this.exitSeam && i>0 ? v>0 : v<0)?this.body.length:0)};
    }
    // At the first step after a confirmed beat, prefer a route that
    // starts readout -> occupied cell. No clock, target phase or wait counter.
    fold(n,allowReverse=true,bend=false,orient=false){
      if(![4,6,8].includes(n)) throw Error('Unsupported body');
      const old=this.body, m=old.length, delta=Math.abs(n-m);
      const fresh=this.spare.flat().slice(0,delta);
      if(n>m) while(fresh.length<delta)
        fresh.push(cell(String.fromCharCode(65+this.serial++),-1,-1));
      const choices=[];
      // Each candidate folds a contiguous empty strip into or out of
      // the perimeter. No packet is copied.
      const k=old.findIndex(c=>c.v);
      // The forecast for this tick is committed. The next layout needs the
      // carrier one step past its detector. If the detector itself is occupied,
      // bind slot zero to its predecessor before choosing the empty strip.
      const routes=[bend && orient && k===0 ? [old.at(-1),...old.slice(0,-1)] : old];
      if(bend && k>1) routes.push([old[0],...old.slice(1,k+1).reverse(),...old.slice(k+1)]);
      for(const source of routes)for(let edge=1;edge<=Math.min(m,n);edge++){
        const path=source.slice();
        const parked=path.splice(edge,Math.max(0,m-n),...(n>m?fresh:[]));
        if(parked.some(c=>c.v)) continue;
        for(const flip of allowReverse?[false,true]:[false]){
          const route=flip?[path[0],...path.slice(1).reverse()]:path;
          for(const mirrored of [false,true]){
            const xy=route.map((_,i)=>{
              const j=mirrored?(n-i)%n:i;
              return j<n/2?[j,0]:[n-1-j,1];
            });
            const moved=route.filter((c,i)=>old.includes(c) &&
              (c.x!==xy[i][0]||c.y!==xy[i][1])).length;
            choices.push({route,parked,xy,edge,flip,mirrored,moved,bent:source!==old,
              cost:(route[1].v?0:100)+4*moved+Number(flip)+2*Number(source!==old)});
          }
        }
      }
      const best=choices.sort((a,b)=>a.cost-b.cost)[0];
      if(!best) return false;
      const pool=n>m?this.spare.flat().slice(delta):best.parked.concat(this.spare.flat());
      this.spare=[];
      for(let i=0;i<pool.length;i+=2)this.spare.push(pool.slice(i,i+2));
      this.body=best.route;
      this.body.forEach((c,i)=>{[c.x,c.y]=best.xy[i]});
      this.exitSeam=orient && this.body[1].v<0;
      this.steps=lower(this.body,this.exitSeam);
      this.join={edge:best.edge,flip:best.flip,moved:best.moved,bent:best.bent,
        path:this.body.map(c=>c.id).join(''),seam:this.exitSeam?
          this.body[0].id+'→'+this.body[1].id:this.body.at(-1).id+'→'+this.body[0].id};
      return true;
    }
    splice(n){
      // Push the right edge out by one grid square, or tuck it back.
      // Never retire a site carrying the packet.
      if(![4,6,8].includes(n)) throw Error('Unsupported body');
      const old=this.body.length;
      const keep=Math.min(n,old)/2;
      if(this.body.slice(keep,old-keep).some(c=>c.v)) return false;
      while(this.body.length>n){
        this.spare.push(this.body.splice(this.body.length/2-1,2));
      }
      while(this.body.length<n){
        const x=this.body.length/2;
        const pair=this.spare.pop() || [0,1].map(y=>cell(String.fromCharCode(65+this.serial++),x,y));
        this.body.splice(x,0,...pair);
      }
      this.steps=lower(this.body);
      return true;
    }
  }

  class Brain {
    constructor(mode='live'){
      this.mode=mode;
      this.ring=new Ring();
      this.t=-1; this.last=null; this.gap=null; this.repeat=0;
      this.error=false; this.plan=null; this.hold=0;
    }
    forecast(){
      this.t++;
      this.held=this.hold>0;
      if(this.held) this.hold--;
      this.pred=!this.held && this.ring.advance();
      this.edit=null;
      if(this.plan){
        const {target,at}=this.plan, from=this.ring.body.length, before=this.ring.packet();
        const geometric=['fold','forward','bend','orient','position'].includes(this.mode);
        const bend=['bend','position'].includes(this.mode);
        const orient=['orient','position'].includes(this.mode);
        if(geometric?this.ring.fold(target/2,this.mode!=='forward',bend,orient):this.ring.splice(target/2)){
          const inherited=this.ring.packet();
          if(this.mode==='reset'){
            this.ring.body.forEach((c,i)=>c.v=+(i===0));
          }
          // Keep the output already committed this tick. Lag the next
          // transport advances if the inherited packet is ahead of the beat.
          const phase=geometric?null:this.ring.packet()?.phase;
          if(!geometric && this.mode!=='raw' && this.mode!=='reset' && phase!=null)
            this.hold=(phase-(this.t-at)%target+target)%target;
          this.edit={at,from,to:target/2,before,inherited,after:this.ring.packet(),hold:this.hold};
          if(geometric)this.edit.join=this.ring.join;
          this.plan=null;
        }
      }
      return this.pred;
    }
    sense(beat){
      const surprise=beat!==this.pred;
      if(surprise && this.mode!=='muted') this.error=true;
      if(beat){
        if(this.last!==null){
          const gap=this.t-this.last;
          this.repeat=gap===this.gap?this.repeat+1:1;
          this.gap=gap;
          if(this.repeat>=2 && this.error && !this.plan && this.mode!=='fixed'
              && gap>=8 && gap<=16 && gap%4===0){
            if(gap!==this.ring.body.length*2 || (!this.pred && ['live','position'].includes(this.mode))){
              this.plan={target:gap,at:this.t};
            }
            this.error=false;
          }
        }
        this.last=this.t;
      }
      return surprise;
    }
  }

  class Lamp {
    constructor(){this.next=0;this.last=null;this.interval=8;this.auto=true;this.skip=false;}
    set(n,t){
      this.auto=false;this.interval=n;
      if(this.last!==null) this.next=Math.max(t+1,this.last+n);
    }
    sample(t){
      if(t!==this.next) return false;
      if(this.auto) this.interval=t>=24 && t<84?12:8;
      this.last=t;this.next=t+this.interval;
      const beat=!this.skip;
      this.skip=false;
      return beat;
    }
  }
  return {Ring,Brain,Lamp};
})();

</script>
<script>
'use strict';
(function(root){
  const words={here:'SSSS',stop:'SSLS',again:'SLMS',me:'MSMM'};
  const gap={S:250,M:600,L:1200};
  function example(word,jitter=0,rng){
    const t=[0];
    for(const c of word)t.push(t.at(-1)+Math.max(130,gap[c]+(jitter?rng.normal(0,jitter):0)));
    return t;
  }
  // Only training receives a label. The line knows no gap alphabet or codebook.
  // Each tick advances a 17-sample-wide pulse by one 10 ms site.
  const width=16, step=10;
  function ticks(ps){
    if(!Array.isArray(ps)||ps.some((p,i)=>!Number.isFinite(p)||(i&&p<=ps[i-1])))
      throw Error('Expected ordered knock times in milliseconds');
    return ps.map(t=>Math.round((t-ps[0])/step));
  }
  class Listener {
    constructor(size=5){
      this.size=size;
      this.sites=[];
      this.branches=new Map();
    }
    teach(label,ps){
      const ts=ticks(ps);
      if(ts.length!==this.size||ts.at(-1)>420) return false;
      // At the last knock, older impulses are further down the line.
      const ages=ts.map(t=>ts.at(-1)-t).reverse();
      const branch=this.branches.get(label) || {label,count:0,means:ages,contacts:[]};
      const means=ages.map((a,i)=>branch.means[i]+(a-branch.means[i])/(branch.count+1));
      const contacts=means.map(Math.round);
      // One impulse must never activate two contacts of the same word.
      if(contacts.some((x,i)=>i && x-contacts[i-1]<=width))return false;
      for(const x of branch.contacts)this.sites[x].delete(branch);
      while(this.sites.length<=contacts.at(-1))this.sites.push(new Set());
      Object.assign(branch,{count:branch.count+1,means,contacts});
      this.branches.set(label,branch);
      for(const x of contacts)this.sites[x].add(branch);
      return true;
    }
    // Test the possible fourth arrival times before querying their scores.
    // Inputs in ms, one isolated phrase. This is a retrospective read.
    probe(hard,times){
      if(hard.length!==this.size-2)return [];
      return times.map(t=>{
        if(hard.some(h=>Math.abs(h-t)<120))return null;
        const ps=[...hard,t].sort((a,b)=>a-b);
        const {answer}=this.hear(ps);
        return {t,ps,answer};
      });
    }
    hear(ps){
      const ts=ticks(ps), peaks=[], empty={answer:null,peaks};
      if(!this.sites.length||ts.length<this.size-1||ts.length>this.size)return empty;
      // Sparse transport: visit each occupied site only when a pulse front
      // reaches it. Coincidences can still form after the last knock.
      const expiry=new Int32Array(this.sites.length).fill(-1);
      const counts=new Map(), seen=new Set(), retire=[];
      let head=0;
      for(let t=0;t<=ts.at(-1)+this.sites.length;t++){
        while(head<retire.length && retire[head][0]<t){
          const [end,x]=retire[head++];
          if(expiry[x]===end)for(const b of this.sites[x])counts.set(b,counts.get(b)-1);
        }
        for(const start of ts){
          const x=t-start, site=this.sites[x];
          if(!site?.size)continue;
          if(expiry[x]<t)for(const b of site)counts.set(b,(counts.get(b)||0)+1);
          expiry[x]=t+width;
          retire.push([t+width,x]);
        }
        if(t>=ts.at(-1))for(const [b,n] of counts){
          if(n===ts.length && !seen.has(b)){
            peaks.push({label:b.label,lag:(t-ts.at(-1))*step});
            seen.add(b);
          }
        }
      }
      return {answer:peaks.length===1?peaks[0].label:null,peaks};
    }
  }
  // Exact grid only. Two distinct k-of-(k+1) shapes must overlap
  // in k-1 places. Try every shared anchor, then check all sightings.
  function assemble(fragments){
    const rows=fragments.map(ticks), a=rows[0];
    if(!a?.length||rows.some(r=>r.length!==a.length||new Set(r).size!==r.length))return [];
    const b=rows.find(r=>r.some((t,i)=>t!==a[i]));
    if(!b)return []; // repeated copies alone cannot locate a missing endpoint
    const candidates=new Map();
    for(const x of a)for(const y of b){
      const union=[...new Set([...a,...b.map(t=>t+x-y)])].sort((u,v)=>u-v);
      if(union.length!==a.length+1)continue;
      const sites=union.map(t=>t-union[0]);
      if(rows.every(r=>sites.some(s=>r.every(t=>sites.includes(s+t)))))
        candidates.set(sites.join(),sites.map(t=>t*step));
    }
    return [...candidates.values()];
  }
  function strongest(mask,p,mode='guided'){
    const peaks=[];
    for(let i=1;i<mask.length-1;i++){
      const q=mask[i];
      if(!q||p[i]>.5||p[i]<=p[i-1]||p[i]<p[i+1])continue;
      if(mode==='guided'&&!q.answer)continue;
      peaks.push({...q,score:p[i]});
    }
    return peaks.sort((a,b)=>b.score-a.score)[0]??null;
  }
  const api={words,gap,example,Listener,ticks,width,step,assemble,strongest};
  if(typeof module!=='undefined') module.exports=api;
  else root.Knocks=api;
})(globalThis);

</script>
<script>
// BOLT tap ear (sphero/tapear.py): the stationary accelerometer twin and the frozen field ear, for the browser.
// The twin here draws its own random worlds with the same recipe as Python; the ear's forward pass is replayed
// against Python by sphero/check-tapear.cjs. Nothing here drives a motor.
(function (root) {
  'use strict';
  const CLASSES = ['quiet', 'single', 'quick', 'spaced', 'step', 'hum'];
  const GOAL = {quiet: 'listen', single: 'listen', quick: 'follow', spaced: 'stop', step: 'listen', hum: 'listen'};
  const EASY = {dt: .02, noise: .002, jitter: 0, drop: 0, drift: 0, tilt: 3, amp_lo: .3, amp_hi: 1.2, rock_tau: .08, rock: .03};
  const HARD = {dt: .10, noise: .004, jitter: .25, drop: .06, drift: .004, tilt: 25, amp_lo: .12, amp_hi: .6, rock_tau: .35, rock: .35};
  const DURATION = 4.2, GRID = .001, REFRACTORY = .12;

  function rng(seed) {
    let a = seed >>> 0;
    const next = () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ t >>> 15, t | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    const r = {uniform: (lo = 0, hi = 1) => lo + (hi - lo) * next(),
      normal: (m = 0, s = 1) => m + s * Math.sqrt(-2 * Math.log(next() + 1e-12)) * Math.cos(2 * Math.PI * next())};
    return r;
  }
  const norm = v => Math.hypot(...v), unit = v => { const n = norm(v); return v.map(x => x / n); };

  function params(d, R) {
    const p = {};
    for (const k in EASY) p[k] = EASY[k] + d * (HARD[k] - EASY[k]);
    for (const k of ['noise', 'drift', 'tilt', 'amp_lo', 'amp_hi', 'rock_tau', 'rock']) p[k] *= Math.exp(R.normal(0, .1));
    p.dt *= Math.exp(R.uniform(-.05, .05));
    return p;
  }
  function rotation(R, tiltDeg) {
    const yaw = R.uniform(0, 2 * Math.PI), a = R.uniform(0, tiltDeg) * Math.PI / 180, ax = R.uniform(0, 2 * Math.PI);
    const k = [Math.cos(ax), Math.sin(ax), 0], s = Math.sin(a), c = 1 - Math.cos(a);
    const K = [[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]];
    const mul = (A, B) => A.map((row, i) => B[0].map((_, j) => row.reduce((acc, _, m) => acc + A[i][m] * B[m][j], 0)));
    const KK = mul(K, K);
    const Rm = [0, 1, 2].map(i => [0, 1, 2].map(j => (i === j ? 1 : 0) + s * K[i][j] + c * KK[i][j]));
    const Z = [[Math.cos(yaw), -Math.sin(yaw), 0], [Math.sin(yaw), Math.cos(yaw), 0], [0, 0, 1]];
    return mul(Rm, Z);
  }

  // One stationary recording in g, sensor frame, host times in seconds.
  function record(kind, d, seed, bench = null, onsets = null, gains = null) {
    const R = rng(seed), p = params(d, R), n = Math.round(DURATION / GRID);
    const world = Array.from({length: n}, () => [0, 0, 1]);
    const taps = [];
    if (onsets !== null) {
      if (kind !== 'phrase' || !Array.isArray(onsets) ||
          onsets.some((t,i) => !Number.isFinite(t) || t < 1 || t >= DURATION || (i && t <= onsets[i-1])))
        throw RangeError('Expected ordered phrase onsets after quiet calibration');
      taps.push(...onsets);
    }
    if (kind === 'single') taps.push(R.uniform(1.3, 2.6));
    if (kind === 'quick') { taps.push(R.uniform(1.3, 2.0)); taps.push(taps[0] + R.uniform(.22, .40)); }
    if (kind === 'spaced') { taps.push(R.uniform(1.3, 1.9)); taps.push(taps[0] + R.uniform(.72, 1.0)); }
    // Scale impacts after drawing their parameters so paired omissions keep
    // the same orientation, noise, sample times and other impacts.
    if(gains && (kind!=='phrase'||gains.length!==taps.length||
        gains.some(v=>!Number.isFinite(v)||v<0)))throw RangeError('Expected one gain per impact');
    const base = Math.exp(R.uniform(Math.log(p.amp_lo), Math.log(p.amp_hi)));
    taps.forEach((T, i) => {
      const A = base * (i ? Math.exp(R.uniform(Math.log(.6), Math.log(1.6))) : 1) * (gains?.[i]??1);
      const ring = unit([.3 * R.normal(), .3 * R.normal(), 1 + .3 * R.normal()]);
      const fr = R.uniform(25, 60), tr = R.uniform(.008, .03);
      const ang = R.uniform(0, 2 * Math.PI), rock = [Math.cos(ang), Math.sin(ang), 0];
      const fk = R.uniform(2.5, 6), tk = p.rock_tau * Math.exp(R.normal(0, .15)), Ak = A * p.rock * R.uniform(.5, 1.5);
      for (let i0 = Math.ceil(T / GRID); i0 < n; i0++) {
        const s = i0 * GRID - T, er = A * Math.exp(-s / tr) * Math.sin(2 * Math.PI * fr * s), ek = Ak * Math.exp(-s / tk) * Math.sin(2 * Math.PI * fk * s);
        for (let j = 0; j < 3; j++) world[i0][j] += bench
          ? bench.motion(j, s, A, er, ek)
          : er * ring[j] + ek * rock[j];
      }
    });
    if (kind === 'step') {
      const T = R.uniform(1.3, 2.4), dur = R.uniform(.2, .6), ang = R.uniform(2, 8) * Math.PI / 180, az = R.uniform(0, 2 * Math.PI);
      for (let i = 0; i < n; i++) {
        let x = Math.min(1, Math.max(0, (i * GRID - T) / dur)); x = x * x * (3 - 2 * x);
        world[i][0] += Math.sin(ang) * Math.cos(az) * x; world[i][1] += Math.sin(ang) * Math.sin(az) * x; world[i][2] -= (1 - Math.cos(ang)) * x;
      }
    }
    if (kind === 'hum') {
      const T = R.uniform(1.4, 2.0), dur = R.uniform(1.5, 2.2), f = R.uniform(8, 12), A = R.uniform(3, 8) * p.noise;
      const dir = unit([R.normal(), R.normal(), R.normal()]);
      for (let i = 0; i < n; i++) {
        const t = i * GRID, env = Math.min(1, Math.max(0, Math.min(t - T, T + dur - t) / .1)), v = A * env * Math.sin(2 * Math.PI * f * t);
        for (let j = 0; j < 3; j++) world[i][j] += v * dir[j];
      }
    }
    const M = rotation(R, p.tilt);
    if (bench) {
      // Fixed level sensor. Draw rotation first to preserve matched noise.
      M.splice(0, 3, [1,0,0], [0,1,0], [0,0,1]);
      p.dt = bench.interval;
    }
    const tau = p.dt / 3, alpha = GRID / (tau + GRID);
    const y = [0, 1, 2].map(j => world[0].reduce((acc, w, m) => acc + w * M[m][j], 0));
    const filt = new Array(n);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < 3; j++) y[j] += alpha * (world[i][0] * M[0][j] + world[i][1] * M[1][j] + world[i][2] * M[2][j] - y[j]);
      filt[i] = y.slice();
    }
    const slope = [0, 1, 2].map(() => R.normal(0, p.drift) / DURATION), swayA = p.drift * R.uniform(.3, 1), swayF = R.uniform(.3, 1);
    const swayP = [0, 1, 2].map(() => R.uniform(0, 6.3));
    const rows = []; let last = -Infinity, k = 0;
    for (let tt = R.uniform(0, p.dt); tt < DURATION; tt += p.dt, k++) {
      const a = filt[Math.min(Math.floor(tt / GRID), n - 1)].map((v, j) => v + slope[j] * tt + swayA * Math.sin(2 * Math.PI * swayF * tt + swayP[j]) + R.normal(0, p.noise));
      let host = tt + Math.abs(R.normal(0, p.jitter * p.dt)); host = Math.max(host, last + .1 * p.dt); last = host;
      if (k >= 3 && R.uniform() < p.drop) continue;
      rows.push({t: host, true_t: tt, x: a[0], y: a[1], z: a[2]});
    }
    return {kind, goal: GOAL[kind], d, params: p, taps:gains?taps.filter((_,i)=>gains[i]>0):taps, rows};
  }

  const median = xs => { const s = xs.slice().sort((a, b) => a - b); return s.length % 2 ? s[(s.length - 1) / 2] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
  // Deviation from the quiet-second median in units of the ball's own quiet noise (as numpy median).
  function ownUnits(rows) {
    const t0 = rows[0].t, quiet = rows.filter(r => r.t - t0 < 1);
    const m = ['x', 'y', 'z'].map(k => median(quiet.map(r => r[k])));
    const dev = rows.map(r => [r.x - m[0], r.y - m[1], r.z - m[2]]);
    const s = Math.max(1e-4, median(dev.slice(0, quiet.length).map(norm)));
    const dt = rows.map((r, i) => i ? r.t - rows[i - 1].t : rows[1].t - rows[0].t);
    return {x: dev.map(v => v.map(c => c / s)), dt, unit: s, quietCount: quiet.length};
  }

  function sphere(n, seed, jitter = .05) {
    const R = rng(seed), q = [], v = [];
    // random rotation from three normal vectors (Gram-Schmidt)
    for (let i = 0; i < 3; i++) {
      let w = [R.normal(), R.normal(), R.normal()];
      for (const u of q) { const d = w[0] * u[0] + w[1] * u[1] + w[2] * u[2]; w = w.map((c, j) => c - d * u[j]); }
      q.push(unit(w));
    }
    for (let i = 0; i < n; i++) {
      const z = 1 - 2 * (i + .5) / n, r = Math.sqrt(1 - z * z), ph = Math.PI * (1 + Math.sqrt(5)) * (i + .5);
      const p = [r * Math.cos(ph), r * Math.sin(ph), z];
      let w = [0, 1, 2].map(j => p[0] * q[0][j] + p[1] * q[1][j] + p[2] * q[2][j]);
      if (n !== 16) w = w.map(c => c + R.normal(0, jitter));
      v.push(unit(w));
    }
    return v;
  }

  // Frozen field ear: one GRU rule per direction, neighbours averaged, readout averaged. Returns p(tap just arrived) per sample.
  function stream(W, dirs) {
    const H = W.H, N = dirs.length, I = W.wih[0].length;   // I > 3 + H: an ear schooled with the efference copy
    const K = dirs.map(a => { const row = dirs.map(b => Math.exp((a[0] * b[0] + a[1] * b[1] + a[2] * b[2] - 1) / .3)); const s = row.reduce((p, c) => p + c, 0); return row.map(c => c / s); });
    let h = Array.from({length: N}, () => new Float64Array(H));
    const sig = v => 1 / (1 + Math.exp(-v));
    return (sample, interval, observe, cmd = 0) => {
      const next = [];
      let read = 0;
      for (let i = 0; i < N; i++) {
        const inp = new Float64Array(I);
        const u = Math.asinh((sample[0] * dirs[i][0] + sample[1] * dirs[i][1] + sample[2] * dirs[i][2]) / 2);
        inp[0] = u; inp[1] = Math.abs(u); inp[2] = interval / .1;
        if (I > 3 + H && W.arm !== 'nocopy') { inp[3 + H] = cmd * dirs[i][0]; inp[4 + H] = cmd; }   // the command as an arrow along the nose (sensor x); a control ear schooled without it never gets it
        if (I > 5 + H) { inp[5 + H] = dirs[i][0]; inp[6 + H] = Math.abs(dirs[i][0]); }   // where the point sits: its nose component
        for (let j = 0; j < N; j++) { const w = K[i][j]; if (w > 1e-12) for (let c = 0; c < H; c++) inp[3 + c] += w * h[j][c]; }
        const gi = new Float64Array(3 * H), gh = new Float64Array(3 * H);
        for (let r = 0; r < 3 * H; r++) {
          let a = W.bih[r], b = W.bhh[r];
          const wi = W.wih[r], wh = W.whh[r];
          for (let c = 0; c < I; c++) a += wi[c] * inp[c];
          for (let c = 0; c < H; c++) b += wh[c] * h[i][c];
          gi[r] = a; gh[r] = b;
        }
        const hn = new Float64Array(H);
        for (let c = 0; c < H; c++) {
          const rg = sig(gi[c] + gh[c]), zg = sig(gi[H + c] + gh[H + c]), ng = Math.tanh(gi[2 * H + c] + rg * gh[2 * H + c]);
          hn[c] = (1 - zg) * ng + zg * h[i][c];
          read += W.wout[c] * hn[c] / N;
        }
        next.push(hn);
      }
      h = next;
      if (observe) observe(h);
      return sig(read + W.bout);
    };
  }

  function hear(W, x, dt, dirs, observe = null) {
    const step = stream(W, dirs);
    return x.map((row,k) => step(row, dt[k], observe && (h => observe(k,h))));
  }

  function pulses(times, p, thr = .5) {
    const out = []; let last = -1e9, above = false;
    times.forEach((t, k) => { if (p[k] > thr && !above && t - last >= REFRACTORY) { out.push(t); last = t; } above = p[k] > thr; });
    return out;
  }
  function rhythm(ps) {
    let goal = 'listen', prev = null;
    for (const p of ps) {
      const gap = prev === null ? Infinity : p - prev;
      const cmd = gap >= .18 - 1e-9 && gap <= .46 + 1e-9 ? 'follow' : gap >= .65 - 1e-9 && gap <= 1.1 + 1e-9 ? 'stop' : null;
      if (cmd) { goal = cmd; prev = null; } else prev = p;
    }
    return goal;
  }
  function listen(W, rows, points = 16, seed = 716) {
    const {x, dt, unit} = ownUnits(rows);
    const p = hear(W, x, dt, sphere(points, seed));
    const ps = pulses(rows.map(r => r.t), p);
    return {p, pulses: ps, goal: rhythm(ps), unit, magnitude: x.map(norm)};
  }

  const api = {CLASSES, GOAL, EASY, HARD, REFRACTORY, params, rotation, record, ownUnits, sphere, stream, hear, pulses, rhythm, listen, rng};
  if (typeof module !== 'undefined') module.exports = api; else root.TapEar = api;
})(globalThis);

</script>
<script>
// Frozen BOLT tap ears from sphero/tapear.py (generated by `python sphero/tapear.py export`).
globalThis.TapEarWeights = {"hard":{"arm":"hard","seed":11,"steps":5000,"H":12,"wih":[[-1.4043751955032349,-0.9110086560249329,-0.11656077206134796,-0.07506420463323593,0.15012140572071075,0.24769827723503113,-0.011569716967642307,-0.3093775808811188,-0.10429660975933075,0.06183001026511192,-0.00357398041523993,-0.40239840745925903,-0.8972446918487549,0.19708631932735443,0.023357953876256943],[-0.04916277155280113,-0.046260494738817215,0.24377067387104034,0.16617077589035034,0.21845577657222748,0.2976803183555603,0.0977858155965805,0.07329639047384262,-0.015201837755739689,0.09614519029855728,-0.0705505758523941,0.07558731734752655,-0.06003741919994354,-0.29128921031951904,0.011786832474172115],[0.33366718888282776,0.06664424389600754,0.09017469733953476,0.0013707700418308377,0.31933915615081787,-0.14909465610980988,0.2547358274459839,-0.32587310671806335,-0.1405123472213745,-0.11429127305746078,-0.03247789293527603,0.3535844683647156,-0.0004885673988610506,-0.15751881897449493,-0.2523134648799896],[0.10241074860095978,0.19395498931407928,-0.015574251301586628,0.1094290018081665,-0.09083212167024612,0.080208420753479,0.10908134281635284,-0.17435340583324432,-0.17238949239253998,-0.1335601657629013,0.31872954964637756,-0.1088915765285492,0.019953317940235138,0.2312905490398407,-0.09481381624937057],[-0.6607087254524231,0.3934367299079895,0.08392790704965591,-0.17802424728870392,0.16082243621349335,0.21118706464767456,-0.237766832113266,0.11751341819763184,-0.09355947375297546,0.2613258361816406,0.6938287615776062,-0.3275156617164612,-0.046705104410648346,0.7026434540748596,-0.015191800892353058],[0.25842663645744324,0.18206189572811127,0.2030559629201889,0.31191033124923706,0.38862988352775574,0.0027744253166019917,-0.33250677585601807,-0.33378419280052185,-0.27471181750297546,0.05952893942594528,0.4410445988178253,0.23462291061878204,-0.05023026466369629,-0.2572120726108551,-0.09383915364742279],[-0.10357815027236938,0.46722593903541565,0.2859843969345093,0.2231052964925766,0.3557704985141754,0.4599834084510803,0.11645792424678802,-0.3192398250102997,0.012074627913534641,0.12556971609592438,0.2743569016456604,0.09246832132339478,0.3027361333370209,0.04829033836722374,-0.33856096863746643],[-0.8474958539009094,-0.3438691198825836,-0.36647629737854004,0.5495590567588806,-0.2538747489452362,-0.39040130376815796,0.11870668828487396,0.016301706433296204,0.43674492835998535,-0.11664298176765442,0.12966293096542358,0.3328647017478943,-0.6096326112747192,-1.5438392162322998,0.17632411420345306],[-1.1418194770812988,0.14259833097457886,0.6987330913543701,0.17074953019618988,-0.05692622810602188,-0.08779250085353851,0.2973760962486267,-0.1411648988723755,0.06542866677045822,-0.12504243850708008,0.7390402555465698,0.38771581649780273,-0.3597618341445923,0.04945638030767441,0.1434590220451355],[-0.14736565947532654,0.04088598117232323,0.19903700053691864,0.4496886134147644,-0.2525940537452698,-0.021956324577331543,0.26757800579071045,0.3805810213088989,0.040856972336769104,-0.15681280195713043,-0.3992214500904083,0.20195476710796356,0.9799259901046753,0.08814521878957748,-0.1203170046210289],[-0.10401230305433273,2.1425719261169434,0.29829952120780945,-0.17429816722869873,-0.322478324174881,-0.2941417694091797,0.31180134415626526,0.26662731170654297,0.16565640270709991,0.02552945353090763,0.16316412389278412,-0.3074667751789093,0.37944507598876953,0.2498522251844406,0.13591326773166656],[0.21502558887004852,-0.02261144109070301,0.04270008206367493,-0.18722271919250488,0.3506300747394562,0.024518664926290512,-0.17651435732841492,-0.5482081174850464,-0.10671643167734146,-0.4410603642463684,0.3625463545322418,0.3814524710178375,-0.2527264654636383,-0.16110706329345703,-0.10574425756931305],[0.5108274817466736,-0.652668833732605,-1.1257476806640625,0.02969508245587349,-0.15898288786411285,-0.20497843623161316,0.08052988350391388,0.11566184461116791,0.17222705483436584,0.11844867467880249,-1.0864644050598145,0.7032512426376343,0.29733651876449585,-1.1295511722564697,0.11980179697275162],[-0.012006781063973904,-0.4195978343486786,-0.59330153465271,-0.25072962045669556,-0.3448677062988281,-0.18601150810718536,0.03694826364517212,0.4307803511619568,0.20052023231983185,0.1618666797876358,-0.06284079700708389,-0.07567356526851654,-0.1547423005104065,-0.23588092625141144,0.2783292531967163],[-0.04813036695122719,-0.7060475945472717,-1.001181721687317,-0.00041463476372882724,-0.013183725997805595,-0.3924187421798706,0.5016323328018188,0.4760602116584778,0.30210888385772705,0.44135627150535583,-0.4353522062301636,0.017656518146395683,-0.13240379095077515,-0.5048350095748901,0.49627169966697693],[-0.2660505175590515,-0.6972721815109253,-0.37245821952819824,-0.28457966446876526,-0.1574050635099411,-0.29386061429977417,0.43796005845069885,0.34292882680892944,0.28645607829093933,0.05496572330594063,-0.07867824286222458,-0.305293470621109,-0.09441929310560226,-0.47532179951667786,0.23042207956314087],[0.19358518719673157,-0.49543970823287964,-1.1045650243759155,-0.3129662573337555,-0.3447791635990143,-0.3900708556175232,0.2712269723415375,0.3217167258262634,0.16906049847602844,0.1609346717596054,-0.47362858057022095,-0.17812316119670868,-0.10561449080705643,-0.11950240284204483,0.514580488204956],[-0.34304526448249817,-0.6359151005744934,-0.8066338896751404,-0.11346662789583206,-0.1943589746952057,-0.4009239077568054,0.39402028918266296,0.26185765862464905,0.4111948609352112,0.20073190331459045,-0.6094135046005249,0.08769659698009491,-0.07106174528598785,-0.3427388370037079,0.3803800344467163],[-0.25271114706993103,-0.6616705656051636,-0.43588489294052124,0.03040301613509655,-0.09015361964702606,0.30646559596061707,-0.2878228724002838,-0.5984212160110474,-0.0254672821611166,0.027512840926647186,-0.44899559020996094,-0.19226360321044922,0.5341225862503052,-0.04863370582461357,0.0618993416428566],[0.8347281813621521,-1.7218685150146484,-0.5814841985702515,-0.7708225250244141,-0.03712303563952446,0.10300485044717789,-0.40504905581474304,-0.1034325584769249,0.10597017407417297,0.23576046526432037,0.49061349034309387,-1.0680454969406128,0.5169074535369873,0.011017633602023125,-0.04186340793967247],[1.628713846206665,-1.2867431640625,0.19430984556674957,0.2513697147369385,0.11345994472503662,0.1780879944562912,-0.06513211876153946,-0.2743295133113861,0.21113839745521545,-0.1969068944454193,0.25792229175567627,2.2057785987854004,0.9283339977264404,-0.24993057548999786,0.001199027057737112],[-0.6136758923530579,-0.5041574239730835,-0.4123081862926483,0.06040928140282631,0.05842997133731842,-0.17036481201648712,-0.2820279598236084,-0.05313156545162201,-0.3352711498737335,-0.23942454159259796,0.3199011981487274,0.7832303047180176,-0.24924984574317932,0.3899022936820984,-0.12352102994918823],[1.3591336011886597,-2.0683507919311523,-0.8366182446479797,-0.16524340212345123,-0.002676677657291293,0.25186702609062195,-0.3148384392261505,-0.3452475965023041,-0.16448768973350525,0.098902627825737,-0.7810704112052917,1.0458438396453857,0.3430576026439667,0.11945372819900513,-0.29384613037109375],[-0.08578196167945862,-0.9180252552032471,-0.820393443107605,-0.306521475315094,-0.09565335512161255,-0.17043210566043854,0.055129244923591614,0.2683928906917572,0.24066884815692902,0.12497086822986603,-0.3096698522567749,-0.018547091633081436,-0.4349426031112671,-0.18601660430431366,0.19027286767959595],[-1.437270164489746,0.08324383199214935,0.14673468470573425,-0.1944977045059204,-0.07109824568033218,-0.2912331521511078,0.21786516904830933,0.5126089453697205,0.16824392974376678,0.34966588020324707,0.15271194279193878,-0.16512002050876617,-1.046607494354248,-0.20994986593723297,-0.046646732836961746],[0.027238408103585243,0.14831054210662842,0.29572567343711853,-0.07945585995912552,0.18197183310985565,0.21267257630825043,-0.1849747747182846,-0.20676276087760925,-0.22442491352558136,-0.25839459896087646,0.24775126576423645,0.2232600450515747,-0.11730087548494339,-0.29657578468322754,0.1663946509361267],[-0.005716417916119099,0.4783993363380432,-0.08428797125816345,0.14118820428848267,0.045274026691913605,0.001088861026801169,-0.20612865686416626,0.10688625276088715,-0.23845811188220978,-0.06199008971452713,0.180097758769989,-0.16738969087600708,-0.25215598940849304,0.007662716321647167,-0.2896786630153656],[-0.16633622348308563,-0.14193859696388245,-0.04898037016391754,0.0018523988546803594,-0.22896519303321838,-0.06663826107978821,-0.15838778018951416,-0.12262626737356186,0.15766048431396484,0.34127843379974365,-0.03359070047736168,-0.07875581085681915,0.1212736964225769,-0.2195461094379425,0.08351842314004898],[0.1532769501209259,-0.5835083723068237,0.040304090827703476,0.3534245789051056,-0.17480118572711945,0.31426888704299927,0.05446019768714905,-0.03582591563463211,0.06142982468008995,0.6497825384140015,-0.6149006485939026,0.1289777010679245,0.0867568701505661,-0.18886354565620422,-0.013174200430512428],[-0.42873427271842957,-0.06667479127645493,-0.4131256937980652,-0.27804434299468994,-0.1993863880634308,-0.07005155831575394,0.12255439162254333,0.07827173918485641,0.011159601621329784,0.3997623026371002,0.05712495744228363,-0.14459358155727386,-0.19212228059768677,0.048262860625982285,0.2581730782985687],[-0.22440925240516663,-0.05852634459733963,0.07138469070196152,-0.5613321661949158,-0.19700458645820618,-0.10551077127456665,-0.18264278769493103,0.17264968156814575,-0.18588294088840485,0.13483652472496033,-0.22676502168178558,0.26238179206848145,0.13855938613414764,0.7423875331878662,-0.02104067988693714],[0.3190886974334717,-1.0644941329956055,-0.010084453038871288,-0.4857221841812134,0.07326892763376236,0.07845523208379745,-0.12500344216823578,-0.47884511947631836,-0.10650061070919037,0.06661956757307053,0.3438454270362854,-0.05709904804825783,-0.9931074380874634,-0.437533974647522,-0.29928189516067505],[-1.6757235527038574,0.38162845373153687,0.06180228292942047,-0.6758742928504944,0.10542942583560944,-0.2666604518890381,-0.0609586164355278,-0.06959932297468185,0.2908899486064911,0.44575226306915283,-0.646472692489624,0.014089046977460384,0.25300079584121704,0.6043264269828796,0.14068908989429474],[-1.0816975831985474,0.02235480025410652,0.06469877809286118,0.027193592861294746,0.031283844262361526,0.027630165219306946,-0.24884329736232758,-0.06859248131513596,-0.24113105237483978,-0.20768000185489655,-0.10665211081504822,-0.10279164463281631,0.7958945035934448,-0.18657110631465912,0.012057846412062645],[0.02339937351644039,-1.2229219675064087,0.3817531168460846,-0.11058402806520462,0.4169926941394806,0.4606550633907318,-0.30796074867248535,-0.40806904435157776,-0.4568486511707306,-0.43116164207458496,0.6551125049591064,-0.26681989431381226,-0.6023498773574829,-0.00830034725368023,-0.6396068334579468],[-0.45668232440948486,0.11074870824813843,-0.4499690532684326,-0.3291378915309906,-0.32597246766090393,-0.047822240740060806,0.10568241775035858,0.41703489422798157,-0.022119348868727684,0.08891483396291733,-0.23882359266281128,0.03390152007341385,0.021358059719204903,0.30253833532333374,0.2848276197910309]],"whh":[[0.045857589691877365,-0.17418180406093597,0.17848296463489532,-0.032768357545137405,-0.156692236661911,-0.42267119884490967,-0.136213481426239,-0.19863076508045197,-0.7500749230384827,-0.5774203538894653,0.6151800751686096,0.0428336039185524],[-0.06678494065999985,0.04744996502995491,0.2886059582233429,-0.21943369507789612,-0.3066245913505554,-0.18660961091518402,0.05783131718635559,0.04614375904202461,0.2317401021718979,-0.018427515402436256,-0.03512594848871231,-0.046893440186977386],[0.06152816116809845,0.3571082353591919,0.11185896396636963,-0.094968780875206,-0.09754334390163422,0.18211542069911957,-0.18948042392730713,-0.11852800101041794,0.41971156001091003,0.08222129195928574,0.00010304877650924027,-0.18301215767860413],[0.03407711163163185,0.0007104431861080229,0.34544047713279724,-0.10999607294797897,-0.3242025077342987,0.005505817010998726,0.0757756307721138,0.07317059487104416,0.16016094386577606,-0.10635358095169067,0.19754748046398163,-0.32807689905166626],[-0.23277400434017181,-0.17445503175258636,-0.20829036831855774,0.09339142590761185,0.12009337544441223,0.037659116089344025,0.29656070470809937,0.7647342085838318,-0.545216977596283,-0.0005732119316235185,1.1823575496673584,-0.0485551655292511],[-0.01699846237897873,0.4121846854686737,-0.012735607102513313,0.09557417780160904,-0.058821242302656174,-0.18759234249591827,-0.3951503336429596,0.10506881028413773,0.15820245444774628,0.17016100883483887,-0.01443539559841156,-0.2030169516801834],[0.5132532119750977,0.3784931004047394,0.22899582982063293,0.07224529981613159,-0.1740354299545288,-0.05659554526209831,-0.18165603280067444,0.200857475399971,0.03558768704533577,0.23237255215644836,0.2916359305381775,-0.4002515375614166],[1.1790052652359009,-0.4527832567691803,0.010515663772821426,-0.023711448535323143,0.1501961648464203,0.080516017973423,0.13261114060878754,-0.33903124928474426,0.09210507571697235,-0.46016228199005127,-1.6351361274719238,0.2765340805053711],[0.46608537435531616,0.15625040233135223,0.07792380452156067,0.4257143437862396,0.2152978628873825,0.25156065821647644,-0.4585542678833008,0.7288283705711365,0.05456383153796196,-0.06243424490094185,0.16175135970115662,-0.16269893944263458],[0.771475076675415,-0.19477692246437073,0.08796242624521255,-0.12856636941432953,-0.12001673877239227,0.1890636831521988,-0.22202229499816895,-0.5783882141113281,0.5834147930145264,1.037333607673645,-0.21960137784481049,-0.26100677251815796],[-0.3088255226612091,-0.1181580051779747,-0.36863601207733154,-0.05957423523068428,0.011350257322192192,0.06611199676990509,-0.1886669397354126,-0.24558638036251068,-0.2932387888431549,0.1912001520395279,-0.18904031813144684,0.41641876101493835],[-0.15756653249263763,0.13740988075733185,0.3584648072719574,-0.27488574385643005,-0.33912399411201477,-0.10350281000137329,-0.23394343256950378,0.05396626517176628,0.3849563002586365,-0.19036948680877686,0.02836661972105503,0.09668119251728058],[-0.1284949779510498,-0.3428136110305786,-0.3175230920314789,0.107353575527668,0.3554443120956421,0.21055163443088531,0.16989074647426605,-0.6886179447174072,0.7411122918128967,0.38332995772361755,-0.8837916254997253,0.384487509727478],[-0.02376668155193329,-0.1953027993440628,0.08332256227731705,0.027218954637646675,0.34048089385032654,-0.06213550269603729,0.19615551829338074,-0.09310368448495865,-0.2806437313556671,-0.024937355890870094,0.19866742193698883,-0.02927810698747635],[-0.4919929504394531,-0.2578185796737671,-0.30313125252723694,-0.015433315187692642,0.4206865727901459,0.26476436853408813,0.3513513505458832,-0.290637731552124,-0.16736826300621033,0.19441740214824677,-0.3867250978946686,-0.024889662861824036],[-0.2183346152305603,-0.06177287548780441,0.020180094987154007,0.40929606556892395,0.1951448917388916,0.1204645186662674,0.22287780046463013,-0.36698734760284424,-0.08158711344003677,-0.12119106203317642,-0.41263288259506226,0.32011380791664124],[-0.45423057675361633,-0.150445356965065,-0.15783853828907013,0.3701140284538269,0.4620068371295929,0.12981979548931122,0.4494311213493347,-0.176436647772789,-0.15094712376594543,0.03542283549904823,-0.35021764039993286,0.42993590235710144],[-0.2828460931777954,-0.06259407103061676,-0.38929763436317444,0.15978500247001648,0.33561137318611145,0.02369464747607708,0.06046431139111519,-0.08351533114910126,-0.3626686632633209,-0.0199815034866333,-0.4652039110660553,0.42762452363967896],[-0.27205586433410645,0.3092549443244934,0.29666826128959656,-0.6514075994491577,-0.13617444038391113,0.062084514647722244,-0.13527356088161469,-0.5909379720687866,-0.6548857092857361,0.1865440309047699,0.005973079241812229,-0.17454800009727478],[-0.9490878582000732,-0.02532392181456089,-0.0640682503581047,-0.24976949393749237,-0.08281393349170685,-0.2224677950143814,-0.24737772345542908,-0.1468859314918518,-0.6674206852912903,0.20007286965847015,-1.1462578773498535,-0.35172176361083984],[0.712015688419342,-0.1999402493238449,0.08516938984394073,-0.07947776466608047,0.10987390577793121,0.14099442958831787,-0.2602485716342926,-0.054800648242235184,2.153522253036499,0.5032367706298828,-0.4186173975467682,-0.33500850200653076],[0.18076780438423157,-0.09932859241962433,0.015917574986815453,-0.05647459998726845,-0.12598741054534912,0.15822750329971313,-0.1320514678955078,0.5100712776184082,0.963988721370697,-0.02942722849547863,0.35361790657043457,-0.3057883381843567],[-0.639826774597168,0.09075362980365753,-0.07783477008342743,-0.3243311643600464,-0.49123647809028625,-0.08367733657360077,-0.020884564146399498,-1.5120080709457397,1.3109833002090454,-0.1988638937473297,-1.6505873203277588,-0.05444032698869705],[-0.10269718617200851,-0.4632270634174347,-0.5248767733573914,-0.024651696905493736,0.5390023589134216,0.3206227719783783,0.3540174663066864,-0.3181556463241577,0.11336930841207504,-0.25259923934936523,-0.5421175956726074,-0.01905578374862671],[0.5962519645690918,0.32676851749420166,0.12289402633905411,0.03738292306661606,-0.13810135424137115,-0.3972346782684326,-0.2038731575012207,0.24308252334594727,-1.2958072423934937,0.1017274409532547,1.4142366647720337,-5.639683149638586e-05],[0.06800435483455658,-0.06609705090522766,0.17192506790161133,0.06091979891061783,-0.03883923962712288,-0.3010723888874054,-0.32575222849845886,-0.010099945589900017,-0.030887721106410027,0.22845406830310822,-0.2656472623348236,-0.06303497403860092],[-0.04482022300362587,0.20479939877986908,-0.05936166271567345,0.10970132797956467,-0.3317202627658844,0.14159496128559113,-0.07019417732954025,0.260194331407547,0.188313826918602,-0.13019031286239624,0.23234251141548157,-0.278835654258728],[0.07487071305513382,-0.3523346781730652,-0.3244580626487732,0.030616331845521927,0.18677832186222076,0.25570574402809143,0.030607279390096664,-0.5575107336044312,-0.2418501377105713,0.10291101038455963,0.07309577614068985,0.03272894024848938],[-0.15584516525268555,0.17950724065303802,-0.2191178947687149,-0.02141493186354637,0.4252999424934387,-0.07124537974596024,0.6815424561500549,0.09941540658473969,0.7853688597679138,-0.32780885696411133,-0.009193946607410908,0.01816638931632042],[-0.11130065470933914,-0.10839575529098511,-0.08185223489999771,0.09878380596637726,0.21554353833198547,0.32476606965065,-0.020589323714375496,-0.015088733285665512,-0.04381266608834267,0.26129552721977234,0.10559224337339401,-0.1375119984149933],[-0.590066134929657,-0.2089209258556366,0.09446308016777039,-0.4291410446166992,0.04269345849752426,0.002474717330187559,0.14002370834350586,-0.3226552903652191,0.33482763171195984,0.33877119421958923,0.5402674674987793,-0.05010109022259712],[0.33166757225990295,0.5766701698303223,0.4123602509498596,-0.39129671454429626,-0.20574377477169037,-0.2570033073425293,-0.18560738861560822,0.3956507742404938,0.5999311208724976,0.19055666029453278,-1.26981782913208,-0.4486673176288605],[-0.8556536436080933,0.01905019022524357,-0.0276955459266901,-0.13803699612617493,-0.08901630342006683,-0.13803739845752716,0.4726373553276062,-0.6630751490592957,-0.5122515559196472,-0.29011422395706177,0.7633894681930542,0.11559733003377914],[0.10318457335233688,0.22460854053497314,0.11364132165908813,-0.08694444596767426,-0.23809431493282318,0.02455935813486576,-0.44171521067619324,0.17008261382579803,-0.5280157327651978,0.5865698456764221,-0.3761172294616699,0.28050121665000916],[-1.3270816802978516,-0.6695767045021057,-0.42872416973114014,0.3537482023239136,0.47747480869293213,0.5542076826095581,0.16068434715270996,-0.1657506823539734,-0.17928281426429749,-2.105750799179077,-1.2430850267410278,0.6742859482765198],[-0.3955118656158447,-0.33847928047180176,0.17161226272583008,0.3367621600627899,0.667837381362915,-0.10204131156206131,0.39374539256095886,0.2598457634449005,0.1427527815103531,0.2720411419868469,-0.21439498662948608,-0.016702763736248016]],"bih":[0.46391022205352783,-0.05048815533518791,0.37880080938339233,0.1837819218635559,0.7055605053901672,0.549051821231842,0.522986114025116,0.14904522895812988,0.5748540163040161,0.1036115288734436,-0.15721815824508667,0.4496590793132782,-1.1922035217285156,-0.30570223927497864,-0.6485492587089539,-0.5145122408866882,-1.0559974908828735,-0.8634478449821472,-0.22036121785640717,-0.7547571659088135,0.16467249393463135,0.19964392483234406,-1.1807125806808472,-0.5047092437744141,0.5502399802207947,0.11981667578220367,0.3860201835632324,0.054832812398672104,-0.31276190280914307,-0.17027081549167633,0.07296472042798996,0.6448647975921631,-0.16394850611686707,-0.30535417795181274,1.1214182376861572,-0.34368449449539185],"bhh":[0.37868666648864746,0.38273319602012634,0.2242361456155777,0.3885704576969147,0.3342626392841339,0.06610824167728424,0.3015757203102112,0.3414854109287262,0.5988994836807251,-0.08253981173038483,-0.22646665573120117,0.026334814727306366,-1.0375714302062988,-0.40928179025650024,-0.7316198945045471,-0.6320182085037231,-0.6450663805007935,-0.6445329785346985,-0.2501804232597351,-1.0589828491210938,0.34715932607650757,0.2170921415090561,-0.8856058120727539,-0.6086164712905884,0.6068243980407715,0.1189812645316124,0.4641953408718109,-0.4100722074508667,-0.573764443397522,-0.4563419222831726,-0.33375686407089233,0.725563108921051,-0.533501386642456,-0.2880893647670746,0.1740744560956955,-0.1830139309167862],"wout":[-1.52985417842865,-0.051522575318813324,-0.3021005690097809,0.123898945748806,0.24466131627559662,0.2657809853553772,0.08143804967403412,-2.7525222301483154,1.9800881147384644,0.8821839094161987,-3.307893753051758,-0.02714950032532215],"bout":0.00883366260677576},"easy":{"arm":"easy","seed":11,"steps":5000,"H":12,"wih":[[-2.0735135078430176,-1.635567307472229,0.151248037815094,0.19787684082984924,0.23587067425251007,0.2573215663433075,0.04543358087539673,-0.2463318556547165,-0.08130180090665817,0.19289903342723846,-0.020112009719014168,-0.007084808312356472,-0.03144679591059685,-0.15715281665325165,0.38219648599624634],[0.2712589502334595,-0.49346429109573364,0.5509809851646423,0.34040018916130066,0.21175919473171234,0.3734300434589386,0.08325007557868958,0.20612776279449463,-0.043280184268951416,0.13715298473834991,0.09020575135946274,-0.11122249066829681,0.09357155114412308,-0.3200070261955261,-0.07995951920747757],[-0.2805066406726837,-0.36151403188705444,-0.25230613350868225,0.01689334213733673,0.5022410750389099,-0.19636033475399017,0.010193816386163235,-0.44784456491470337,-0.3036288321018219,-0.29080483317375183,0.49064648151397705,0.12545031309127808,-0.27130377292633057,-0.9897403717041016,-0.5090610384941101],[0.49113643169403076,-0.0716455727815628,-0.10472983121871948,0.21346625685691833,-0.10190394520759583,0.18340611457824707,0.1915813684463501,0.020434042438864708,-0.1996607631444931,-0.15383264422416687,0.7810997366905212,-0.1594010442495346,0.08011893928050995,-0.11627910286188126,-0.32428035140037537],[1.1914315223693848,-1.1016309261322021,-0.19680926203727722,0.25293782353401184,0.39830920100212097,0.472624808549881,-0.37132805585861206,0.0812436118721962,-0.23638176918029785,-0.15199902653694153,0.9410420656204224,-0.43721359968185425,0.34314364194869995,-0.1292516440153122,-0.2509855628013611],[1.3032443523406982,-0.6673675179481506,0.19787336885929108,0.7176946997642517,0.5713599324226379,0.08538597822189331,-0.21239177882671356,0.05575483664870262,-0.2686426639556885,0.08471474051475525,0.8747738003730774,0.509677529335022,0.3392252027988434,-1.0909348726272583,-0.07713732123374939],[1.2107692956924438,-0.5604792833328247,0.050383321940898895,0.4629708230495453,0.5359298586845398,0.4844798743724823,0.2088458389043808,-0.043871089816093445,0.0983668714761734,0.020404905080795288,0.691428005695343,0.5345860719680786,0.26324179768562317,-0.9151155948638916,-0.2860516309738159],[0.004411070141941309,0.48687073588371277,0.23097243905067444,0.3827130198478699,0.176133930683136,-0.006374513264745474,-0.2498997300863266,-0.22546997666358948,0.11803834140300751,-0.30961400270462036,0.38395681977272034,0.018516069278120995,0.47947514057159424,-0.5329878330230713,-0.43270689249038696],[-0.36895856261253357,0.4220390021800995,0.6013805270195007,0.27382034063339233,0.47014397382736206,0.18212278187274933,-0.06949780881404877,-0.39468348026275635,-0.25931206345558167,-0.16090920567512512,0.2754063904285431,0.1397719830274582,-0.042264021933078766,-0.20990842580795288,-0.19859041273593903],[-1.677449345588684,-1.4408419132232666,-0.5978526473045349,0.07169981300830841,-0.07118508964776993,0.11833280324935913,0.21606889367103577,0.2960612177848816,0.055772870779037476,-0.1597985476255417,-0.2061903476715088,0.005288300104439259,0.15806566178798676,0.08540046215057373,0.5337129831314087],[0.17017227411270142,2.2873523235321045,0.5060507655143738,-0.6836337447166443,-0.23843570053577423,0.012729617767035961,0.2497057020664215,0.1632988303899765,-0.0002682271006051451,0.06121134012937546,-0.006792575586587191,0.29640713334083557,-0.0069960434921085835,0.22542260587215424,0.007399286609143019],[0.18442855775356293,-0.4255037307739258,-0.2816981375217438,-0.17378151416778564,0.3675376772880554,-0.0706687867641449,-0.1513049453496933,-0.21027518808841705,-0.05226609483361244,-0.25033795833587646,0.7282634377479553,0.43756020069122314,-0.3197328746318817,-1.0634840726852417,-0.30476972460746765],[0.4720146358013153,-0.5757564306259155,-1.0733001232147217,-0.14126838743686676,-1.1814134120941162,-0.24473384022712708,0.5997447371482849,0.470687597990036,0.4553014636039734,0.42830976843833923,-0.09590847045183182,-0.3482480049133301,-0.2312544286251068,0.2918242812156677,0.5567817687988281],[-0.24889157712459564,-0.09520832449197769,-0.020025186240673065,-0.6400936245918274,-0.3085370659828186,-0.6085219383239746,0.25970736145973206,0.7956022024154663,0.6100420951843262,0.4133709967136383,-0.21642659604549408,0.47994646430015564,-0.7757777571678162,-0.6591890454292297,0.26317840814590454],[0.21253858506679535,-0.8818457722663879,-1.2076467275619507,-0.08645319938659668,-0.5230565667152405,-0.9185081124305725,0.6451475620269775,0.29340362548828125,-0.23005063831806183,-0.2195601612329483,-0.3143048882484436,-0.12031061202287674,-0.6586188673973083,-0.15515287220478058,0.15233288705348969],[-0.2443939745426178,-1.029805064201355,-0.5991166830062866,-0.2445404976606369,0.08060698211193085,-0.6998507976531982,0.9234129786491394,0.657401442527771,-0.30002516508102417,-0.4755079746246338,-0.1260833442211151,0.022573290392756462,-0.02702208235859871,-0.14932191371917725,-0.7032452821731567],[0.47377780079841614,-0.5391108989715576,-2.135573148727417,0.018967268988490105,-0.5241113305091858,-0.6625562906265259,0.717009425163269,0.8969466090202332,0.07242226600646973,0.13407057523727417,-0.478520005941391,0.009515459649264812,0.16712243854999542,0.20680353045463562,0.26903873682022095],[0.22345592081546783,-1.0720247030258179,-2.2563259601593018,-0.07546272873878479,-0.582162618637085,-0.22371843457221985,0.30776655673980713,0.20352283120155334,0.5600752830505371,0.34077516198158264,-0.5772712826728821,0.5188211798667908,0.16827458143234253,-0.6177448630332947,0.8360908031463623],[0.142661452293396,-1.1177476644515991,-2.42585825920105,-0.2126200944185257,-0.676345944404602,-0.12155371904373169,0.20013457536697388,0.09615352749824524,0.6017018556594849,0.499157577753067,-0.35434937477111816,0.4951949417591095,0.36857885122299194,-0.4602522850036621,0.8200021982192993],[0.9372878074645996,-0.572346568107605,-1.8738176822662354,0.5273874998092651,-0.06672903150320053,0.41075703501701355,-0.28548869490623474,-0.08694884181022644,0.10756722092628479,0.12177155166864395,-0.6893234252929688,0.47199031710624695,0.7576504349708557,-0.35567033290863037,0.8499780297279358],[2.2243058681488037,-0.9089308977127075,-1.4282673597335815,0.2521657645702362,-0.07230986654758453,0.8652227520942688,-0.467153936624527,-0.5023480653762817,0.26882055401802063,-0.34767788648605347,-0.19429492950439453,0.40597736835479736,0.8753781914710999,0.071128249168396,-0.11750877648591995],[-0.1472635418176651,-0.685649573802948,-0.330200731754303,-1.1129064559936523,-0.8208680152893066,-0.5776579976081848,0.4948316514492035,0.8836424350738525,0.4139927923679352,0.437044233083725,0.045548949390649796,0.019021498039364815,-0.8493738174438477,-0.5639169812202454,0.6500253081321716],[0.40953221917152405,-0.9017515778541565,-2.277580738067627,-0.603796124458313,-0.35772567987442017,-0.1856655478477478,-0.06603461503982544,-0.07506290078163147,-0.1723763346672058,-0.03044658713042736,-0.6375699043273926,0.5995221734046936,-0.04078982025384903,-1.1905145645141602,0.06641953438520432],[-0.05423826724290848,-0.7391093373298645,-2.318758726119995,-0.4776083827018738,-0.02017791196703911,-0.21713611483573914,-0.06514542549848557,0.029498359188437462,-0.17617842555046082,-0.4389653205871582,-0.3938005566596985,0.3336543142795563,-0.16177940368652344,-0.3363027572631836,0.486585408449173],[-0.48829784989356995,0.03403421491384506,1.1437273025512695,-0.058895230293273926,0.37607714533805847,-0.18101543188095093,-0.14417764544487,0.156231090426445,-0.11884383857250214,0.1325385570526123,0.8546857833862305,-0.2707076370716095,-0.8287566900253296,-0.387234091758728,-0.5576304197311401],[0.2332972288131714,0.04824589937925339,0.5133951306343079,0.0684984028339386,0.17570306360721588,0.22979813814163208,-0.2378568798303604,-0.04303765296936035,-0.2503967583179474,-0.1397937387228012,0.31395813822746277,0.05184497311711311,-0.04542391002178192,-0.0061139981262385845,0.06918053328990936],[-1.6507940292358398,-0.06555831432342529,-0.10069551318883896,0.26330843567848206,0.13748563826084137,0.07373325526714325,-0.26088201999664307,0.08240337669849396,-0.28322532773017883,-0.10269789397716522,0.5090504288673401,-0.3413732647895813,-0.25277310609817505,0.470079243183136,-0.3771277964115143],[-1.280748724937439,0.18123431503772736,-0.07487200945615768,-0.14608819782733917,-0.2550882399082184,-0.17358937859535217,-0.17466071248054504,-0.18158364295959473,0.22488583624362946,0.4118368327617645,-0.2677815854549408,-0.002276793820783496,-0.02956053428351879,-0.16386868059635162,0.22603031992912292],[-1.2001378536224365,0.20018701255321503,-0.18248125910758972,0.19602105021476746,-0.1450701355934143,0.11461158841848373,0.04618470370769501,-0.3097919821739197,0.020039884373545647,0.015939535573124886,-0.9035642743110657,-0.3116421699523926,-0.0637042447924614,-0.043133217841386795,0.38699638843536377],[-0.8756163120269775,0.14913588762283325,-0.45286598801612854,-0.26397016644477844,-0.20903262495994568,0.013508003205060959,-0.06328531354665756,-0.3143637180328369,-0.09598291665315628,0.2757769823074341,-0.2022823691368103,-0.4148181080818176,-0.20699827373027802,0.9590951800346375,0.29013189673423767],[-1.1104785203933716,0.13963209092617035,-0.2123522013425827,-0.4530399441719055,-0.5071941018104553,-0.20405790209770203,-0.1096014603972435,0.08901610225439072,-0.12501730024814606,-0.1518094837665558,-0.49865591526031494,-0.1902364194393158,-0.03426635265350342,0.876118540763855,0.2117861807346344],[0.2551451325416565,-0.06729371845722198,0.2928559482097626,-0.19958068430423737,-0.015537031926214695,-0.016927771270275116,-0.08155764639377594,-0.2742590010166168,0.055455293506383896,0.14510366320610046,0.4458048343658447,0.22313769161701202,-0.16023337841033936,-0.9706359505653381,-0.3342657685279846],[-1.3531261682510376,0.36828306317329407,-0.12860345840454102,-0.5460233092308044,-0.07161561399698257,-0.12863928079605103,-0.08062407374382019,-0.272757887840271,0.25817403197288513,0.21222257614135742,-0.540880024433136,0.37402328848838806,-0.222702294588089,0.6253019571304321,0.1712716817855835],[-1.534480094909668,-0.4277960956096649,-0.009922224096953869,-0.04117516428232193,-0.13114315271377563,-0.07172494381666183,-0.10124552994966507,-0.06895249336957932,-0.07260259985923767,0.012980067171156406,0.0920686349272728,0.10284017771482468,-0.08181492239236832,0.1373019963502884,0.0669548436999321],[0.24724753201007843,-1.0762068033218384,1.063832402229309,0.73134446144104,0.591530442237854,0.3513919711112976,-0.45235830545425415,-0.45151397585868835,-0.412676602602005,-0.4819670021533966,0.5793455243110657,-0.4285484850406647,0.12209206819534302,0.31370922923088074,-0.516212522983551],[0.03314978629350662,0.8225418329238892,-0.5299058556556702,-0.2190890610218048,-0.3226052522659302,-0.01115389633923769,0.0026760846376419067,0.05752541124820709,-0.09406217187643051,-0.1887747049331665,-0.41502645611763,-0.3458239734172821,0.00937451422214508,1.0486793518066406,0.02611948736011982]],"whh":[[0.28491589426994324,-0.08707228302955627,0.16311493515968323,0.0727085992693901,0.010924230329692364,-0.3232199251651764,0.0676594004034996,-0.17168459296226501,0.002705272287130356,0.27493011951446533,0.007195981685072184,0.5895371437072754],[0.12566213309764862,0.04479406401515007,0.3627623915672302,-0.2415381520986557,-0.1847326159477234,-0.23436206579208374,0.07847122848033905,0.22185160219669342,0.03428362309932709,0.13659103214740753,-0.1145678237080574,-0.10648933053016663],[0.007396455388516188,0.535535991191864,0.008050507865846157,-0.33613988757133484,-0.21629860997200012,0.04278816655278206,-0.3221931457519531,0.4093295931816101,0.29124724864959717,-0.3057260811328888,-1.0400686264038086,-0.3747308552265167],[0.11772341281175613,-0.015214327722787857,0.43413370847702026,0.03524210304021835,-0.027974823489785194,0.01510887872427702,0.09137259423732758,0.5427868962287903,0.2010665088891983,-0.03695552796125412,-0.30348971486091614,-0.5188042521476746],[0.1871097832918167,0.06019989028573036,0.021772475913167,0.0004199153045192361,0.17822960019111633,-0.01797429658472538,-0.044090233743190765,0.9262967109680176,-0.2230851799249649,0.40627309679985046,-0.24591121077537537,-0.13143806159496307],[0.5039846301078796,0.5893803238868713,0.09559488296508789,0.32473525404930115,0.5176229476928711,-0.07397019863128662,-0.2860347628593445,0.5360145568847656,0.6482760906219482,0.724592387676239,-1.0134356021881104,-0.14693105220794678],[0.8175334930419922,0.5504502654075623,0.24328070878982544,0.29296886920928955,0.30978402495384216,0.17498193681240082,-0.20427216589450836,0.635665774345398,0.6670843362808228,0.20143215358257294,-0.8233243823051453,-0.24058255553245544],[0.5868655443191528,-0.029398588463664055,0.3958529829978943,-0.37867167592048645,-0.05235627293586731,-0.2221226841211319,-0.05145425349473953,0.024399811401963234,-0.24685880541801453,0.32757368683815,-0.47428080439567566,-0.37800195813179016],[0.3069528639316559,0.70207679271698,0.22306479513645172,0.007286389824002981,-0.19333171844482422,-0.22504985332489014,-0.6155412793159485,0.2289261519908905,-0.33996036648750305,0.08595789223909378,-0.12713505327701569,-0.5241411924362183],[0.4356810748577118,-0.01316622644662857,0.23842355608940125,-0.15743213891983032,-0.14409324526786804,0.2704101502895355,-0.13150474429130554,-0.292741060256958,0.04204951226711273,0.04019010812044144,0.334278404712677,0.45947977900505066],[-0.6941346526145935,-0.03995310887694359,-0.09706518054008484,-0.030144531279802322,0.0350567065179348,-0.04132889211177826,-0.0783136636018753,-0.13327638804912567,0.1994439661502838,-0.101577028632164,0.18706125020980835,0.07441319525241852],[-0.0414956770837307,0.15420299768447876,0.24869704246520996,-0.24810416996479034,-0.05178779736161232,-0.05641734227538109,-0.05806495621800423,0.29538092017173767,0.476237028837204,-0.22798660397529602,-0.8610299229621887,-0.07906311750411987],[-0.5633006691932678,-1.3668568134307861,-0.32618147134780884,0.45884111523628235,0.5093530416488647,0.2471805065870285,0.1499965786933899,0.28896552324295044,-0.5501875877380371,-0.26774194836616516,0.11623174697160721,0.6785992383956909],[-0.25987720489501953,-0.15795527398586273,-0.20579324662685394,0.3134918808937073,0.7127871513366699,0.37716880440711975,0.46262848377227783,-0.259100079536438,0.3154057264328003,-0.32517504692077637,-0.1180436760187149,-0.028556978330016136],[-0.7311595678329468,-0.7295940518379211,-0.7713688015937805,-0.1986476480960846,0.027333637699484825,-0.31903398036956787,-0.3443833291530609,-0.10413485765457153,-0.31270018219947815,-0.5520203709602356,-0.12291684746742249,-0.38958844542503357],[-0.19466102123260498,0.193598210811615,-0.2437329739332199,0.9587762355804443,0.6460105776786804,-0.2148679494857788,-0.06039765477180481,-0.41691213846206665,0.33129215240478516,0.029059331864118576,-0.0858268290758133,-0.5710685849189758],[-0.09862533956766129,-0.31514909863471985,-0.36873316764831543,0.8438809514045715,1.0119798183441162,0.1264655590057373,0.4917278289794922,-0.2168208807706833,0.0627284049987793,0.4661608338356018,-0.10885229706764221,0.4055544435977936],[-0.10824347287416458,-0.4361278712749481,-0.18041673302650452,0.10951659083366394,0.2888626754283905,0.21057096123695374,0.26761963963508606,-0.10606875270605087,0.10575678199529648,0.43708714842796326,-0.7231469750404358,0.9514002799987793],[-0.2863253057003021,-0.25713101029396057,-0.013894018717110157,-0.1517324447631836,0.539635419845581,0.7476418018341064,0.3489644527435303,-0.5275387167930603,0.11709028482437134,0.2305835783481598,-0.35930728912353516,0.6526771187782288],[0.5610654950141907,-0.05461975559592247,0.3004581034183502,-0.14380891621112823,-0.05052810162305832,-0.23783881962299347,-0.4072040021419525,-0.6179617047309875,0.6081830263137817,0.5277134776115417,-0.692783534526825,0.4796735644340515],[0.8542030453681946,-0.4205165505409241,0.7770966291427612,-0.2813059091567993,0.09695232659578323,0.3967175781726837,-0.18216612935066223,-0.312581866979599,0.5559637546539307,0.7510242462158203,-0.20842750370502472,-0.46435070037841797],[-1.1243243217468262,-0.9708203077316284,-0.5409188270568848,0.4106943607330322,0.36878010630607605,0.45270463824272156,0.09821908921003342,0.3525843024253845,-0.6208301186561584,-0.7797014117240906,-0.27784210443496704,0.2524529695510864],[-0.7634298801422119,-0.2756221890449524,-0.39622899889945984,-0.01191782671958208,-0.007845896296203136,0.3465769290924072,0.33420535922050476,-0.6449174880981445,0.581315815448761,-0.4614802896976471,-1.3269613981246948,0.5411202907562256],[0.029690099880099297,-0.3813006281852722,-0.32974714040756226,-0.13936741650104523,0.40810829401016235,-0.12251638621091843,-0.2159242033958435,-0.36907801032066345,0.4631809592247009,0.15686500072479248,-0.7470996975898743,0.2650505006313324],[0.8387060761451721,0.7678341865539551,0.3866367042064667,-0.08835533261299133,-0.292338103055954,-0.6224836707115173,-0.18887418508529663,-0.2755424976348877,-0.48114028573036194,0.6788784265518188,1.2147796154022217,0.08367957174777985],[0.3364694118499756,-0.03679699823260307,0.24028280377388,0.010885439813137054,0.16701723635196686,-0.3432801067829132,-0.15692731738090515,0.07384227216243744,-0.05030860751867294,0.37557554244995117,0.1284724473953247,-0.16641119122505188],[0.01617896929383278,0.33205682039260864,0.013026369735598564,-0.07381457090377808,-0.48150280117988586,0.04764821007847786,-0.1636856645345688,0.7383772134780884,-0.2405650019645691,-0.29314523935317993,0.8579291701316833,-0.4715103805065155],[-0.17816923558712006,-0.478748619556427,-0.5153161883354187,0.0343056358397007,0.060357529670000076,0.35554370284080505,0.14033442735671997,-0.7815296053886414,-0.12132889777421951,-0.1864400953054428,0.3613477647304535,0.23940762877464294],[-0.6684330105781555,-0.20949895679950714,-0.7778857946395874,0.3626059293746948,0.4392925202846527,0.19748863577842712,0.339800089597702,0.11512231081724167,0.5209547281265259,-0.8636202216148376,-0.5549604892730713,0.19444547593593597],[-0.7086586356163025,-0.5684210658073425,-0.28699159622192383,0.2345576286315918,0.046534087508916855,0.4863758385181427,0.13686273992061615,-0.012171809561550617,0.11477755010128021,-0.3515416085720062,0.37050488591194153,-0.022000379860401154],[-0.8953915238380432,-1.0592114925384521,-0.3902648985385895,-0.10036661475896835,0.13206222653388977,0.28123053908348083,0.12116348743438721,-0.3073936700820923,0.1445099413394928,-0.4173662066459656,0.2837521433830261,0.28581807017326355],[-0.13002805411815643,0.34240883588790894,0.23422420024871826,-0.2348167896270752,0.1979667693376541,0.056798551231622696,0.16367387771606445,0.6717195510864258,0.41088080406188965,-0.02832965739071369,-1.0494996309280396,-0.4787735342979431],[-0.6802938580513,-0.1913062334060669,0.12201152741909027,-0.16330790519714355,-0.3321560025215149,-0.2274903506040573,0.21360692381858826,-0.5342283248901367,0.2175905704498291,-0.6711477637290955,0.7583410143852234,0.08690285682678223],[0.595457911491394,0.7365860342979431,0.5294722318649292,-0.5607738494873047,-0.6792182922363281,-0.2799416482448578,-0.3663025200366974,-0.5257472395896912,-0.3693017363548279,0.4297094941139221,0.47830331325531006,0.3835080564022064],[-0.6521144509315491,-1.0098342895507812,-0.5813984274864197,0.48522624373435974,0.6330069899559021,0.9024536609649658,0.5997679233551025,0.43773218989372253,0.6416614055633545,-1.6772229671478271,-1.1172205209732056,-0.009645424783229828],[-0.6936609745025635,-0.8372560143470764,-0.044725578278303146,0.6785574555397034,0.37792131304740906,0.16425031423568726,0.40538668632507324,-0.5514181852340698,0.014139599166810513,-0.12865495681762695,0.5766560435295105,0.5340469479560852]],"bih":[0.437080442905426,-0.07709070295095444,0.3969148099422455,0.19609779119491577,0.7288064360618591,0.6734018325805664,0.6963183879852295,0.22773966193199158,0.2861436903476715,0.37213799357414246,-0.13895444571971893,0.376571387052536,-1.0126676559448242,-0.5149977803230286,-0.6973814964294434,-0.3670346736907959,-1.1679631471633911,-1.0933198928833008,-0.9420328736305237,-0.4088920056819916,-0.5447010397911072,-0.3931497037410736,-0.864713728427887,-0.4930225610733032,0.4604250490665436,0.09491743892431259,0.3717714250087738,0.02696661464869976,-0.3709949851036072,-0.15219256281852722,-0.15133406221866608,0.41475972533226013,-0.017036085948348045,-0.084752157330513,1.1105928421020508,-0.4330163896083832],"bhh":[0.35185760259628296,0.3561297357082367,0.24235118925571442,0.40088778734207153,0.3575112223625183,0.1904587596654892,0.474907249212265,0.4201791286468506,0.31018874049186707,0.1859872192144394,-0.20820261538028717,-0.04675370454788208,-0.8580335378646851,-0.6185771822929382,-0.78045254945755,-0.4845421612262726,-0.7570316195487976,-0.8744025230407715,-0.9718520045280457,-0.7131199240684509,-0.362212210893631,-0.3757014572620392,-0.5696069598197937,-0.5969274044036865,0.5795610547065735,0.11854468286037445,0.46532195806503296,-0.4813985824584961,-0.8117468953132629,-0.5910405516624451,-0.7781990766525269,0.15399596095085144,-0.4150902330875397,0.2513647675514221,0.21253110468387604,-0.5547487735748291],"wout":[-1.173629641532898,0.00436272332444787,-0.7680904865264893,0.6564263701438904,0.9288955330848694,0.9395309090614319,0.7646431922912598,-1.309080719947815,1.229514718055725,-0.8131888508796692,-2.8461410999298096,1.182202935218811],"bout":0.07939216494560242},"mix":{"arm":"mix","seed":11,"steps":5000,"H":12,"wih":[[-1.4653773307800293,-1.400399088859558,-0.5041577816009521,0.027131367474794388,0.1416880190372467,0.2483922839164734,-0.028066743165254593,-0.35728180408477783,-0.15118853747844696,0.11455090343952179,0.08968652039766312,-0.016398493200540543,-0.31144189834594727,0.27813994884490967,-0.2621797025203705],[-0.4231840670108795,-0.044839777052402496,0.34951841831207275,0.260015070438385,0.3506101667881012,0.2565743923187256,-0.10889757424592972,-0.046379320323467255,-0.17672212421894073,-0.029807310551404953,0.06991101056337357,-0.5076536536216736,0.2022387981414795,0.10218474268913269,-0.014272312633693218],[0.6542088389396667,-0.07288112491369247,0.3346642255783081,-0.0071687521412968636,0.432635635137558,-0.11792153865098953,0.14641796052455902,-0.3651491105556488,-0.3339868187904358,-0.12628427147865295,0.16992948949337006,0.024601658806204796,0.030259165912866592,0.36228445172309875,-0.3387674391269684],[0.030913375318050385,0.28305113315582275,0.021893639117479324,0.16597184538841248,-0.0032962721306830645,0.12009221315383911,-0.0286107175052166,-0.23804885149002075,-0.22666113078594208,-0.20709112286567688,0.20581628382205963,-0.015689482912421227,0.09494122862815857,0.12490047514438629,-0.09761521965265274],[-1.0111132860183716,0.3560822010040283,-0.16043904423713684,-0.28902238607406616,0.20755457878112793,0.20056882500648499,-0.2825535535812378,0.057604383677244186,-0.13272298872470856,0.03400031849741936,0.43185311555862427,-0.3113264739513397,-0.1291477233171463,0.36381250619888306,-0.24047203361988068],[-0.33955419063568115,0.2941734194755554,0.11864838004112244,0.24517861008644104,0.42542949318885803,-0.03872346132993698,-0.3704659640789032,-0.2900800108909607,-0.3416350185871124,0.037681590765714645,0.7628652453422546,0.73279869556427,-0.5728771090507507,-0.6537153124809265,-0.15913529694080353],[-0.021578067913651466,0.359485387802124,-0.07825031876564026,0.05582277849316597,0.276039183139801,0.573114812374115,0.1367012858390808,-0.3418325185775757,0.09990178048610687,0.0045599788427352905,0.20971007645130157,0.19048283994197845,-0.13310420513153076,-0.17943713068962097,-0.2888191044330597],[-0.39049032330513,-0.8490697145462036,-0.7421594858169556,-0.12380394339561462,0.02647504024207592,0.059084273874759674,-0.1794600784778595,-0.2305985987186432,0.33305624127388,-0.24814757704734802,0.40639728307724,0.3859577775001526,-0.1821017861366272,-0.9139462113380432,-0.45287084579467773],[-0.34326186776161194,0.3471430838108063,0.573384165763855,0.18680843710899353,0.2796618938446045,0.1530517190694809,-0.07451273500919342,-0.48447123169898987,-0.27749234437942505,-0.22280748188495636,0.39420363306999207,0.20946049690246582,-0.039494093507528305,0.1784021407365799,-0.04474381357431412],[-0.7962539196014404,-0.5635085701942444,0.01150568574666977,0.4431590139865875,-0.16573409736156464,-0.03082626685500145,0.062421783804893494,0.20191816985607147,-0.027056396007537842,-0.36139512062072754,0.32968869805336,-0.04126022383570671,0.8859133124351501,0.2793535888195038,0.12358497828245163],[0.3035423159599304,2.3034749031066895,0.22306156158447266,-0.17491716146469116,-0.398902028799057,-0.12285254150629044,0.4335322976112366,0.393671452999115,0.2728844881057739,0.2700764536857605,0.07019886374473572,-0.29147955775260925,0.23448282480239868,0.3891207277774811,0.10678023099899292],[0.10900097340345383,-0.373741090297699,-0.924953043460846,-0.2708613872528076,0.34840619564056396,-0.0572052076458931,-0.1949150264263153,-0.3644643723964691,-0.04866904392838478,-0.30276909470558167,-0.0003039247530978173,0.6918342113494873,-0.14793366193771362,-0.9095777273178101,-0.6873907446861267],[0.47620394825935364,-0.5786918997764587,-1.1419175863265991,-0.2794514000415802,-0.5044780373573303,-0.6348812580108643,0.4486221373081207,0.6437152028083801,0.35955560207366943,0.45394787192344666,-0.4004194736480713,-0.18210603296756744,-0.3007679581642151,-0.32440224289894104,0.2784562110900879],[0.052580542862415314,-0.49226289987564087,-0.5778341889381409,-0.22787517309188843,-0.5806652307510376,-0.16311465203762054,0.22292107343673706,0.5562688112258911,0.39584189653396606,0.16378246247768402,-0.19041049480438232,0.3476558029651642,-0.2518804967403412,-0.28864043951034546,0.4457773268222809],[0.34651443362236023,-0.35431742668151855,-1.2175451517105103,0.008349950425326824,0.0763002261519432,-0.2790297269821167,0.627231776714325,0.542795717716217,0.44369399547576904,0.28534752130508423,-0.6901167631149292,0.22904789447784424,-0.05318835377693176,-0.7812844514846802,0.7002301216125488],[-0.35436689853668213,-0.6509695053100586,-0.47007325291633606,-0.30099549889564514,0.029051128774881363,-0.3232773244380951,0.21190351247787476,0.25858885049819946,0.2443961799144745,-0.10500118881464005,-0.29911375045776367,0.10015061497688293,-0.03778029978275299,-0.8856250643730164,0.2827914357185364],[-0.03069886565208435,-0.6337202191352844,-1.168607234954834,-0.2931372821331024,-0.25907158851623535,-0.39674705266952515,0.10754856467247009,0.1983882486820221,0.209089457988739,0.07653837651014328,-0.7206251621246338,-0.18132895231246948,-0.094630166888237,-0.2522135376930237,0.5420455932617188],[-0.2667514383792877,-0.9325016140937805,-0.8571082353591919,0.10243428498506546,-0.33769309520721436,-0.1520145833492279,0.47253137826919556,0.287814736366272,0.2904926836490631,0.25565338134765625,-0.8107625842094421,0.19512435793876648,-0.2629452645778656,-0.1283925324678421,0.3461686968803406],[0.05961039289832115,-0.6141728162765503,-0.8199755549430847,-0.1313995122909546,-0.037161361426115036,-0.1815653294324875,-0.4103979766368866,-0.6400249004364014,0.25627070665359497,-0.29332658648490906,-0.7516608238220215,0.5996919274330139,0.4230971336364746,-0.1369679868221283,0.7039709687232971],[0.22019517421722412,-0.7881931066513062,-1.631473183631897,0.23716212809085846,-0.14487352967262268,0.2073822021484375,-0.3100777864456177,-0.05514125898480415,0.024825341999530792,0.20913797616958618,-0.530310869216919,-0.26873335242271423,-0.1658947765827179,-0.1883290559053421,0.5939425826072693],[2.227034091949463,-0.7850494384765625,0.11409983783960342,0.20136655867099762,0.12187786400318146,0.10968820750713348,-0.0052537936717271805,-0.27861857414245605,0.13937723636627197,-0.3642117381095886,-0.27862486243247986,1.0308250188827515,0.7626836895942688,-0.12770496308803558,-0.01490116398781538],[-0.7191910147666931,-0.4239658713340759,0.010567848570644855,-0.412175714969635,-0.14078296720981598,-0.2355114072561264,-0.11049012839794159,0.19132305681705475,-0.12996165454387665,-0.08250026404857635,-0.07704640924930573,0.8437129259109497,-0.5437290072441101,0.0332680381834507,-0.09136242419481277],[0.023829007521271706,-1.1328132152557373,-1.588778018951416,-0.28636032342910767,-0.05370493605732918,1.3060882091522217,-0.2487853765487671,-0.3628259599208832,-0.22949852049350739,0.10367529839277267,-0.38343706727027893,0.0736253559589386,0.22037625312805176,-1.175771713256836,-0.6382427215576172],[0.8856130242347717,-0.9020495414733887,-0.7078676819801331,0.04970709979534149,0.485048770904541,0.12285496294498444,-0.5978724360466003,-0.3581252694129944,-0.33819425106048584,-0.5532327890396118,0.12851707637310028,0.5294636487960815,0.6666122674942017,-0.15541040897369385,0.434187650680542],[-1.449735403060913,-0.3358955979347229,0.08996867388486862,-0.0715758204460144,0.036059167236089706,-0.20836326479911804,0.1271427720785141,0.3268485367298126,0.1859109103679657,0.2987852096557617,0.15228411555290222,-0.0020413806196302176,-0.6416869163513184,-0.19920529425144196,-0.5272126197814941],[0.5586405396461487,0.004633360076695681,0.26566535234451294,0.23532450199127197,0.13799849152565002,0.3497381806373596,-0.14346829056739807,-0.02063446119427681,-0.17738735675811768,-0.0696038007736206,0.03995983675122261,0.5038754343986511,-0.0765114352107048,0.2708878517150879,0.062348976731300354],[-0.825101912021637,0.20592308044433594,-0.25907647609710693,-0.06022714450955391,0.038099683821201324,0.12536758184432983,-0.18790490925312042,0.1885211169719696,-0.0562676265835762,-0.053699392825365067,0.2599794864654541,-0.37525704503059387,-0.5523552894592285,0.056997355073690414,-0.387410044670105],[-0.04678346961736679,-0.21656514704227448,-0.11951395869255066,-0.07436057925224304,-0.33489564061164856,-0.11029363423585892,-0.005297992844134569,-0.03942592069506645,0.2288450300693512,0.45621562004089355,0.11032609641551971,-0.05757337808609009,-0.014775056391954422,-0.18206772208213806,0.10599695891141891],[0.12224531918764114,-0.5491893887519836,0.08519584685564041,0.41254180669784546,-0.24908466637134552,0.25798019766807556,0.1946042776107788,-0.12478423863649368,0.3155238628387451,0.13447174429893494,-0.4189532995223999,-0.06252316385507584,0.17868520319461823,-0.4446369409561157,0.2990439236164093],[-1.2858819961547852,0.25088492035865784,-0.2732817828655243,-0.3127143085002899,-0.2957533001899719,-0.19723084568977356,0.25342822074890137,0.11733871698379517,0.05939360335469246,0.5177441239356995,-0.1133524477481842,-0.5081920027732849,0.05946212261915207,0.43247610330581665,0.47039976716041565],[-0.2753297686576843,-0.2361668050289154,0.17298826575279236,-0.33143797516822815,-0.34669119119644165,-0.4920291006565094,0.04388441890478134,0.3964111804962158,-0.08689271658658981,0.015725277364253998,-0.16473695635795593,0.3078998327255249,0.043437376618385315,0.3937798738479614,0.14110367000102997],[0.24165143072605133,-0.8983635902404785,0.12555727362632751,-0.48383811116218567,0.14406423270702362,0.16798856854438782,-0.20273245871067047,-0.5269798040390015,-0.08792949467897415,-0.0375555157661438,-0.022453365847468376,-0.14366251230239868,-0.5246793031692505,-0.6308426856994629,-0.6222747564315796],[-1.8230496644973755,0.7653053402900696,0.16090211272239685,-0.3385935127735138,0.055627770721912384,-0.413358598947525,0.004325573332607746,-0.08274266123771667,0.326315313577652,0.28349924087524414,-0.47025471925735474,0.08775816112756729,0.1717696189880371,0.3045898973941803,0.13783852756023407],[-1.1564491987228394,-0.177743062376976,-0.04861411452293396,0.32221534848213196,-0.043534524738788605,0.08133307844400406,-0.24762402474880219,-0.11686373502016068,-0.14348258078098297,-0.2169836312532425,0.03883442282676697,-0.03210780397057533,0.7525380253791809,-0.02324983850121498,0.17651280760765076],[0.385491281747818,-0.9709867835044861,0.5506314039230347,0.027727877721190453,0.4909572899341583,0.33612164855003357,-0.47943779826164246,-0.5709198117256165,-0.5503355860710144,-0.6465514898300171,0.8110542893409729,0.00036895248922519386,-0.4382026493549347,0.07665009051561356,-0.6465854644775391],[-0.992418110370636,0.37759947776794434,0.11670663207769394,-0.04252991825342178,-0.2288658171892166,0.13368766009807587,-0.025730689987540245,0.08821389079093933,-0.17152482271194458,-0.2338344305753708,-0.08489164710044861,-0.5371549725532532,0.08834490925073624,0.8636714816093445,0.6431398987770081]],"whh":[[0.1570189744234085,-0.17259402573108673,0.16010339558124542,-0.050754107534885406,-0.21225056052207947,-0.4559432566165924,-0.12074699997901917,-0.045539479702711105,-0.23204030096530914,0.212725430727005,0.5449311137199402,-0.14686354994773865],[0.03977130353450775,0.17558060586452484,0.26774418354034424,-0.4109428822994232,-0.453193336725235,-0.33935338258743286,-0.06910768151283264,0.15963852405548096,-0.3061392903327942,0.1700078547000885,0.3047301173210144,-0.06814267486333847],[-0.10421720892190933,0.4756213426589966,0.0562814362347126,-0.2045028954744339,-0.13445471227169037,-0.0562669038772583,-0.1645505726337433,-0.019835475832223892,-0.026753555983304977,-0.025004031136631966,0.2587601840496063,-0.26097771525382996],[0.07829922437667847,0.08734674006700516,0.36502328515052795,-0.24794234335422516,-0.3830976188182831,-0.06214886158704758,0.008094877935945988,-0.034511443227529526,0.26366057991981506,-0.01308605819940567,0.0843084305524826,-0.3297106921672821],[-0.2972138524055481,-0.12056849896907806,-0.2056569904088974,0.048530761152505875,0.03514938801527023,-0.10250069946050644,0.0593319870531559,0.5761164426803589,-0.4703424274921417,0.0034303588327020407,0.8003280162811279,-0.3400305509567261],[-0.07699941843748093,0.44336438179016113,-0.10090433806180954,0.05828356370329857,-0.016397371888160706,-0.2356303185224533,-0.4126364588737488,0.42748695611953735,0.7805355787277222,-0.43096059560775757,-0.35223710536956787,-0.24108639359474182],[0.32090672850608826,0.29516318440437317,0.28776007890701294,0.09098221361637115,-0.2156415581703186,0.010362459346652031,-0.3324124217033386,0.14887939393520355,0.021790191531181335,-0.28043070435523987,0.16181309521198273,-0.3474441170692444],[0.30749136209487915,-0.1707802414894104,0.4410112798213959,-0.32138004899024963,-0.08357734233140945,-0.0011797664919868112,-0.009508181363344193,0.01630338467657566,0.17016607522964478,-0.2040044069290161,-0.9700254797935486,-0.3256112039089203],[0.3803163766860962,0.4960366189479828,0.30541759729385376,0.05600309744477272,-0.1627352237701416,-0.12322280555963516,-0.5437856912612915,0.3722582757472992,-0.21852588653564453,0.2256154865026474,0.34924668073654175,-0.3617579936981201],[0.6496403217315674,-0.10350562632083893,0.08613840490579605,-0.30219122767448425,-0.2967112958431244,0.1353360414505005,-0.42357832193374634,0.1975405514240265,0.6069403886795044,0.780818521976471,0.031028054654598236,-0.056849319487810135],[-0.34528979659080505,-0.1868772655725479,-0.20929573476314545,0.0617944709956646,0.14656899869441986,0.18128888309001923,0.0537990927696228,-0.28427600860595703,-0.45136913657188416,0.026392556726932526,0.17998957633972168,0.23104137182235718],[-0.027614984661340714,0.14075757563114166,0.2391822189092636,-0.2936744689941406,-0.20609283447265625,-0.05132841691374779,-0.09753459692001343,-0.43898847699165344,0.7521934509277344,0.012379031628370285,-0.7492378354072571,-0.3991064429283142],[-0.7348794341087341,-0.680071234703064,-0.7469198703765869,0.4750688374042511,0.8605203032493591,0.40521368384361267,0.45897358655929565,-0.1318022459745407,-0.24388939142227173,-0.377301961183548,-0.46705955266952515,0.46117737889289856],[-0.007098950445652008,-0.44589555263519287,0.10928691923618317,0.22378569841384888,0.4947766065597534,0.16899855434894562,0.21111604571342468,-0.23813021183013916,0.18066991865634918,-0.0059609501622617245,0.18121521174907684,0.16183948516845703],[-0.2712238132953644,-0.17920994758605957,-0.0378364659845829,0.0892614796757698,0.4251320958137512,0.5232778191566467,0.17043860256671906,-0.48834073543548584,0.16914837062358856,0.44045597314834595,-0.5100229382514954,0.1993836760520935],[-0.25616639852523804,0.11108125001192093,-0.04854312539100647,0.18038338422775269,0.12796303629875183,0.05868995934724808,0.06343213468790054,-0.5793633460998535,0.2612016797065735,-0.024777384474873543,-0.7832422852516174,0.37081050872802734],[-0.38808169960975647,-0.08219707012176514,-0.1237020492553711,0.2036491185426712,0.2581998109817505,0.18476450443267822,0.36429843306541443,-0.4299531877040863,-0.059719786047935486,0.015134184621274471,-0.5657881498336792,0.4267965853214264],[-0.24394430220127106,-0.21697509288787842,-0.24326494336128235,0.23378749191761017,0.3263794779777527,-0.009482739493250847,0.12480467557907104,-0.4662281274795532,-0.12700490653514862,-0.2146160751581192,-0.596324622631073,0.5299250483512878],[-0.423810213804245,0.3620932102203369,-0.2952471375465393,-0.7695063352584839,-0.19449873268604279,0.376666396856308,-0.4774608314037323,-1.0185728073120117,0.11856668442487717,0.138443723320961,0.08565857261419296,0.5067021250724792],[-0.054803576320409775,-0.13763396441936493,-0.025226516649127007,-0.14831358194351196,-0.018074583262205124,-0.0014961286215111613,-0.30331525206565857,-0.6296080946922302,0.12250559031963348,-0.316988080739975,-0.6904335021972656,0.38159188628196716],[0.39687761664390564,-0.21007299423217773,-0.12051209062337875,-0.021566852927207947,0.08857668191194534,0.06889286637306213,-0.3877504765987396,-0.6859279274940491,1.4773995876312256,0.381311297416687,-0.5456095933914185,-0.20436641573905945],[-0.23212626576423645,-0.2989882528781891,0.017614226788282394,0.11165768653154373,0.08942623436450958,0.3363311290740967,0.04988055303692818,0.15650296211242676,0.6822873950004578,-0.48811548948287964,0.0896681472659111,-0.2955734133720398],[-0.8509382009506226,0.026204848662018776,0.9016372561454773,-0.25759753584861755,-0.4537661075592041,-0.035841893404722214,0.055843643844127655,-0.7366850972175598,0.27929797768592834,-0.38246414065361023,-1.8709219694137573,-0.46484091877937317],[0.21774986386299133,0.11103901267051697,-0.18208393454551697,-0.6785389184951782,-0.06790569424629211,-0.3150133192539215,-0.3222144544124603,0.04365704581141472,0.8254184126853943,0.722925066947937,-0.7598105669021606,0.21809513866901398],[0.5295419692993164,0.3956979513168335,-0.1404050886631012,0.08849414438009262,-0.15742546319961548,-0.49461624026298523,-0.08599399775266647,0.605100691318512,-1.1755388975143433,0.295387327671051,1.5386462211608887,-0.33327966928482056],[0.5049959421157837,-0.11333870142698288,0.36242789030075073,0.08967867493629456,0.16464197635650635,-0.2507458031177521,-0.08560331165790558,-0.17806163430213928,0.372886598110199,0.3444376587867737,0.5272627472877502,-0.21065765619277954],[-0.31660008430480957,0.15284058451652527,0.043429117649793625,0.1899406611919403,-0.17620231211185455,0.3627617359161377,7.259876292664558e-05,0.5560571551322937,-0.21471498906612396,-0.4608548581600189,0.43040940165519714,-0.4889822006225586],[-0.02057812549173832,-0.47572559118270874,-0.36353570222854614,0.1983480155467987,0.28057861328125,0.35616758465766907,0.15346737205982208,-0.388286292552948,-0.2077484428882599,-0.08274151384830475,0.0924752801656723,0.07089851796627045],[-0.049014367163181305,0.04546681046485901,-0.30895960330963135,0.18070678412914276,0.2998470664024353,0.09766996651887894,0.22879430651664734,0.06351076811552048,0.27876442670822144,-0.2633143663406372,-0.21389853954315186,0.18817369639873505],[-0.1377134472131729,-0.20533733069896698,-0.21474377810955048,0.26536479592323303,0.28168565034866333,0.3486495018005371,0.1394052505493164,-0.17728343605995178,-0.8033609986305237,0.5792309641838074,0.9403063058853149,0.12508229911327362],[-0.07329010218381882,-0.3537124991416931,-0.25415340065956116,-0.20776374638080597,0.2693709433078766,0.09170812368392944,0.03500119224190712,-0.2890268564224243,0.35059091448783875,0.28922611474990845,0.2167971134185791,0.1033705323934555],[0.1500997245311737,0.7332441210746765,0.5050452947616577,-0.5780220031738281,-0.30219322443008423,-0.19428813457489014,-0.266285240650177,0.33419936895370483,0.30192551016807556,0.28522080183029175,-0.8499810695648193,-0.4689091444015503],[-0.49388986825942993,-0.030680159106850624,-0.22799010574817657,-0.0724138617515564,-0.07760684937238693,-0.1046726256608963,0.29839760065078735,-0.4742558002471924,-0.036901477724313736,-0.16959421336650848,0.21240217983722687,0.1158391460776329],[0.13697776198387146,0.3900912404060364,0.38631635904312134,-0.3322228193283081,-0.4450295865535736,-0.12625493109226227,-0.5201511979103088,0.4844408333301544,-0.14300274848937988,0.4672994315624237,-0.16208040714263916,0.14191438257694244],[-1.2581957578659058,-0.7618154883384705,-0.15468358993530273,0.2202838659286499,0.36652296781539917,0.7777225375175476,0.23501260578632355,-0.20683901011943817,0.7448988556861877,-2.022608518600464,-1.4436171054840088,0.3187468349933624],[-0.8206184506416321,-0.7963858246803284,-0.23365230858325958,0.7640836834907532,0.6618014574050903,0.16586464643478394,0.5200289487838745,-0.041243329644203186,-0.5804944634437561,-0.588830292224884,0.3311495780944824,0.9633122682571411]],"bih":[0.45611512660980225,0.10760129243135452,0.4148311913013458,0.2821849286556244,0.7450552582740784,0.6279405355453491,0.4937297999858856,0.256735622882843,0.40334323048591614,0.28258585929870605,-0.2723470628261566,0.5009013414382935,-1.30501127243042,-0.5753663182258606,-0.6181552410125732,-0.6759420037269592,-1.3472833633422852,-0.9143332242965698,-0.41032031178474426,-0.6210911870002747,-0.04871470853686333,0.1317022293806076,-0.9756689071655273,-0.1845484972000122,0.4705183506011963,0.17242419719696045,0.39510077238082886,-0.03914525359869003,-0.4554201662540436,-0.23197712004184723,-0.05840557813644409,0.673666775226593,-0.059116873890161514,-0.13811399042606354,1.2917587757110596,-0.4819573163986206],"bhh":[0.3708922863006592,0.5408216714859009,0.2602674067020416,0.4869749844074249,0.3737591803073883,0.14499755203723907,0.27231931686401367,0.449175626039505,0.4273886978626251,0.09643416106700897,-0.3415951430797577,0.07757703214883804,-1.1503793001174927,-0.6789469122886658,-0.701225996017456,-0.793448269367218,-0.9363594651222229,-0.6954178214073181,-0.4401392936706543,-0.9253203272819519,0.1337728351354599,0.14915041625499725,-0.6805620193481445,-0.28845423460006714,0.527564525604248,0.17422562837600708,0.4595198631286621,-0.5195118188858032,-0.7562094926834106,-0.5522788166999817,-0.47401610016822815,0.5967994928359985,-0.44414258003234863,0.06894365698099136,0.3178020715713501,-0.6696890592575073],"wout":[-1.4051789045333862,0.037948060780763626,-0.6171053647994995,0.08155510574579239,0.17040526866912842,0.7269085049629211,-0.05445476248860359,-1.9212770462036133,1.603592872619629,0.35874077677726746,-3.4372503757476807,0.9957349896430969],"bout":0.07281811535358429}};
if (typeof module !== 'undefined') module.exports = globalThis.TapEarWeights;

</script>
<script>
(() => {
'use strict';
const board = {"format":"drfrankenstein-volume","version":1,"payload":{"kind":"robot_live","robot":{"body":"frankenbolt_live","genome_sha256":"089880a5ebba54db437c01c5e364ff844389e29c7f297efece6421b9420789b6","inputs":{"x_m":"m","beat":"flag","knocks":"ms[]","recording":"xyz[]"},"outputs":{"drive_mps":"m/s"},"tick_ms":200,"frame":"arena"},"organs":[{"id":"pulse","part":"adaptive_clock","params":{"mode":"position"},"inputs":{"beat":"@beat"}},{"id":"field","part":"tap_ear","inputs":{"rows":"@recording"}},{"id":"ear","part":"knock_ear","inputs":{"phrase":"@knocks","sensor":"field.detection"},"params":{"lessons":{"here":[[0,250,500,750],[0,250,500,750],[0,500,750,1000],[0,250,750,1000]],"stop":[[0,250,1450,1700],[0,250,500,1700],[0,500,1700,1950],[0,250,1700,1950]],"again":[[0,1200,1800,2050],[0,250,1450,2050],[0,1450,2050,2300],[0,250,2050,2300]],"me":[[0,250,850,1450],[0,600,850,1450],[0,850,1450,2050],[0,600,1450,2050]]}}},{"id":"stop","part":"word_is","params":{"label":"stop"},"inputs":{"word":"ear.word"}},{"id":"here","part":"word_is","params":{"label":"here"},"inputs":{"word":"ear.word"}}],"bridges":{"x_m":"@x_m","beat":"@beat","signal_2":"pulse.tick","signal_3":"stop.match","signal_4":"here.match"},"program":{"version":1,"names":["root/@x_m","root/@beat","root/@signal_2","root/@signal_3","root/@signal_4","root/park/reverse","root/edge/negative","root/edge/from_low","root/edge/from_high","root/edge/lo","root/edge/hi","root/edge/below","root/edge/above","root/edge/low","root/edge/high","root/heading/reverse","root/push/sign","root/push/drive","root/brake/drive","root/roll/speed"],"depth":2,"inputs":{"x_m":[0,"scalar"],"beat":[1,"flag"],"signal_2":[2,"flag"],"signal_3":[3,"flag"],"signal_4":[4,"flag"]},"outputs":{"drive_mps":[19,"scalar"]},"steps":[[5,"latch",[[5,1,false],[3,0,false],[4,0,false]]],[6,"half",[[0,0,"0"]]],[7,"add",[[0,0,"0"],[-1,0,"-19/50"]]],[8,"add",[[6,0,"0"],[-1,0,"121/50"]]],[9,"threshold",[[7,0,"0"],[-1,0,"0"],[-1,0,"1"]]],[10,"threshold",[[8,0,"0"],[-1,0,"0"],[-1,0,"1"]]],[11,"add",[[9,0,"0"],[-1,0,"-1"]]],[12,"add",[[10,0,"0"],[-1,0,"-1"]]],[13,"nonzero",[[11,0,"0"]]],[14,"nonzero",[[12,0,"0"]]],[15,"latch",[[15,1,false],[14,0,false],[13,0,false]]],[16,"select",[[15,0,false],[-1,0,"-1"],[-1,0,"1"]]],[17,"select",[[2,0,false],[16,0,"0"],[-1,0,"0"]]],[18,"select",[[5,0,false],[-1,0,"0"],[17,0,"0"]]],[19,"mul",[[18,0,"0"],[-1,0,"18/25"]]]]},"seed":{"version":1,"names":["root/@open","root/c0","root/c1","root/c2","root/c3","root/square","root/sum","root/lamp"],"depth":2,"inputs":{"open":[0,"flag"]},"outputs":{"flash":[7,"scalar"]},"steps":[[1,"half",[[4,1,"-1"]]],[2,"add",[[1,1,"0"],[-1,0,"0"]]],[3,"add",[[2,1,"0"],[-1,0,"0"]]],[5,"mul",[[1,0,"0"],[1,0,"0"]]],[4,"select",[[0,0,false],[-1,0,"0"],[3,1,"0"]]],[6,"add",[[5,0,"0"],[1,0,"0"]]],[7,"mul",[[6,0,"0"],[-1,0,"1/2"]]]]},"cases":[{"name":"hear_while_folding","ticks":113,"default":{"x_m":1,"beat":false},"at":{"0":{"beat":true},"8":{"beat":true},"16":{"beat":true},"24":{"beat":true},"36":{"beat":true},"39":{"knocks":[0,250,500,1700,1950]},"48":{"beat":true},"57":{"knocks":[0,250,500,750,1000]},"60":{"beat":true},"72":{"beat":true},"84":{"beat":true},"92":{"beat":true},"100":{"beat":true},"108":{"beat":true}},"checks":[{"tick":0,"port":"drive_mps","equals":0.72},{"tick":39,"port":"trace.ear.word","equals":"stop"},{"tick":40,"port":"trace.pulse.tick","equals":true},{"tick":40,"port":"drive_mps","equals":0},{"tick":49,"port":"trace.pulse.cells","equals":6},{"tick":57,"port":"trace.ear.word","equals":"here"},{"tick":60,"port":"drive_mps","equals":0.72},{"tick":101,"port":"trace.pulse.cells","equals":4},{"tick":108,"port":"drive_mps","equals":0.72}]}],"references":{"engine.mjs":"8aa4b8af947d045de1d38a06f3b9b0da308364a78b241d21dc1619e811c39414","robot_live.mjs":"443f0c3a4e1a4cb53a8d81ba449c03a46f94053616063dbf486ad7b0a52d9d4a","../docs/frankenbolt/parts.js":"4786e23eba90ee8e851809285f239a9e708fd943c3e522cecd4b29ffe28a9dfa","../docs/frankenbolt/live.js":"644bf955d654b9c716d0b163f384142dbd6710da366854fccd65e5af341f85a7","../docs/frankenbolt/listening.js":"447e4194ed83297d2c554e1063da148235434cd02e6e08e457df0f44cf3cb4dc","../docs/bolt/tapear.js":"a669ec7b472421ecfa33f344d0316bf3f6bda4dc5a880b080d3caeca17f2af84","../docs/bolt/tapear-weights.js":"3cc67a68a28c0ef6e094d5bae7419a56d179909331f736c532ae028d485df978"}},"sha256":"af1f61b67bb270f89737169f82634fad088ca1158c1ae441bcc6ce17d975349c"}
;
const K=Knocks, Tap=TapEar, weights=TapEarWeights;
const assert={ok(test,msg){if(!test)throw Error(msg)}};
const ops = {
  copy: x => x,
  add: (a, b) => a + b,
  mul: (a, b) => a * b,
  half: x => -x,
  clip: (x, limit) => Math.max(-limit, Math.min(limit, x)),
  threshold: (x, limit, power) => x >= limit ? power : x <= -limit ? -power : 0,
  select: (flag, a, b) => flag ? a : b,
  nonzero: x => x !== 0,
  latch: (previous, set, reset) => !reset && (set || previous),
};

function number(value) {
  if (typeof value === 'boolean') return value;
  const [numerator, denominator = '1'] = value.split('/');
  const n = Number(numerator), d = Number(denominator);
  if (!Number.isFinite(n) || !Number.isFinite(d) || d === 0) {
    throw new Error(`Rational outside JavaScript Number range: ${value}`);
  }
  return n / d;
}

function prepare(program, timeline) {
  if (program.version !== 1) throw new Error('Unsupported compiled schedule version');
  return {
    width: program.names.length,
    depth: program.depth,
    outputs: Object.values(program.outputs).map(([slot]) => slot),
    steps: program.steps.map(([dest, op, args]) => {
      if (!Object.hasOwn(ops, op)) throw new Error(`Unknown operation ${op}`);
      return [dest, ops[op], args.map(([slot, delay, initial]) => [slot, delay, number(initial)])];
    }),
    timeline: timeline.map(row => row.map(([slot, value]) => [slot, number(value)])),
  };
}

function createStepper({ width, depth, outputs, steps }) {
  const states = Array.from({length: depth}, () => new Array(width));
  let tick = 0;
  let current;
  const read = ([slot, delay, initial]) => {
    if (slot < 0 || tick < delay) return initial;
    return delay ? states[(tick - delay) % depth][slot] : current[slot];
  };
  return row => {
    current = states[tick % depth];
    for (const [slot, value] of row) current[slot] = value;
    for (const [dest, invoke, args] of steps) {
      switch (args.length) {
        case 1: current[dest] = invoke(read(args[0])); break;
        case 2: current[dest] = invoke(read(args[0]), read(args[1])); break;
        case 3: current[dest] = invoke(read(args[0]), read(args[1]), read(args[2])); break;
        default: throw new Error('Unsupported operation arity in schedule');
      }
    }
    tick++;
    return outputs.map(slot => current[slot]);
  };
}


function grow(lessons) {
  const line = new K.Listener();
  assert.ok(lessons && !Array.isArray(lessons) && Object.keys(lessons).length, 'Missing ear lessons');
  for (const [label, rows] of Object.entries(lessons)) {
    assert.ok(label && Array.isArray(rows) && rows.every(r => Array.isArray(r) && r.length === 4));
    const shapes = K.assemble(rows);
    assert.ok(shapes.length === 1 && line.teach(label, shapes[0]), 'Unresolved lesson ' + label);
  }
  return line;
}

function detect(rows) {
  if (!rows.length) return null;
  assert.ok(rows.length >= 2 && rows.every((r,i) =>
    [r.t,r.x,r.y,r.z].every(Number.isFinite) && (!i || r.t > rows[i-1].t)), 'Invalid sensor frame');
  const {p, pulses} = Tap.listen(weights.hard, rows);
  return {p, hard:pulses.map(t => 1000*t), times:rows.map(r => 1000*r.t)};
}

function organ({part, params}, observe) {
  switch (part) {
    case 'adaptive_clock': {
      assert.ok(['position','live','fixed'].includes(params.mode), 'Unknown clock mode');
      const brain = new Franken.Brain(params.mode);
      observe(brain); return ({beat}) => {
        const tick = brain.forecast();
        const surprise = brain.sense(beat);
        return {tick, surprise, cells:brain.ring.body.length, packet:brain.ring.packet(),
                edit:brain.edit, held:brain.held};
      };
    }
    case 'tap_ear': return ({rows}) => ({detection:detect(rows)});
    case 'knock_ear': {
      const ear = grow(params.lessons);
      return ({phrase, sensor}) => {
        const read = ear.hear(phrase);
        let stationary = null, recovered_ms = null;
        if (sensor) {
          const {hard, times, p} = sensor;
          const q = K.strongest(ear.probe(hard, times), p);
          if (q?.score > .2) recovered_ms = q.t;
          stationary = ear.hear(recovered_ms === null ? hard : q.ps).answer;
        }
        return {word:read.answer, peaks:read.peaks, stationary, recovered_ms};
      };
    }
    case 'word_is':
      assert.ok(typeof params.label === 'string' && params.label.length);
      return ({word}) => ({match:word === params.label});
    default: throw Error('Unknown organ ' + part);
  }
}

function instantiate(payload, observe) {
  const organs = payload.organs.map(g => ({...g, run:organ(g, observe)}));

  const program = prepare(payload.program, []);
  for (const name of ['park','heading']) {
    const slot = payload.program.names.indexOf('root/'+name+'/reverse');
    assert.ok(slot >= 0, 'Missing display slot '+name);
    program.outputs.push(slot);
  }
  const motor = createStepper(program);
  return frame => {
    const {x_m, beat, knocks=[], recording=[]} = frame;
    assert.ok(Number.isFinite(x_m) && typeof beat === 'boolean' &&
      Array.isArray(knocks) && Array.isArray(recording) &&
      Object.keys(frame).every(k => ['x_m','beat','knocks','recording'].includes(k)), 'Invalid observation');
    assert.ok(knocks.every((t,i) => Number.isFinite(t) && (!i || t > knocks[i-1])) &&
      (!knocks.length || knocks.at(-1)-knocks[0] <= 4200), 'Expected one ordered phrase within 4200 ms');
    const signals = new Map([['@x_m',x_m],['@beat',beat],['@knocks',knocks],['@recording',recording]]);
    const trace = Object.create(null);
    for (const {id, inputs, run} of organs) {
      const result = run(Object.fromEntries(Object.entries(inputs).map(([k,source]) =>
        [k, typeof source === 'string' ? signals.get(source) : source])));
      trace[id] = result;
      for (const [k,v] of Object.entries(result)) signals.set(id+'.'+k, v);
    }
    const [drive_mps, parked, reverse] = motor(Object.entries(payload.bridges).map(([port,source]) =>
      [payload.program.inputs[port][0], signals.get(source)]));
    assert.ok(Number.isFinite(drive_mps), 'Invalid motor output');
    return {drive_mps, trace, parked, reverse};
  };
}


// Display taps read existing slots. Only drive_mps goes to the rolling twin.
window.CompiledTwin = class {
  constructor() {
    this.twin = FrankenParts.createTwin({start:[.32,.825]});
    this.dir = 1;
    this.knocks = [];
    this.step = instantiate(board.payload, brain => { this.brain = brain; });
    for (const button of document.querySelectorAll('[data-word]')) {
      button.onclick = () => {
        const word = button.dataset.word;
        this.knocks = K.example(K.words[word]).slice(0, -1);
        document.getElementById('heard').textContent = 'Queued “'+word+'” for the next tick';
        if (!playing) tick();
      };
    }
  }
  tick(beat) {
    const {drive_mps:drive, trace, parked, reverse} = this.step({
      x_m:this.twin.observe().position[0], beat, knocks:this.knocks
    });
    this.knocks = [];
    this.dir = reverse ? -1 : 1;
    const cmd = {speed:Math.abs(drive),heading:drive < 0 ? Math.PI : 0};
    for (let j=0;j<40;j++) this.twin.step(cmd);
    const obs=this.twin.observe(), p=trace.pulse, b=this.brain;
    if (trace.ear.word) this.lastWord=trace.ear.word;
    document.getElementById('heard').textContent =
      (parked?'Parked':'Free to roll')+' · '+(this.lastWord?'Heard “'+this.lastWord+'”':'Listening');
    return {t:b.t,beat,pred:p.tick,surprise:p.surprise,edit:p.edit,hold:p.held,gap:b.gap,
      repeat:b.repeat,plan:b.plan,n:p.cells,packet:p.packet,x:obs.position[0],
      velocity:obs.velocity[0],drive,parked,word:trace.ear.word};
  }
};

})();
</script>
<script>
'use strict';
const $=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d');
ctx.scale(2,2);
const P=Pyro.kit(ctx), tint=Pyro.tint;
const label=(s,x,y,size=21,align='left')=>P.label(s,x,y,{size,align,bold:true});
const buttons=[...document.querySelectorAll('[data-n]')];
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let world,lamp,rows,r,hits,count,wrong,playing,then,news,notes,editAt,oldBody;
function note(msg){
  notes.unshift([r.t,msg]); notes.length=Math.min(4,notes.length);
  $('events').replaceChildren(...notes.map(([t,text])=>{
    const li=document.createElement('li'), num=document.createElement('b');
    num.textContent=t;li.append(num,text);return li;
  }));
}
function tell(stage,title,reason){
  $('state').textContent=stage; $('title').textContent=title; $('reason').textContent=reason;
  news=r.t;
}
function controls(){
  $('auto').setAttribute('aria-pressed',String(lamp.auto));
  for(const b of buttons)b.setAttribute('aria-pressed',String(!lamp.auto&&+b.dataset.n===lamp.interval));
  $('skip').disabled=lamp.skip;
  $('skip').textContent=lamp.skip?'Skipping…':'Skip one';
  $('source').textContent=lamp.auto?'Auto · 8 → 12 → 8 ticks. Try skipping a flash, or take over the rhythm.':'One flash every '+lamp.interval+' ticks. The ball only sees the flashes.';
  if(lamp.auto && lamp.shifted)$('source').textContent='Flashes at 1, 9 and 17. Back to Auto at tick 24. Watch the detector move at 49.';
}
function tick(){
  const b=world.brain,t=b.t+1;
  if(lamp.shifted && t===24){
    if(lamp.auto)lamp.next=t;
    lamp.shifted=false;
    controls();
  }
  const skip=lamp.skip && t===lamp.next;
  const prior=b.ring.body.map(({id,x,y})=>({id,x,y}));
  r=world.tick(lamp.sample(t));
  rows.push(r);if(rows.length>32)rows.shift();
  count+=+r.beat;hits+=+(r.beat&&r.pred);wrong+=+(r.pred&&!r.beat);
  $('score').textContent=hits+' of '+count+'   ·   '+wrong+' extra '+(window.CompiledTwin?'predictions':'pushes');
  if(t===0){
    note(r.beat?'Four cells. The first push lands.':'The first push comes before the beacon.');
    tell('Following the beacon','Two laps per push','Watch the sign flip on the left. Only a positive return to A drives the ball.');
  }
  if(skip)note('The beacon skipped a flash.');
  if(r.surprise){
    note(r.pred?'Prediction without a flash.':'Flash without a prediction.');
    tell('Surprise',r.pred?'An empty beat':'An unexpected flash','One error opens the growth gate. Frankenbolt waits for two equal gaps before changing shape.');
  }
  if(r.plan && r.plan.at===t){
    note('Two gaps of '+r.gap+'. Edit requested.');
    tell('Evidence','Two gaps of '+r.gap,'The next safe step can change the return path.');
  }
  if(r.edit){
    const e=r.edit;
    editAt=t;oldBody=prior;
    const desc=e.to>e.from?'Extended':e.to<e.from?'Tucked in':'Kept';
    note(desc+' · '+e.from+' → '+e.to+' cells. Pulse on '+e.after.id+'. Detector on '+e.join.path[0]+'.');
    tell('Live edit',e.join.flip?'Reversed the loop':desc+' the loop',
      'Pulse on '+e.after.id+'. The seam is now '+e.join.seam+'. No pause. Route '+e.join.path.split('').join(' → ')+'.');
  }
  if(r.hold && !rows.at(-2)?.hold){
    note('Waiting '+(b.hold+1)+' ticks for phase.');
  }
  if((t-news>=9 || (r.beat && r.pred && !b.error && !r.plan && !r.edit && !r.hold && t-news>=4)) && r.beat&&r.pred){
    tell('In step',r.parked?'The clock is still listening':'A push on the beat','One pulse is circulating through '+r.n+' cells. Change the beacon to see whether it can keep up.');
  }
  if(lamp.auto && t===132)note('The automatic changes are complete.');
  if(skip)controls();
  if(r.word)note('Heard “'+r.word+'”. '+(r.parked?'Brake on.':'Free to roll.'));
  canvas.setAttribute('aria-label','Tick '+t+', '+r.n+' cells, pulse on '+r.packet.id+', '+(r.parked?'parked':r.drive?'push':'coast')+', '+(r.beat?'flash':'dark'));
  then=performance.now();
  draw(playing&&!reduced?0:1);
}
function rays(x,y,d,n=12){
  for(let i=0;i<n;i++){
    const u=Math.cos(i*2*Math.PI/n),v=Math.sin(i*2*Math.PI/n);
    P.seg(x+u*d,y+v*d,x+u*(d+8+i%3*3),y+v*(d+8+i%3*3),{w:2});
  }
}
function light(x,y,on,name,col){
  if(on){P.smudge(x,y,52,52,{tint:col,a:.5});rays(x,y,32);}
  P.ball(x,y,24,{wash:tint(col,on?.86:.06),seed:25});
  if(on)P.knot(x,y,7);
  label(name,x,y+60,22,'center');
}
function pos(c,n){
  return [228+(c.x-(n/2-1)/2)*Math.min(118,232/(n/2-1)),177+(c.y-.5)*122];
}
function lens(progress){
  const body=world.brain.ring.body;
  const f=reduced || !playing ? 1 : Math.min(1,.38+(r.t-editAt+Math.max(0,progress))*.32);
  const pts=body.map(c=>{
    const p=pos(c,body.length);
    if(f>=1)return p;
    const prior=pos(oldBody.find(o=>o.id===c.id)??oldBody[oldBody.length/2-1+c.y],oldBody.length);
    return p.map((a,i)=>prior[i]*(1-f)+a*f);
  });
  P.circle(228,177,166,{w:2,seed:55,wash:tint('ochre',.08)});
  P.circle(228,177,159,{w:1,a:.6,seed:88});
  for(let i=0;i<12;i++){
    const u=i*Math.PI/6;
    P.knot(228+162*Math.cos(u),177+162*Math.sin(u),2.2);
  }
  const seam=world.brain.ring.exitSeam?0:pts.length-1;
  const rad=r.n===8?20:25;
  for(let i=0;i<pts.length;i++){
    const a=pts[i],b=pts[(i+1)%pts.length];
    if(Math.hypot(a[0]-b[0],a[1]-b[1])<1)continue;
    P.tube([a,b],6,{seed:33+i});
    const mix=x=>a.map((v,j)=>v+x*(b[j]-v));
    if(i!==seam)P.arrow(...mix(.39),...mix(.61),{w:1.6});
    else {
      ctx.save();
      ctx.translate(...mix(.5));
      ctx.rotate(Math.atan2(b[1]-a[1],b[0]-a[0]));
      for(const j of [-7,0,7])P.seg(j-5,-12,j+5,12,{w:2.4});
      ctx.restore();
    }
  }
  pts.map((_,i)=>i).sort((a,b)=>Math.abs(body[a].v)-Math.abs(body[b].v)).forEach(i=>{
    const [x,y]=pts[i];
    const c=body[i], tone=c.v>0?'ember':'ash';
    if(c.v){
      P.smudge(x,y,45,45,{tint:tone,a:.6});
      P.circle(x,y,rad+5,{w:2});
    }
    P.ball(x,y,rad,{seed:c.id.charCodeAt(0),wash:c.v?tint(tone,.76):undefined});
    label(c.v?(c.v>0?'+':'−'):c.id,x,y+8,c.v?32:21,'center');
    if(c.v)label(c.id,x,y+(c.y?48:-37),19,'center');
  });
  label(r.n+' cells',228,316,22,'center');
}
function bolt(x,y,rotation){
  P.smudge(x,y+24,47,10,{a:.42});
  if(r.drive)P.smudge(x,y,48,42,{tint:'ember',a:.55});
  P.ball(x,y,28,{seed:58,wash:tint('ash',.14)});
  ctx.save();ctx.translate(x,y);ctx.rotate(rotation);
  P.curve([[-27,0],[-13,-11],[13,-11],[27,0]],{w:2});
  for(let i=-2;i<=2;i++)P.seg(7*i-2,-12+Math.abs(i)*2,7*i+2,-4+Math.abs(i)*2);
  P.circle(0,0,23,{a:.44});ctx.restore();
  P.ball(x-11,y+4,6);P.ball(x+10,y+4,6);
  for(const i of [-1,1])P.knot(x+10*i+2*world.dir,y+4,3);
  if(r.drive)P.arrow(x+world.dir*37,y,x+world.dir*68,y,{w:2.5});
}
function draw(f){
  P.ground(820,560,12);lens(f);
  label('Tick '+r.t,608,48,29,'center');
  light(512,121,r.beat,'Beacon','ash');light(704,121,!!r.drive,'Push','ember');
  P.seg(446,208,776,208,{a:.4});
  label(r.parked?'Parked':r.hold?'Holding phase':r.surprise?'Surprise':r.edit?'Refolding':r.pred?'In step':'Coasting',608,247,28,'center');
  label('Latest gap  ·  '+(r.gap??'—')+' ticks',608,288,21,'center');
  label('Ring period  ·  '+(r.n*2)+' ticks',608,319,21,'center');
  for(let i=0;i<2;i++)P.seg(35,398+i*6,785,398+i*6,{w:1.4});
  for(let i=0;i<=28;i++)P.seg(35+i*750/28,403,31+i*750/28,411,{a:.54});
  const old=rows.at(-2)?.x??r.x, x=old+(r.x-old)*f;
  bolt(35+750*x/2.8,369,x/.036);
  label('Beacon',26,462);label('Push',26,505);
  for(let i=0;i<32;i++){
    const row=rows[rows.length-32+i], px=139+20.4*i;
    if(row?.surprise){
      P.seg(px-5,523,px+5,533,{w:2});P.seg(px+5,523,px-5,533,{w:2});
    }
    if(row?.parked&&row.pred)P.circle(px,499,8,{w:2});
    for(const [name,y,tone] of [['beat',456,'ash'],['drive',499,'ember']]){
      if(row?.[name]) P.ball(px,y,8,{wash:tint(tone,.75)});
      else P.knot(px,y,1.8,row?.hold?.95:.33);
    }
    if(row?.edit) P.seg(px,440,px,514,{w:2});
  }
  label('×  miss',26,540,17);
}
function play(on){
  playing=on;then=performance.now();$('pause').textContent=on?'Pause':'Play';
  if(!on)draw(1);
}
function restart(on,shifted=false){
  world=window.CompiledTwin?new CompiledTwin():new Franken.World('position');lamp=new Franken.Lamp();
  if(shifted){lamp.next=1;lamp.shifted=true}
  rows=[];notes=[];hits=count=wrong=0;editAt=-20;
  controls();tick();play(on);
}
$('pause').onclick=()=>play(!playing);
$('step').onclick=()=>{play(false);tick()};
$('restart').onclick=()=>restart(true);
$('shift').onclick=()=>restart(true,true);
$('skip').onclick=()=>{lamp.skip=true;controls()};
for(const b of buttons)b.onclick=()=>{lamp.set(+b.dataset.n,r.t);controls()};
$('auto').onclick=()=>{lamp.set(r.t>=24&&r.t<84?12:8,r.t);lamp.auto=true;controls()};
function loop(now){
  if(playing){
    const f=(now-then)/+$('speed').value;
    if(f>=1) tick();
    else if(!reduced && f>=0)draw(f);
  }
  requestAnimationFrame(loop);
}
restart(!reduced);requestAnimationFrame(loop);

</script>
<script data-pin="#stage">
/* Keeps a page's animated or interactive part in view while the text and controls scroll (owner, 2026-12-08).
   Usage: <script src="../style/pin.js" data-pin="#stage, #other"><\/script> at the end of <body>.
   When the reader scrolls past a listed element, it moves to a smaller floating pane in the bottom-right corner
   (resized, not scaled, so pages that size their canvas from its box redraw it sharp), still running and clickable, and goes back into the page when its place scrolls into view again.
   If several are listed, only the one the reader passed last is pinned. The pane has a button to put it away. */
(function () {
  var script = document.currentScript;
  var css = document.createElement('style');
  css.textContent =
    '.cc-pinned{position:fixed!important;right:12px;bottom:12px;top:auto!important;left:auto!important;z-index:900;' +
    'margin:0!important;max-width:none!important;box-shadow:0 8px 28px rgba(0,0,0,.28);border-radius:10px;}' +
    '.cc-unpin{position:fixed;z-index:901;width:28px;height:28px;border-radius:50%;border:1px solid #ddd2bf;background:#fbf8f1;' +
    'color:#7a3b1e;font:600 16px/1 system-ui,sans-serif;cursor:pointer;display:none;padding:0}' +
    '.cc-unpin:hover{background:#7a3b1e;color:#fbf8f1}' +
    '@media (prefers-color-scheme:dark){.cc-unpin{background:#211c16;border-color:#3a3128;color:#d9925f}}';
  document.head.appendChild(css);

  var items = [];
  (script.dataset.pin || '').split(',').forEach(function (q) {
    q = q.trim(); if (!q) return;
    var el = document.querySelector(q); if (!el) return;
    var ph = document.createElement('div'); ph.setAttribute('aria-hidden', 'true'); ph.style.display = 'none';
    el.parentNode.insertBefore(ph, el);
    items.push({ el: el, ph: ph, on: false, off: false, style: '' });
  });
  if (!items.length) return;

  var btn = document.createElement('button');
  btn.className = 'cc-unpin'; btn.type = 'button'; btn.textContent = '×';
  btn.title = 'Put the floating view away'; btn.setAttribute('aria-label', btn.title);
  document.body.appendChild(btn);
  btn.addEventListener('click', function () { items.forEach(function (it) { if (it.on) { it.off = true; unpin(it); } }); btn.style.display = 'none'; });

  function pin(it) {
    var el = it.el, w = el.offsetWidth, h = el.offsetHeight;
    it.style = el.getAttribute('style') || '';
    it.ph.style.cssText = 'display:block;width:' + w + 'px;max-width:100%;height:' + h + 'px';
    var small = innerWidth < 700;
    var k = Math.min(1, (small ? innerWidth * 0.62 : Math.min(460, innerWidth * 0.42)) / w, innerHeight * (small ? 0.34 : 0.45) / h);
    el.style.width = Math.round(w * k) + 'px'; el.style.height = Math.round(h * k) + 'px'; el.style.minHeight = '0';
    el.classList.add('cc-pinned'); it.on = true;
    btn.style.right = (12 + w * k - 14) + 'px'; btn.style.bottom = (12 + h * k - 14) + 'px'; btn.style.display = 'block';
  }
  function unpin(it) {
    it.el.classList.remove('cc-pinned');
    if (it.style) it.el.setAttribute('style', it.style); else it.el.removeAttribute('style');
    it.ph.style.cssText = 'display:none'; it.on = false;
  }
  function update() {
    var want = null;
    items.forEach(function (it) {
      var r = (it.on ? it.ph : it.el).getBoundingClientRect();
      if (r.bottom > innerHeight * 0.25) it.off = false;          // back in view: allow pinning again later
      if (r.height && r.bottom < Math.min(r.height * 0.4, innerHeight * 0.25)) { if (!it.off) want = it; }  // scrolled well past it
      else if (want && r.top < innerHeight && r.bottom > 0) want = null;  // a later one is on screen: no floating view needed
    });
    items.forEach(function (it) { if (it.on && it !== want) unpin(it); });
    if (want && !want.on) pin(want);
    if (!items.some(function (it) { return it.on; })) btn.style.display = 'none';
  }
  var queued = false;
  function onScroll() { if (!queued) { queued = true; requestAnimationFrame(function () { queued = false; update(); }); } }
  addEventListener('scroll', onScroll, { passive: true });
  var lastW = innerWidth, lastH = innerHeight;
  addEventListener('resize', function () { if (innerWidth === lastW && innerHeight === lastH) return; lastW = innerWidth; lastH = innerHeight; items.forEach(function (it) { if (it.on) unpin(it); }); onScroll(); });
  update();
})();

</script>
</body></html>
