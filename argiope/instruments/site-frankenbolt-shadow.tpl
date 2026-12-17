<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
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

*{box-sizing:border-box}body{margin:0;font:16px/1.5 system-ui;background:var(--bg);color:var(--ink)}
main{width:min(1200px,94%);margin:12px auto 70px}
header,.row{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
header{justify-content:space-between;margin-bottom:20px}
h1,h2,p{margin:0 0 10px}h1,h2{font-family:Georgia,serif;font-weight:400}
h1{font-size:clamp(34px,5vw,62px);letter-spacing:-.04em;line-height:1.04}
h2{font-size:27px}small,summary{color:var(--acc);font-weight:650}small{font-size:12px;letter-spacing:.14em;text-transform:uppercase}
.layout{display:grid;grid-template-columns: minmax(0,2fr) minmax(310px,1fr);gap:24px;align-items:start}
#stage{position:sticky;top:8px;background:var(--panel);border-radius:16px;overflow:hidden;border:1px solid var(--line)}
canvas{display:block;width:100%;touch-action:none;cursor:crosshair}
section{padding:18px 0;border-top:1px solid var(--line)}
.pad{padding:12px}button,select{background:var(--panel);border:1px solid var(--dim);color:var(--ink);border-radius:22px;font:inherit;font-weight:550;padding:8px 14px;cursor:pointer}
button:hover{border-color:var(--ember);color:var(--ember)}button.primary{background:var(--acc);color:var(--panel)}
button:disabled{opacity:.5}a{color:var(--acc)}input{accent-color:var(--acc)}input[type=range]{width:100%;margin:12px 0}
output{display:block;font:14px/1.6 ui-monospace,monospace;white-space:pre-wrap}
pre{font-size:13px;overflow:auto}summary{cursor:pointer}aside{min-width:0}label{display:block;margin:10px 0}
@media(max-width:850px){.layout{display:block}#stage{position:relative;top:0;margin-bottom:14px}button,select{font-size:14px;padding:8px 11px}header{margin-bottom:10px}}
#stage.cc-pinned .pad{display:none}#stage.cc-pinned{height:auto!important}
@media(max-width:850px){main{padding-bottom:36vh}button,input,select{scroll-margin-bottom:36vh}}
</style></head><body>
<style id="cc-home-style">.cc-home{display:inline-flex;align-items:center;gap:6px;margin:10px 0 0 12px;padding:5px 12px 5px 10px;border:1px solid #ddd2bf;border-radius:999px;background:#fbf8f1;color:#7a3b1e;font:600 14px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;position:relative;z-index:50}.cc-home:hover{background:#7a3b1e;color:#fbf8f1;border-color:#7a3b1e}.cc-home svg{width:15px;height:15px}@media (prefers-color-scheme:dark){.cc-home{background:#211c16;border-color:#3a3128;color:#d9925f}.cc-home:hover{background:#d9925f;color:#211c16}}</style>
<a class="cc-home" href="../index.html" title="Back to the home page"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5M4 6.5V13.5h3V10h2v3.5h3V6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>Home</a>
<main><header><div><small>Frankenbolt &nbsp; / &nbsp; Organism 01</small><h1>@@AG:fields:h1@@</h1></div>
<a href="compiled.html">Listening board ↗</a></header>
<div class="layout"><div id="stage">
<canvas width="1520" height="1080" aria-label="Two linked habitats with plastic spring clouds. Tap near a ball to cast a shadow."></canvas>
<div class="pad"><div class="row"><button id="reach" class="primary">@@AG:fields:button@@</button><button id="pause">@@AG:fields:button-2@@</button><button id="anatomy">@@AG:fields:button-3@@</button></div>
<output id="event" aria-live="polite"></output></div></div>
<aside>
<div data-material="Living springs">Reach for the pair. Each bond in the live test carries extra strain history. Freeze suspends this layer too.</div>
<section><small>01 &nbsp; Habitat</small><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p@@</p>
<p>@@AG:fields:p-2@@</p>
<details><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-3@@</p></details>
<label>@@AG:fields:label@@ <span id="level"></span><input id="lamp" type="range" min="10" max="90" value="@@AG:initial:lamp@@"></label>
<div class="row"><button id="dim">@@AG:fields:button-4@@</button><button id="interrupt">@@AG:fields:button-5@@</button></div>
<label><input id="freeze" type="checkbox"> Freeze further learning</label>
<label><input id="quiet" type="checkbox"> Remove sensor noise</label>
</section>
<section><small>02 &nbsp; Anatomy</small><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-4@@</p>
<output id="metrics"></output>
<div class="row"><button id="clear">@@AG:fields:button-6@@</button><button id="birth">@@AG:fields:button-7@@</button></div>
</section>
<section><small>03 &nbsp; Genome</small><h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-5@@</p>
<label>@@AG:fields:label-2@@ <select id="gene"><option value="0">@@AG:fields:option@@</option><option value="1">@@AG:fields:option-2@@</option></select></label>
<label>@@AG:fields:label-3@@ <select id="delay"><option value="10">@@AG:fields:option-3@@</option><option value="5">@@AG:fields:option-4@@</option><option value="16">@@AG:fields:option-5@@</option></select></label>
<label><input id="long" type="checkbox"> Keep the shadow through braking in A’s childhood and match its duration in B’s</label>
<button id="grow" class="primary">@@AG:fields:button-8@@ &amp; @@AG:fields:button-9@@</button>
<details><summary>@@AG:fields:summary-2@@</summary><pre id="genes"></pre>
<p>@@AG:fields:p-6@@</p></details>
</section>
<section><small>04 &nbsp; Lineage</small><h2>@@AG:fields:h2-4@@</h2>
<output id="lineage"></output>
<label>@@AG:fields:label-4@@ <span id="time">Live</span><input id="scrub" type="range" min="0" max="0" value="@@AG:initial:scrub@@"></label>
<div class="row"><button id="save">@@AG:fields:button-10@@</button><button id="restore" disabled>@@AG:fields:button-11@@</button><button id="live">@@AG:fields:button-12@@</button></div>
<p>@@AG:fields:p-7@@</p>
<details><summary>@@AG:fields:summary-3@@</summary><p>@@AG:fields:p-8@@</p></details>
</section></aside></div></main>
<script>/* pyro.js: the owner's drawing style for every toy on the site (owner, 2026-12-09: "All toys should have my drawing style").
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
</script><script>// Browser port of hyper_shelf/material.py. One independent volume per physical slice.
// Positions are the toy's sampled sites. Ten packets cover the full 100 ms support.
(function (root) {
'use strict';
const clamp = (x, bound) => Math.min(bound, Math.max(-bound, x));
const relax = -Math.expm1(-.01/.08), write = -Math.expm1(-.01/.4);
class Slice {
  constructor(points, offset = 0) {
    this.offset = offset;
    this.n = points.length;
    this.d2 = points.map(a => Float64Array.from(points, b =>
      (a.x-b.x)**2 + (a.y-b.y)**2 + (a.z-b.z)**2));
    this.bend = new Float64Array(this.n);
    this.rest = new Float64Array(this.n);
    this.sum = new Float64Array(this.n);
    this.mass = new Float64Array(this.n);
    this.packets = Array.from({length:10}, () => ({
      wave:new Float64Array(this.n), shape:new Float64Array(this.n)
    }));
  }
  tick(h) {
    const {n, offset, bend, rest, sum, mass, packets, d2} = this;
    sum.fill(0);
    mass.fill(.25);
    for (let k=0; k<10; k++) {
      const {wave,shape} = packets[k];
      for (let j=0; j<n; j++) {
        const s = shape[j], width = .02 + .01*s;
        const section = 1 - ((.01*(k+1)-.04-.03*s)/width)**2;
        if (section <= 0) continue;
        for (let i=0; i<n; i++) {
          const reach = .65 + .25*(s + Math.abs(bend[i]));
          const overlap = section - d2[j][i]/(reach*reach);
          if (overlap <= 0) continue;
          const weight = .01/width * overlap*overlap;
          sum[i] += weight*wave[j];
          mass[i] += weight;
        }
      }
    }
    const next = packets.pop();
    for (let i=0; i<n; i++) {
      const x = h[offset+i];
      const target = clamp(rest[i]+.75*x+.25*sum[i]/mass[i], 1);
      bend[i] += relax*(target-bend[i]);
      const strain = bend[i]-rest[i];
      const excess = Math.sign(strain)*Math.max(0, Math.abs(strain)-.3);
      rest[i] = clamp(rest[i]+write*Math.abs(x)*excess, .35);
      next.shape[i] = Math.abs(bend[i]);
      next.wave[i] = x;
    }
    packets.unshift(next);
  }
  advance(h, drive) {
    this.tick(h);
    this.tick(h);
    for (let i=0; i<this.n; i++) drive[this.offset+i] = .05*this.bend[i];
  }
  peak() {
    let v = 0;
    for (const x of this.rest) v = Math.max(v, Math.abs(x));
    return v/.35;
  }
}
root.HyperSlice = Slice;
if (typeof module !== 'undefined') module.exports = Slice;
})(globalThis);
</script>
<script>// A material belongs to the physical state, never to the shared checkpoint.
// Consumers add the returned drive before tanh. No readout feeds back into the toy.
(function (root) {
  'use strict';
  let states = new WeakMap(), total = 0, bend = 0, dent = 0;
  const cylinder = p => p.r.map((r,i) => ({
    x:r*Math.cos(p.th[i]), y:r*Math.sin(p.th[i]), z:p.z[i]
  }));
  function slices(slots) {
    return slots.flatMap((p,i) => p ? [new HyperSlice(cylinder(p),i*p.r.length)] : []);
  }
  function columns(d) {
    const out = [];
    for (let a=0, b; a<d.n; a=b) {
      b=a+1;
      while (b<d.n && d.col[b]===d.col[a]) b++;
      const points = Array.from({length:b-a}, (_,i) => ({x:d.x[a+i],y:d.y[a+i],z:d.s[a+i]}));
      out.push(new HyperSlice(points,a));
    }
    return out;
  }
  function eye(d) {
    const p = HyperPlaces.eyes.find(p => p.bias.every((v,i) => Math.abs(v-d.bias[i])<.00002));
    if (!p) throw Error('Unrecognised eye geometry');
    return slices(Array(d.n/p.r.length).fill(p));
  }
  function advance(key,h,make,data) {
    let state = states.get(key);
    if (!state) {
      state = {layers:make(data), drive:new Float64Array(h.length)};
      states.set(key,state);
    }
    for (const layer of state.layers) {
      layer.advance(h,state.drive);
      for (let i=0; i<layer.n; i++) {
        bend += Math.abs(layer.bend[i]);
        dent += Math.abs(layer.rest[i]);
      }
      total += layer.n;
    }
    return state.drive;
  }
  function add(h,u,make,data,scale=1) {
    const d = advance(h,h,make,data);
    for (let i=0; i<h.length; i++) u[i] += scale*d[i];
  }
  function clear() {
    states = new WeakMap();
    total = bend = dent = 0;
  }
  // The radial shelf uses a designed ring per hidden bank. The mean hidden
  // response of the previous pass supplies load, never the decoded answer.
  function radial(model) {
    const n = model.bias.length;
    const points = Array.from({length:n}, (_,i) => ({
      x:.6*Math.cos(2*Math.PI*i/n), y:.6*Math.sin(2*Math.PI*i/n), z:.5
    }));
    return [new HyperSlice(points)];
  }
  root.HyperBench = {
    // At .05 the second invert clock stops cycling. Both sustain .005.
    clock:(h,u,slots) => add(h,u,slices,slots,.1),
    // Stable banks use their own coordinates. Growing organs use one point
    // per cell so that a birth or a death cannot reindex the survivors.
    sites:(key,h,geometry) => advance(key,h,()=>[new HyperSlice(geometry())]),
    bank:(key,h) => advance(key,h,radial,{bias:h}),
    point:(cell,x) => advance(cell,[x],radial,{bias:[x]})[0],
    strip:(h,u,slots) => add(h,u,slices,slots),
    volume:(key,h,slots) => advance(key,h,slices,slots),
    radial:(model,h) => advance(model,h,radial,model),
    eye:(h,u,d) => add(h,u,eye,d),
    ring:(ring,h,d) => advance(ring,h,columns,d),
    // Separate axial spring histories follow the bond indices. Molting only
    // appends bonds, so an added site cannot take over an older spring.
    springs(brain,limit) {
      const keys=brain.strain;
      let owners=states.get(keys);
      if(!owners) states.set(keys,owners=[]);
      for(let i=0;i<keys.length;i++){
        const d=this.point(owners[i]??={},Math.min(1,keys[i]/limit));
        keys[i]*=1-.1*d;
      }
    },
    forget:key => states.delete(key),
    clear
  };
  if (typeof document === 'undefined') return;

  function mount() {
    const host = document.querySelector('[data-material]');
    if (!host) return;
    const label = host.dataset.material;
    const tip = host.textContent;
    // Keep host page button selectors and canvas sizing out of the instrument.
    const ui = host.attachShadow({mode:'open'});
    ui.innerHTML = `
      <style>
        :host{display:block;min-width:0;margin:6px 0;text-align:left}
        section{font:14px/1.35 Georgia,serif;color:#482b19;background:#f5e6c9;border:1px solid #b59870;border-radius:10px;padding:8px 11px}
        header{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
        strong{flex:1;font-size:16px;min-width:100px}
        button{font:inherit;background:#fff8e9;border:1px solid #805236;border-radius:16px;padding:6px 11px;color:inherit;cursor:pointer}
        button:hover,button:focus-visible{background:#61391e;color:#fff8e9}
        .meter{display:grid;grid-template-columns:37px 1fr 42px;gap:7px;align-items:center}
        output{font-variant-numeric:tabular-nums;text-align:right}
        i{height:6px;border-radius:5px;background:#d6c3a1;overflow:hidden}
        b{display:block;height:100%;width:0;background:#526d71}
        #rest{background:#a45229}
        details{margin-top:4px;font-size:13px}summary{cursor:pointer}
      </style>
      <section>
        <header><strong></strong><button type="button">Clear dents</button></header>
        <div class="meter">Bend<i><b id="bend"></b></i><output>–</output></div>
        <div class="meter">Dent<i><b id="rest"></b></i><output>–</output></div>
        <details><summary></summary>Activity bends each point. A strong bend shifts its resting shape and changes the next signal. Bars show mean magnitudes across active points since the last sample, relative to their limits. Clearing releases both and empties delayed signals. Recorded results use the original parts.</details>
      </section>`;
    ui.querySelector('strong').textContent = label;
    ui.querySelector('summary').textContent = tip;
    const bars = ui.querySelectorAll('b'), values = ui.querySelectorAll('output');
    const button = ui.querySelector('button');
    function show(i,x) {
      bars[i].style.width = 100*x+'%';
      values[i].textContent = (100*x).toFixed(1)+'%';
    }
    let timer;
    button.onclick = () => {
      clear(); host.dispatchEvent(new Event("materialclear")); show(0,0); show(1,0);
      button.textContent = 'Cleared';
      clearTimeout(timer);
      timer = setTimeout(()=>button.textContent='Clear dents',800);
    };
    setInterval(() => {
      if (!total) return;
      show(0,bend/total); show(1,dent/(.35*total));
      total = bend = dent = 0;
    },150);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',mount);
  else mount();
})(globalThis);
</script>
<script type="module">const specimens={"boards": [{"format": "field-board-v1", "program": {"version": 1, "names": ["root/@travel", "root/@probe", "root/tissue"], "depth": 1, "inputs": {"travel": [0, "arrow64"], "probe": [1, "arrow64"]}, "outputs": {"response": [2, "arrow64"]}, "steps": [[2, "fly_field_adder", [[0, 0, "0"], [1, 0, "0"]]]]}, "part": {"kernel": "fly_field_adder", "seed": 1, "density": 1, "alpha": 0.5, "weights": {"n": 48, "W": {"i": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47], "j": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 31, 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 24, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 24, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23, 30, 31, 0, 1, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 44, 45, 46, 47, 0, 1, 2, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22, 23, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 45, 46, 47, 0, 1, 2, 3, 4, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 44, 45, 46, 47, 0, 1, 2, 3, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23, 24, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 47, 0, 1, 2, 3, 4, 5, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 26, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 47, 0, 1, 2, 3, 4, 5, 6, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 27, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 0, 1, 2, 3, 4, 5, 6, 7, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 26, 27, 28, 29, 31, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 0, 1, 2, 3, 4, 5, 6, 7, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 29, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 16, 18, 19, 20, 21, 22, 23, 25, 26, 27, 28, 29, 30, 31, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 18, 20, 21, 22, 23, 24, 26, 27, 28, 29, 30, 31, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 20, 21, 22, 23, 24, 25, 27, 28, 29, 30, 31, 32, 36, 39, 40, 41, 42, 43, 44, 45, 46, 47, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 21, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 40, 41, 42, 43, 44, 45, 46, 47, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 17, 18, 22, 23, 24, 25, 26, 27, 29, 30, 31, 32, 33, 34, 35, 36, 40, 41, 42, 43, 44, 45, 46, 47, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 22, 23, 24, 25, 26, 27, 28, 30, 31, 32, 33, 34, 35, 36, 40, 41, 42, 43, 44, 45, 46, 47, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 24, 25, 26, 27, 28, 29, 31, 32, 33, 34, 35, 36, 37, 42, 43, 44, 45, 46, 47, 0, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 42, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 26, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 27, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 27, 28, 29, 30, 31, 32, 33, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 28, 29, 30, 31, 32, 33, 34, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 35, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 30, 31, 32, 33, 34, 35, 36, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 32, 33, 34, 35, 36, 37, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 32, 33, 34, 35, 36, 37, 38, 40, 41, 42, 43, 44, 45, 46, 47, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 32, 33, 34, 35, 36, 37, 38, 39, 41, 42, 43, 44, 45, 46, 47, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 32, 33, 34, 35, 36, 37, 38, 39, 40, 42, 43, 44, 45, 46, 47, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 44, 45, 46, 47, 16, 18, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 45, 46, 47, 16, 17, 18, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 46, 47, 16, 17, 18, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 47, 16, 17, 18, 19, 20, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46], "w": [0.115046, -0.14899, 0.009238, 0.320278, 0.512842, 0.515762, 0.274282, 0.251269, 0.387323, 0.450953, 0.445378, 0.436993, 0.203353, -0.105874, -0.095865, 0.042511, 0.194361, 0.365771, 0.351979, 0.39181, 0.366001, 0.263627, 0.051497, 0.010325, 0.009517, -0.114594, -0.117687, -0.06748, 0.219587, 0.49208, 0.508879, 0.322349, 0.248064, 0.361499, 0.363072, 0.515022, 0.512088, 0.410399, 0.085508, -0.124705, 0.002186, 0.049588, 0.205866, 0.218405, 0.328198, 0.360833, 0.303131, 0.082037, 0.022997, -0.134119, -0.086222, -0.114056, -0.075272, 0.192702, 0.272623, 0.508577, 0.414332, 0.46972, 0.363146, 0.504541, 0.467821, 0.518594, 0.335492, 0.07259, 0.003803, 0.086975, 0.099318, 0.300464, 0.427487, 0.475968, 0.280707, 0.190455, 0.029205, 0.001508, 0.119122, -0.050208, -0.137215, -0.122075, -0.113769, -0.080922, 0.270616, 0.439195, 0.418682, 0.515167, 0.512906, 0.491131, 0.514755, 0.48188, 0.312031, 0.008053, 0.003915, 0.095697, 0.246048, 0.415598, 0.311228, 0.328812, 0.172673, 0.074622, 0.001611, 0.328245, 0.152773, -0.097618, 0.023529, -0.058347, -0.153831, 0.038103, 0.270853, 0.28525, 0.517584, 0.518554, 0.440321, 0.44089, 0.488052, 0.491388, 0.000308, 0.043104, 0.192919, 0.438132, 0.405107, 0.490434, 0.384341, 0.272141, 0.048869, 0.00998, 1.8e-05, 0.508955, 0.48803, 0.192381, -0.145843, -0.091345, -0.013308, -0.099334, 0.124465, 0.189843, 0.514998, 0.481895, 0.312696, 0.25001, 0.22598, 0.394484, 0.000123, 0.034683, 0.275364, 0.313024, 0.488008, 0.466089, 0.393748, 0.133534, 0.031923, 0.000839, 0.502197, 0.509338, 0.334999, -0.053537, -0.137521, -0.129041, -0.130443, -0.092979, -0.046112, 0.282326, 0.444248, 0.506905, 0.481478, 0.383057, 0.45604, 0.002278, 0.097372, 0.123122, 0.317126, 0.366797, 0.362365, 0.192909, 0.102086, 0.021031, 0.000146, 0.2637, 0.319941, 0.501778, 0.27111, 0.13456, -0.047008, -0.117905, -0.052097, -0.130776, 0.037866, 0.312632, 0.498659, 0.50479, 0.285081, 0.274519, 0.004024, 0.013815, 0.161837, 0.319068, 0.408778, 0.362232, 0.30313, 0.150053, 0.021981, 0.001393, 0.238555, 0.243142, 0.401077, 0.447638, 0.350596, 0.217029, -0.092172, -0.091632, -0.016403, -0.135007, 0.085898, 0.355406, 0.457478, 0.423892, 0.340237, 0.001941, 0.031707, 0.145458, 0.270139, 0.324816, 0.361222, 0.250634, 0.105036, 0.028619, 0.372674, 0.35826, 0.46038, 0.420438, 0.345778, 0.248953, -0.069733, -0.132057, 0.115866, -0.129099, -0.058167, 0.211836, 0.295933, 0.513024, 0.474623, 0.02128, 0.027275, 0.11953, 0.233643, 0.303683, 0.379922, 0.297589, 0.188747, 0.088359, 0.433596, 0.358074, 0.352718, 0.513761, 0.512783, 0.512858, 0.272596, 0.057076, -0.141, -0.132894, -0.111523, -0.091886, -0.020121, 0.387185, 0.506674, 0.145665, 0.015567, 0.000108, 0.004317, 0.034426, 0.12172, 0.304347, 0.311257, 0.351186, 0.273505, 0.475916, 0.51309, 0.491135, 0.512199, 0.506211, 0.466617, 0.448628, 0.34216, 0.103638, -0.016257, -0.126531, -0.237563, -0.117261, 0.053218, 0.267447, 0.269295, 0.130194, 0.031809, 0.000204, 0.008855, 0.107418, 0.152934, 0.326689, 0.343116, 0.422595, 0.515231, 0.480111, 0.508932, 0.449042, 0.323274, 0.521249, 0.485271, 0.225874, 0.050343, -0.174212, 0.187988, 0.090063, -0.121338, 0.09859, 0.504511, 0.374289, 0.17785, 0.014326, 0.000545, 4e-05, 0.009422, 0.146814, 0.237631, 0.49409, 0.553069, 0.317163, 0.430683, 0.511853, 0.511125, 0.422028, 0.240254, 0.480072, 0.50002, 0.459431, 0.320262, 0.003622, -0.113293, -0.201097, -0.143998, 0.022447, 0.337209, 0.295833, 0.142596, 0.015555, 0.000371, 0.006653, 0.0275, 0.234648, 0.341489, -0.063572, 0.053377, 0.342258, 0.474988, 0.482751, 0.224925, 0.394232, 0.290541, 0.435658, 0.516854, 0.354597, -0.048107, -0.038997, -0.139203, -0.099446, 0.315152, 0.429263, 0.377414, 0.215466, 0.091255, 0.024346, 0.002778, 3.6e-05, 0.082243, 0.236895, -0.106562, -0.153002, 0.043355, 0.246819, 0.491481, 0.398235, 0.472949, 0.283986, 0.355756, 0.487251, 0.50332, 0.140886, 0.16284, -0.100913, -0.054727, 0.195363, 0.3706, 0.431074, 0.339093, 0.265063, 0.171236, 0.073109, 0.00191, 0.016433, 0.106119, 0.077149, 0.00394, 0.003567, 0.039901, 0.281816, 0.49973, 0.519501, 0.575456, 0.541872, 0.35814, -0.14807, 0.121819, 0.486831, 0.383707, 0.083865, 0.013214, 0.000365, 0.000368, 0.001453, 0.009983, 0.130787, 0.512668, 0.390107, -0.12301, -0.018317, 0.650646, 0.59944, 0.619177, 0.463103, 0.297954, 0.137588, 0.00303, 1.2e-05, 0.031272, 0.144288, 0.345693, 0.474958, 0.351046, 0.092516, 0.006718, 0.028914, 0.252954, 0.575022, 0.529953, 0.588155, 0.579586, -0.143254, -0.142108, 0.113254, 0.471716, 0.366627, 0.071632, 0.002501, 0.078528, 0.306549, 0.340987, -0.004648, 0.485046, 0.486309, 0.610822, 0.531081, 0.409852, 0.315599, 0.041895, 0.002947, 0.003118, 0.046838, 0.214091, 0.581857, 0.392286, 0.165009, 0.01506, 0.000542, 0.000197, 0.062156, 0.323995, 0.283123, 0.592159, 0.588102, 0.083092, -0.14886, -0.125052, 0.00481, 0.324919, 0.506302, 0.233408, 0.050628, 0.001384, 0.016906, 0.089059, 0.504582, 0.345232, 0.391542, 0.410201, 0.594712, 0.611904, 0.611867, 0.590989, 0.349021, 0.151762, 0.036562, 0.002487, 0.000662, 7.5e-05, 0.001487, 0.018811, 0.138642, 0.578355, 0.421049, 0.192286, 0.007384, 0.025879, 0.030452, 0.41116, 0.570514, 0.476577, 0.001971, -0.098781, -0.144165, 0.094172, 0.509991, 0.306108, 0.036808, 0.096506, 0.438518, 0.149951, 0.197769, 0.452696, 0.518425, 0.599756, 0.643884, 0.459571, 0.224863, 0.047327, 0.00188, 0.011584, 0.594358, 0.569576, 0.534639, 0.189676, 0.081155, 0.000222, 0.000952, 0.000696, 0.176951, 0.483009, 0.393903, 0.452585, -0.032683, -0.142146, -0.106577, -0.041907, 0.344596, 0.493367, 0.105905, 0.006735, 0.013788, 0.14622, 0.045532, 0.058994, 0.284931, 0.392952, 0.616317, 0.711438, 0.647829, 0.482189, 0.301067, 0.157855, 0.06383, 0.004938, 0.57771, 0.583794, 0.589071, 0.456042, 0.353312, 0.063718, 0.004186, 0.044677, 0.315211, 0.083768, 0.369365, 0.347815, 0.180032, -0.13925, -0.142765, 0.029669, 0.3783, 0.393805, 0.092704, 3.2e-05, 0.011413, 0.000866, 0.001042, 0.060992, 0.144368, 0.473873, 0.61322, 0.610955, 0.50475, 0.377364, 0.302248, 0.172882, 0.00095, 0.453314, 0.520218, 0.554868, 0.591298, 0.581777, 0.476839, 0.183062, 0.007126, 0.004808, 0.130157, 0.012832, 0.070099, 0.492339, 0.510375, 0.12253, -0.143327, -0.140646, -0.028971, 0.384206, 0.496563, 0.091908, 0.013918, 0.000862, 0.001358, 0.00449, 0.019717, 0.289506, 0.426619, 0.458122, 0.459212, 0.439926, 0.47247, 0.398999, 0.050239, 0.006162, 0.000417, 0.094692, 0.15746, 0.501277, 0.548481, 0.592844, 0.541232, 0.24231, 0.025915, 0.003378, 0.000368, 0.002543, 0.232243, 0.299619, 0.370779, 0.002043, -0.058409, -0.12063, 0.036102, 0.378283, 0.351478, 0.086491, 0.012283, 0.000473, 0.004394, 0.212517, 0.329436, 0.398686, 0.477102, 0.545457, 0.643087, 0.58524, 0.251158, 0.065867, 0.022232, 0.005508, 0.000577, 0.017924, 0.041768, 0.345592, 0.554965, 0.538404, 0.541277, 0.54775, 0.302905, 0.059176, 0.050189, 0.00036, 0.048901, 0.034986, 0.476171, 0.400645, -0.052302, -0.142385, -0.141461, -0.009475, 0.456351, 0.428978, 0.176182, 0.006593, 0.000942, 0.058155, 0.091749, 0.136893, 0.274912, 0.433139, 0.639148, 0.672971, 0.404266, 0.169917, 0.10977, 0.048472, 0.00491, 0.052499, 0.323431, 0.583337, 0.564415, 0.587467, 0.546248, 0.277323, 0.22549, 0.007802, 0.001429, 0.001343, 0.101034, 0.387487, 0.369536, 0.113566, -0.141024, -0.077919, 0.057115, 0.409817, 0.49663, 0.079078, 0.012055, 0.006736, 0.005372, 0.009587, 0.084237, 0.288377, 0.553831, 0.695782, 0.547267, 0.335932, 0.314043, 0.212448, 0.033642, 0.002599, 0.138715, 0.469841, 0.587082, 0.583212, 0.592686, 0.487002, 0.426558, 0.063651, 0.000364, 6.6e-05, 0.009742, 0.006401, 0.090446, 0.498147, 0.414907, 0.00251, -0.096375, -0.139844, 0.138453, 0.427289, 0.266545, 0.06141, 0.000902, 0.000123, 0.010495, 0.131797, 0.41386, 0.618545, 0.558845, 0.402823, 0.430741, 0.354456, 0.081638, 0.002904, 0.088932, 0.24865, 0.369681, 0.585738, 0.561861, 0.535392, 0.234594, 0.016588, 0.016309, 0.13018, 3.2e-05, 0.094348, 0.346921, 0.44622, 0.018135, -0.15141, -0.141789, 0.001098, 0.501931, 0.36849, 0.041803, 0.001772, 4.8e-05, 0.021461, 0.186994, 0.469222, 0.510604, 0.50132, 0.604289, 0.56889, 0.282916, 0.017566, 0.05784, 0.195969, 0.530793, 0.586395, 0.591681, 0.535012, 0.207853, 0.260898, 0.012275, 0.509569, 0.07825, 0.016482, 0.014162, 0.08465, 0.43225, 0.40393, 0.102138, -0.142535, -0.104845, 0.088779, 0.401216, 0.236489, 0.071378, 0.030046, 0.000642, 0.000655, 0.001684, 0.040367, 0.266648, 0.33879, 0.470003, 0.649943, 0.685458, 0.463617, 3.2e-05, 0.00149, 0.040225, 0.290638, 0.47283, 0.533441, 0.551051, 0.302288, 0.422371, 0.053092, 6.3e-05, 0.380558, 0.311838, 0.088565, 0.000894, 0.012276, 0.181547, 0.504922, 0.395288, -0.032707, -0.036273, -0.141605, 0.093776, 0.421341, 0.230928, 0.136189, 0.018859, 0.006571, 5.2e-05, 0.008693, 0.138772, 0.220268, 0.441116, 0.640959, 0.712771, 0.57549, 0.000261, 0.040544, 0.201459, 0.354766, 0.578337, 0.562544, 0.533925, 0.439241, 0.151905, 0.029095, -0.098751, 0.348122, 0.49598, 0.092291, 0.013244, 0.006639, 0.079451, 0.269729, 0.502993, 0.092534, -0.108725, -0.095661, 0.578351, 0.443569, 0.379929, 0.155127, 0.047195, 0.001735, 0.00351, 0.007899, 0.173448, 0.410876, 0.572465, 0.571166, 0.016594, 0.002482, 0.053622, 0.16681, 0.493664, 0.575635, 0.433786, 0.573488, 0.427124, 0.192829, -0.084811, 0.014237, 0.384232, 0.421016, 0.139823, 0.011253, 0.001376, 0.000947, 0.012085, 0.062008, 0.36452, 0.404682, 0.160306, -0.10017, 0.631969, 0.534865, 0.512353, 0.318839, 0.148078, 0.03181, 1.5e-05, 0.067923, 0.248639, 0.44761, 0.517653, 0.156124, 0.545435, 0.563208, 0.241816, 0.072851, 0.001377, 0.001469, 0.069169, 0.393275, 0.575055, 0.368268, 0.225212, -0.146141, -0.132513, -0.056817, 0.165569, 0.438033, 0.475579, 0.470896, 0.463001, 0.324648, 0.422054, 0.473165, 0.327085, 0.16055, -0.042022, -0.134372, 0.323677, 0.54367, 0.579227, 0.330142, 0.098569, 0.001719, 0.002944, 0.124991, 0.391107, 0.57852, 0.469116, 0.184648, 0.025411, -0.145957, 0.029789, 0.321927, 0.514029, 0.499893, 0.466057, 0.267878, 0.322914, 0.366722, 0.417863, 0.30279, 0.077414, -0.148579, 0.251997, 0.281359, 0.313842, 0.568945, 0.447844, 0.101334, 0.007446, 0.000744, 7.6e-05, 0.050019, 0.225551, 0.564949, 0.507662, -0.130902, -0.124062, -0.116189, -0.103971, 0.077982, 0.41579, 0.485773, 0.511309, 0.355896, 0.348945, 0.296461, 0.498934, 0.47097, 0.326268, 0.000852, 0.56606, 0.475649, 0.283709, 0.497291, 0.569474, 0.250142, 0.034413, 0.007232, 0.001067, 0.031572, 0.272336, 0.522367, -0.126538, -0.144234, 0.045269, -0.128408, -0.136592, 0.165372, 0.323198, 0.470756, 0.449902, 0.383832, 0.263323, 0.514127, 0.518066, 0.492755, 0.130328, 0.477305, 0.576962, 0.264422, 0.289339, 0.23947, 0.556722, 0.478979, 0.349237, 0.098787, 0.01109, 0.0002, 0.001055, 0.010526, 0.079294, 0.251988, 0.156747, 0.125233, -0.106004, -0.143664, 0.005948, -0.129393, -0.020014, 0.173613, 0.397289, 0.494977, 0.466561, 0.506832, 0.512547, 0.518745, 0.336895, 0.225093, 0.494614, 0.313465, 0.117195, -0.148647, 0.256093, 0.578757, 0.503656, 0.153264, 0.008642, 0.002755, 0.052097, 0.44974, 0.395822, 0.132821, -0.025662, -0.090341, -0.15012, -0.086698, 0.173402, 0.399813, 0.513997, 0.346634, 0.444494, 0.323242, 0.331313, 0.513399, 0.005, 0.072029, 0.541064, 0.567334, 0.167902, 0.292239, 0.57045, 0.575866, 0.241647, 0.016307, 0.486662, 0.512732, 0.386043, 0.173842, -0.154904, -0.020179, -0.121287, -0.061764, 0.171561, 0.435888, 0.434265, 0.430419, 0.230299, 0.176841, 0.417271, 2e-05, 0.005049, 0.265767, 0.381716, 0.548448, 0.519219, 0.570287, 0.553749, 0.47889, 0.152579, 0.018546, 0.49203, 0.506627, 0.462285, 0.278155, -0.140817, -0.182219, -0.039915, -0.093663, -0.136599, 0.022946, 0.440705, 0.491357, 0.475157, 0.387471, 0.501915, 0.062939, 0.08034, 0.492065, 0.575547, 0.582644, 0.448407, 0.58484, 0.495156, 0.240632, 0.037372, 0.002876, 8.5e-05, 0.483796, 0.473411, 0.51955, 0.459667, 0.022558, -0.037327, -0.115128, -0.099148, -0.045624, -0.197757, 0.079084, 0.248404, 0.468829, 0.523518, 0.516412, 0.00392, 0.00291, 0.255273, 0.482156, 0.5582, 0.170845, 0.20926, 0.427404, 0.580331, 0.312207, 0.067366, 0.013923, 0.324822, 0.258185, 0.35531, 0.437074, 0.400225, 0.37986, 0.2451, -0.00385, -0.158176, -0.009003, -0.053964, 0.213334, 0.392945, 0.513041, 0.50994, 0.000996, 0.098194, 0.275634, 0.567944, 0.319438, 0.058307, -0.026475, 0.24044, 0.559702, 0.421358, 0.219353, 0.00547, 2.3e-05, 0.406713, 0.298855, 0.33455, 0.357197, 0.502141, 0.512687, 0.476876, 0.289481, -0.032216, -0.139426, -0.162214, 0.063573, 0.195366, 0.349764, 0.487809, 0.001558, 0.088724, 0.419653, 0.58389, 0.444965, 0.422088, 0.510473, 0.541134, 0.372191, 0.013347, 0.48449, 0.364808, 0.305259, 0.262567, 0.476898, 0.363412, 0.434421, 0.45825, 0.149939, -0.118737, -0.088009, -0.142418, -0.120428, 0.01823, 0.325539, 0.054054, 0.000122, 0.010759, 0.114063, 0.305081, 0.547219, 0.587873, 0.524176, 0.560671, 0.578812, 0.308793, 0.120933, 0.230948, 0.406363, 0.488892, 0.516561, 0.502973, 0.469499, 0.437283, 0.493689, 0.264681, 0.082405, -0.156887, -0.138516, 0.079123, -0.158278, -0.113471, 0.238741, 0.004999, 0.002319, 0.000675, 0.035702, 0.185777, 0.500994, 0.579178, 0.291854, 0.164043, 0.170438, 0.576126, 0.410356, 0.178086, 0.369863, 0.474758, 0.509128, 0.510054, 0.326628, 0.221585, 0.450471, 0.491349, 0.400684, 0.103795, -0.037381, -0.171071, 0.079646, -0.128626, 0.517008, 0.074926, 0.029054, 0.008451, 0.07859, 0.344279, 0.535425, 0.377238, 0.005653, -0.156319, 0.370801, 0.5712, 0.060427, 0.269667, 0.381764, 0.504383, 0.511641, 0.324806, 0.164871, 0.353199, 0.501461, 0.511733, 0.344778, 0.210512, -0.132675, -0.110829, -0.151079, 0.555786, 0.361622, 0.230766, 0.018417, 0.007806, 0.000918, 0.008157, 0.057075, 0.141399, 0.462925, 0.565438, 0.37244, 0.389117, 0.498964, -0.123987, -0.116499, -0.025997, 0.188498, 0.32258, 0.517355, 0.41024, 0.486333, 0.512533, 0.512856, 0.467827, 0.354386, -0.031133, -0.149277, -0.088956]}, "base": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.00269, 0.00392, 0.00604, 0.00251, -0.00282, -0.00559, -0.00513, -0.00382, -0.00326, -0.00241, -3e-05, 0.00243, 0.00174, -0.00295, -0.00793, -0.00816, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "A": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "isf": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], "sl": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2], "rd": [[-0.095, -0.08124], [-0.05668, -0.11141], [-0.00973, -0.12462], [0.0387, -0.11886], [0.08124, -0.095], [0.11141, -0.05668], [0.12462, -0.00973], [0.11886, 0.0387], [0.095, 0.08124], [0.05668, 0.11141], [0.00973, 0.12462], [-0.0387, 0.11886], [-0.08124, 0.095], [-0.11141, 0.05668], [-0.12462, 0.00973], [-0.11886, -0.0387], [-0.10311, 0.07066], [-0.1223, 0.02583], [-0.12288, -0.02294], [-0.10474, -0.06822], [-0.07066, -0.10311], [-0.02583, -0.1223], [0.02294, -0.12288], [0.06822, -0.10474], [0.10311, -0.07066], [0.1223, -0.02583], [0.12288, 0.02294], [0.10474, 0.06822], [0.07066, 0.10311], [0.02583, 0.1223], [-0.02294, 0.12288], [-0.06822, 0.10474], [-0.06567, 0.10636], [-0.10137, 0.07313], [-0.12164, 0.02877], [-0.12339, -0.01997], [-0.10636, -0.06567], [-0.07313, -0.10137], [-0.02877, -0.12164], [0.01997, -0.12339], [0.06567, -0.10636], [0.10137, -0.07313], [0.12164, -0.02877], [0.12339, 0.01997], [0.10636, 0.06567], [0.07313, 0.10137], [0.02877, 0.12164], [-0.01997, 0.12339]], "fa": [[-0.76002, -0.6499], [-0.45346, -0.89128], [-0.07786, -0.99696], [0.30958, -0.95087], [0.6499, -0.76002], [0.89128, -0.45346], [0.99696, -0.07786], [0.95087, 0.30958], [0.76002, 0.6499], [0.45346, 0.89128], [0.07786, 0.99696], [-0.30958, 0.95087], [-0.6499, 0.76002], [-0.89128, 0.45346], [-0.99696, 0.07786], [-0.95087, -0.30958], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0]], "fb": [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [-0.52537, 0.85087], [-0.81099, 0.58505], [-0.97315, 0.23016], [-0.98716, -0.15976], [-0.85087, -0.52537], [-0.58505, -0.81099], [-0.23016, -0.97315], [0.15976, -0.98716], [0.52537, -0.85087], [0.81099, -0.58505], [0.97315, -0.23016], [0.98716, 0.15976], [0.85087, 0.52537], [0.58505, 0.81099], [0.23016, 0.97315], [-0.15976, 0.98716]]}}, "geometry": {"checkpoint": "6f3cf7eba1776aef27e708876400282176ca90e75d0546d6ee44d3570d6b3a75", "xyz": [[-0.46275320649147034, -0.44482943415641785, 0.5604656934738159], [-0.34807851910591125, -0.5530615448951721, 0.5043768286705017], [-0.0803949311375618, -0.6137884259223938, 0.5325875878334045], [0.1908445507287979, -0.464606910943985, 0.4912644624710083], [0.38728976249694824, -0.3971283733844757, 0.5517034530639648], [0.6026195287704468, -0.28524836897850037, 0.5328176617622375], [0.5456265807151794, -0.06147640198469162, 0.4698192775249481], [0.5919018387794495, 0.24395529925823212, 0.4908253252506256], [0.4525356888771057, 0.4382689297199249, 0.46910399198532104], [0.3374314606189728, 0.4443037509918213, 0.48769524693489075], [0.049090612679719925, 0.5895472764968872, 0.47867316007614136], [-0.2288188338279724, 0.47629669308662415, 0.45787250995635986], [-0.365207314491272, 0.4783395230770111, 0.5928276777267456], [-0.49763405323028564, 0.35520556569099426, 0.46277374029159546], [-0.6419245600700378, 0.03968397155404091, 0.5246058106422424], [-0.582291841506958, -0.1974000185728073, 0.5510179400444031], [-0.5987102389335632, 0.5036354064941406, 1.5945374965667725], [-0.8381906747817993, 0.19454988837242126, 1.5785918235778809], [-0.7467202544212341, -0.16849325597286224, 1.6191550493240356], [-0.7966586351394653, -0.4524278938770294, 1.6487517356872559], [-0.4530104696750641, -0.6793901324272156, 1.6445136070251465], [-0.1834351271390915, -0.8176332712173462, 1.5924766063690186], [0.16877835988998413, -0.7740268707275391, 1.5401225090026855], [0.4210060238838196, -0.6975978016853333, 1.610372543334961], [0.6422341465950012, -0.4668819308280945, 1.5568740367889404], [0.8086953163146973, -0.15787373483181, 1.5615921020507812], [0.8467390537261963, 0.09644737839698792, 1.5489096641540527], [0.7477859854698181, 0.47398534417152405, 1.586377739906311], [0.4627196192741394, 0.6846140027046204, 1.5723010301589966], [0.2500416338443756, 0.7864353060722351, 1.609320878982544], [-0.20848895609378815, 0.7884219884872437, 1.5699272155761719], [-0.4446581304073334, 0.6562135815620422, 1.566192388534546], [-0.35783103108406067, 0.46095404028892517, 2.469141721725464], [-0.4685541093349457, 0.3873215317726135, 2.5352401733398438], [-0.541063666343689, 0.19313541054725647, 2.4731576442718506], [-0.567803144454956, 0.000866815447807312, 2.5305747985839844], [-0.3832321763038635, -0.2729922831058502, 2.47511887550354], [-0.3839273452758789, -0.47887924313545227, 2.4382357597351074], [-0.21763873100280762, -0.6519268155097961, 2.5247561931610107], [0.01937955617904663, -0.5911274552345276, 2.575327157974243], [0.26335006952285767, -0.4784620702266693, 2.5709102153778076], [0.5109460353851318, -0.41038841009140015, 2.4701106548309326], [0.6113885045051575, -0.2022131383419037, 2.39611554145813], [0.6953527927398682, 0.06823310256004333, 2.5254933834075928], [0.4423510432243347, 0.3053494095802307, 2.557103157043457], [0.3823109269142151, 0.48354336619377136, 2.4571008682250977], [0.23727361857891083, 0.58046954870224, 2.4022583961486816], [-0.04348351061344147, 0.5117058753967285, 2.49127197265625]], "B": [[0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394]], "G": [[-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802]], "density": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], "centres": [0.0, 0.4000000059604645, 0.800000011920929, 1.2000000476837158], "reach": 1.6, "width": 0.3}, "material": {"contraction": 0.12, "yield_strain": 0.0002, "plasticity": 0.7, "clearance": 5.0, "diffusion": 3}, "bonds": [[0, 19, 1.1383835388599575], [0, 20, 1.1091769565623653], [1, 20, 1.1519034246129303], [1, 21, 1.1318422023917456], [2, 21, 1.084220796036372], [2, 22, 1.0501858433299598], [3, 23, 1.166045434598642], [4, 22, 1.080172180956126], [4, 23, 1.1009990491914925], [4, 24, 1.039341185629235], [4, 25, 1.1201341465243473], [5, 24, 1.0407937009649832], [5, 25, 1.0569145550265606], [5, 26, 1.1125326706905114], [7, 26, 1.0982909728625305], [7, 27, 1.1302427978138583], [8, 27, 1.1561786313942923], [8, 28, 1.1304128946793452], [9, 28, 1.1179516289986107], [9, 29, 1.1758975470982724], [10, 29, 1.1651225143157404], [10, 30, 1.1387422003965855], [11, 31, 1.1433851678057199], [12, 16, 1.0288761143118617], [12, 30, 1.0370319600085875], [12, 31, 0.9926683600667531], [13, 16, 1.1459219052689713], [14, 17, 1.0832314413088329], [14, 18, 1.119087990961493], [15, 17, 1.1291665194052964], [15, 18, 1.0811055397683276], [15, 19, 1.1471755861640938], [16, 17, 0.3913297856714992], [16, 18, 0.6886725836695544], [16, 19, 0.9778444587972649], [16, 29, 0.8947480500906888], [16, 30, 0.483716562456642], [16, 31, 0.2186677772278923], [16, 32, 0.908172363849937], [16, 34, 0.9336523650522544], [17, 18, 0.37658005488870805], [17, 19, 0.65209475868808], [17, 30, 0.865611576427469], [17, 31, 0.6067577565064293], [17, 34, 0.9426210624873467], [17, 35, 1.0084116887438594], [18, 19, 0.2898080128537035], [18, 20, 0.5898509239419202], [18, 21, 0.859874777701598], [18, 31, 0.8798795020220184], [18, 35, 0.9441292948380361], [18, 36, 0.9357978955592161], [19, 20, 0.41185419882443436], [19, 21, 0.7159503674015064], [19, 36, 0.94127638079701], [19, 37, 0.8912529471125689], [20, 21, 0.30739206262234575], [20, 22, 0.6375538896080327], [20, 23, 0.8748725406953155], [20, 37, 0.8215667657006712], [20, 38, 0.9115816472422325], [21, 22, 0.35874337641258514], [21, 23, 0.6165045689656821], [21, 24, 0.8977882797932624], [21, 37, 0.9328772516133305], [21, 38, 0.947509231580079], [22, 23, 0.27275495302951197], [22, 24, 0.564605180416788], [22, 25, 0.8885940250866308], [22, 39, 1.061800764734265], [22, 41, 1.055551798628866], [23, 24, 0.32408916295732926], [23, 25, 0.6663216845175762], [23, 26, 0.9030692366745435], [23, 41, 0.9108940995786905], [23, 42, 0.9481790509724434], [24, 25, 0.35102371195852655], [24, 26, 0.5993543183328327], [24, 27, 0.9472290580174898], [24, 41, 0.9243533991732047], [24, 42, 0.8805267324229504], [25, 26, 0.25746339316721223], [25, 27, 0.6352717293779238], [25, 41, 0.9888499665071897], [25, 42, 0.8586764999756001], [26, 27, 0.3920847893238186], [26, 28, 0.7028214993793875], [26, 42, 0.9286257501361662], [26, 43, 0.9886503962915814], [27, 28, 0.3547187881812445], [27, 29, 0.5881333232333119], [27, 45, 0.9443633518939908], [27, 46, 0.9683093554198353], [28, 29, 0.2386838337903532], [28, 30, 0.6791926711584584], [28, 31, 0.9078426515870387], [28, 45, 0.9109147666580609], [28, 46, 0.8663147210393363], [29, 30, 0.4602239775724784], [29, 31, 0.708114063321801], [29, 45, 0.9099283506368172], [29, 46, 0.8193502435176386], [30, 31, 0.270682268888585], [30, 32, 0.9685685523126032], [30, 46, 0.9668110903090619], [31, 32, 0.9278915518232748], [31, 33, 1.0059461026739576]], "body": {"version": 1, "receptors": ["light", "velocity", "acceleration"], "effector": "rolling velocity", "need": "retain mobility", "tag": 0.9, "recovery": 0.42, "drive": 0.045}}, {"format": "field-board-v1", "program": {"version": 1, "names": ["root/@travel", "root/@probe", "root/tissue"], "depth": 1, "inputs": {"travel": [0, "arrow64"], "probe": [1, "arrow64"]}, "outputs": {"response": [2, "arrow64"]}, "steps": [[2, "fly_field_adder", [[0, 0, "0"], [1, 0, "0"]]]]}, "part": {"kernel": "fly_field_adder", "seed": 1, "density": 1, "alpha": 0.5, "weights": {"n": 48, "W": {"i": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47], "j": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 31, 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 24, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 24, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23, 30, 31, 0, 1, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 44, 45, 46, 47, 0, 1, 2, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22, 23, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 45, 46, 47, 0, 1, 2, 3, 4, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 44, 45, 46, 47, 0, 1, 2, 3, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23, 24, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 47, 0, 1, 2, 3, 4, 5, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 26, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 47, 0, 1, 2, 3, 4, 5, 6, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 27, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 0, 1, 2, 3, 4, 5, 6, 7, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 26, 27, 28, 29, 31, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 0, 1, 2, 3, 4, 5, 6, 7, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 29, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 16, 18, 19, 20, 21, 22, 23, 25, 26, 27, 28, 29, 30, 31, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 18, 20, 21, 22, 23, 24, 26, 27, 28, 29, 30, 31, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 20, 21, 22, 23, 24, 25, 27, 28, 29, 30, 31, 32, 36, 39, 40, 41, 42, 43, 44, 45, 46, 47, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 21, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 40, 41, 42, 43, 44, 45, 46, 47, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 17, 18, 22, 23, 24, 25, 26, 27, 29, 30, 31, 32, 33, 34, 35, 36, 40, 41, 42, 43, 44, 45, 46, 47, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 22, 23, 24, 25, 26, 27, 28, 30, 31, 32, 33, 34, 35, 36, 40, 41, 42, 43, 44, 45, 46, 47, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 24, 25, 26, 27, 28, 29, 31, 32, 33, 34, 35, 36, 37, 42, 43, 44, 45, 46, 47, 0, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 42, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 26, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 27, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 27, 28, 29, 30, 31, 32, 33, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 28, 29, 30, 31, 32, 33, 34, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 35, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 30, 31, 32, 33, 34, 35, 36, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 32, 33, 34, 35, 36, 37, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 32, 33, 34, 35, 36, 37, 38, 40, 41, 42, 43, 44, 45, 46, 47, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 32, 33, 34, 35, 36, 37, 38, 39, 41, 42, 43, 44, 45, 46, 47, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 32, 33, 34, 35, 36, 37, 38, 39, 40, 42, 43, 44, 45, 46, 47, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 44, 45, 46, 47, 16, 18, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 45, 46, 47, 16, 17, 18, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 46, 47, 16, 17, 18, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 47, 16, 17, 18, 19, 20, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46], "w": [0.115046, -0.14899, 0.009238, 0.320278, 0.512842, 0.515762, 0.274282, 0.251269, 0.387323, 0.450953, 0.445378, 0.436993, 0.203353, -0.105874, -0.095865, 0.042511, 0.194361, 0.365771, 0.351979, 0.39181, 0.366001, 0.263627, 0.051497, 0.010325, 0.009517, -0.114594, -0.117687, -0.06748, 0.219587, 0.49208, 0.508879, 0.322349, 0.248064, 0.361499, 0.363072, 0.515022, 0.512088, 0.410399, 0.085508, -0.124705, 0.002186, 0.049588, 0.205866, 0.218405, 0.328198, 0.360833, 0.303131, 0.082037, 0.022997, -0.134119, -0.086222, -0.114056, -0.075272, 0.192702, 0.272623, 0.508577, 0.414332, 0.46972, 0.363146, 0.504541, 0.467821, 0.518594, 0.335492, 0.07259, 0.003803, 0.086975, 0.099318, 0.300464, 0.427487, 0.475968, 0.280707, 0.190455, 0.029205, 0.001508, 0.119122, -0.050208, -0.137215, -0.122075, -0.113769, -0.080922, 0.270616, 0.439195, 0.418682, 0.515167, 0.512906, 0.491131, 0.514755, 0.48188, 0.312031, 0.008053, 0.003915, 0.095697, 0.246048, 0.415598, 0.311228, 0.328812, 0.172673, 0.074622, 0.001611, 0.328245, 0.152773, -0.097618, 0.023529, -0.058347, -0.153831, 0.038103, 0.270853, 0.28525, 0.517584, 0.518554, 0.440321, 0.44089, 0.488052, 0.491388, 0.000308, 0.043104, 0.192919, 0.438132, 0.405107, 0.490434, 0.384341, 0.272141, 0.048869, 0.00998, 1.8e-05, 0.508955, 0.48803, 0.192381, -0.145843, -0.091345, -0.013308, -0.099334, 0.124465, 0.189843, 0.514998, 0.481895, 0.312696, 0.25001, 0.22598, 0.394484, 0.000123, 0.034683, 0.275364, 0.313024, 0.488008, 0.466089, 0.393748, 0.133534, 0.031923, 0.000839, 0.502197, 0.509338, 0.334999, -0.053537, -0.137521, -0.129041, -0.130443, -0.092979, -0.046112, 0.282326, 0.444248, 0.506905, 0.481478, 0.383057, 0.45604, 0.002278, 0.097372, 0.123122, 0.317126, 0.366797, 0.362365, 0.192909, 0.102086, 0.021031, 0.000146, 0.2637, 0.319941, 0.501778, 0.27111, 0.13456, -0.047008, -0.117905, -0.052097, -0.130776, 0.037866, 0.312632, 0.498659, 0.50479, 0.285081, 0.274519, 0.004024, 0.013815, 0.161837, 0.319068, 0.408778, 0.362232, 0.30313, 0.150053, 0.021981, 0.001393, 0.238555, 0.243142, 0.401077, 0.447638, 0.350596, 0.217029, -0.092172, -0.091632, -0.016403, -0.135007, 0.085898, 0.355406, 0.457478, 0.423892, 0.340237, 0.001941, 0.031707, 0.145458, 0.270139, 0.324816, 0.361222, 0.250634, 0.105036, 0.028619, 0.372674, 0.35826, 0.46038, 0.420438, 0.345778, 0.248953, -0.069733, -0.132057, 0.115866, -0.129099, -0.058167, 0.211836, 0.295933, 0.513024, 0.474623, 0.02128, 0.027275, 0.11953, 0.233643, 0.303683, 0.379922, 0.297589, 0.188747, 0.088359, 0.433596, 0.358074, 0.352718, 0.513761, 0.512783, 0.512858, 0.272596, 0.057076, -0.141, -0.132894, -0.111523, -0.091886, -0.020121, 0.387185, 0.506674, 0.145665, 0.015567, 0.000108, 0.004317, 0.034426, 0.12172, 0.304347, 0.311257, 0.351186, 0.273505, 0.475916, 0.51309, 0.491135, 0.512199, 0.506211, 0.466617, 0.448628, 0.34216, 0.103638, -0.016257, -0.126531, -0.237563, -0.117261, 0.053218, 0.267447, 0.269295, 0.130194, 0.031809, 0.000204, 0.008855, 0.107418, 0.152934, 0.326689, 0.343116, 0.422595, 0.515231, 0.480111, 0.508932, 0.449042, 0.323274, 0.521249, 0.485271, 0.225874, 0.050343, -0.174212, 0.187988, 0.090063, -0.121338, 0.09859, 0.504511, 0.374289, 0.17785, 0.014326, 0.000545, 4e-05, 0.009422, 0.146814, 0.237631, 0.49409, 0.553069, 0.317163, 0.430683, 0.511853, 0.511125, 0.422028, 0.240254, 0.480072, 0.50002, 0.459431, 0.320262, 0.003622, -0.113293, -0.201097, -0.143998, 0.022447, 0.337209, 0.295833, 0.142596, 0.015555, 0.000371, 0.006653, 0.0275, 0.234648, 0.341489, -0.063572, 0.053377, 0.342258, 0.474988, 0.482751, 0.224925, 0.394232, 0.290541, 0.435658, 0.516854, 0.354597, -0.048107, -0.038997, -0.139203, -0.099446, 0.315152, 0.429263, 0.377414, 0.215466, 0.091255, 0.024346, 0.002778, 3.6e-05, 0.082243, 0.236895, -0.106562, -0.153002, 0.043355, 0.246819, 0.491481, 0.398235, 0.472949, 0.283986, 0.355756, 0.487251, 0.50332, 0.140886, 0.16284, -0.100913, -0.054727, 0.195363, 0.3706, 0.431074, 0.339093, 0.265063, 0.171236, 0.073109, 0.00191, 0.016433, 0.106119, 0.077149, 0.00394, 0.003567, 0.039901, 0.281816, 0.49973, 0.519501, 0.575456, 0.541872, 0.35814, -0.14807, 0.121819, 0.486831, 0.383707, 0.083865, 0.013214, 0.000365, 0.000368, 0.001453, 0.009983, 0.130787, 0.512668, 0.390107, -0.12301, -0.018317, 0.650646, 0.59944, 0.619177, 0.463103, 0.297954, 0.137588, 0.00303, 1.2e-05, 0.031272, 0.144288, 0.345693, 0.474958, 0.351046, 0.092516, 0.006718, 0.028914, 0.252954, 0.575022, 0.529953, 0.588155, 0.579586, -0.143254, -0.142108, 0.113254, 0.471716, 0.366627, 0.071632, 0.002501, 0.078528, 0.306549, 0.340987, -0.004648, 0.485046, 0.486309, 0.610822, 0.531081, 0.409852, 0.315599, 0.041895, 0.002947, 0.003118, 0.046838, 0.214091, 0.581857, 0.392286, 0.165009, 0.01506, 0.000542, 0.000197, 0.062156, 0.323995, 0.283123, 0.592159, 0.588102, 0.083092, -0.14886, -0.125052, 0.00481, 0.324919, 0.506302, 0.233408, 0.050628, 0.001384, 0.016906, 0.089059, 0.504582, 0.345232, 0.391542, 0.410201, 0.594712, 0.611904, 0.611867, 0.590989, 0.349021, 0.151762, 0.036562, 0.002487, 0.000662, 7.5e-05, 0.001487, 0.018811, 0.138642, 0.578355, 0.421049, 0.192286, 0.007384, 0.025879, 0.030452, 0.41116, 0.570514, 0.476577, 0.001971, -0.098781, -0.144165, 0.094172, 0.509991, 0.306108, 0.036808, 0.096506, 0.438518, 0.149951, 0.197769, 0.452696, 0.518425, 0.599756, 0.643884, 0.459571, 0.224863, 0.047327, 0.00188, 0.011584, 0.594358, 0.569576, 0.534639, 0.189676, 0.081155, 0.000222, 0.000952, 0.000696, 0.176951, 0.483009, 0.393903, 0.452585, -0.032683, -0.142146, -0.106577, -0.041907, 0.344596, 0.493367, 0.105905, 0.006735, 0.013788, 0.14622, 0.045532, 0.058994, 0.284931, 0.392952, 0.616317, 0.711438, 0.647829, 0.482189, 0.301067, 0.157855, 0.06383, 0.004938, 0.57771, 0.583794, 0.589071, 0.456042, 0.353312, 0.063718, 0.004186, 0.044677, 0.315211, 0.083768, 0.369365, 0.347815, 0.180032, -0.13925, -0.142765, 0.029669, 0.3783, 0.393805, 0.092704, 3.2e-05, 0.011413, 0.000866, 0.001042, 0.060992, 0.144368, 0.473873, 0.61322, 0.610955, 0.50475, 0.377364, 0.302248, 0.172882, 0.00095, 0.453314, 0.520218, 0.554868, 0.591298, 0.581777, 0.476839, 0.183062, 0.007126, 0.004808, 0.130157, 0.012832, 0.070099, 0.492339, 0.510375, 0.12253, -0.143327, -0.140646, -0.028971, 0.384206, 0.496563, 0.091908, 0.013918, 0.000862, 0.001358, 0.00449, 0.019717, 0.289506, 0.426619, 0.458122, 0.459212, 0.439926, 0.47247, 0.398999, 0.050239, 0.006162, 0.000417, 0.094692, 0.15746, 0.501277, 0.548481, 0.592844, 0.541232, 0.24231, 0.025915, 0.003378, 0.000368, 0.002543, 0.232243, 0.299619, 0.370779, 0.002043, -0.058409, -0.12063, 0.036102, 0.378283, 0.351478, 0.086491, 0.012283, 0.000473, 0.004394, 0.212517, 0.329436, 0.398686, 0.477102, 0.545457, 0.643087, 0.58524, 0.251158, 0.065867, 0.022232, 0.005508, 0.000577, 0.017924, 0.041768, 0.345592, 0.554965, 0.538404, 0.541277, 0.54775, 0.302905, 0.059176, 0.050189, 0.00036, 0.048901, 0.034986, 0.476171, 0.400645, -0.052302, -0.142385, -0.141461, -0.009475, 0.456351, 0.428978, 0.176182, 0.006593, 0.000942, 0.058155, 0.091749, 0.136893, 0.274912, 0.433139, 0.639148, 0.672971, 0.404266, 0.169917, 0.10977, 0.048472, 0.00491, 0.052499, 0.323431, 0.583337, 0.564415, 0.587467, 0.546248, 0.277323, 0.22549, 0.007802, 0.001429, 0.001343, 0.101034, 0.387487, 0.369536, 0.113566, -0.141024, -0.077919, 0.057115, 0.409817, 0.49663, 0.079078, 0.012055, 0.006736, 0.005372, 0.009587, 0.084237, 0.288377, 0.553831, 0.695782, 0.547267, 0.335932, 0.314043, 0.212448, 0.033642, 0.002599, 0.138715, 0.469841, 0.587082, 0.583212, 0.592686, 0.487002, 0.426558, 0.063651, 0.000364, 6.6e-05, 0.009742, 0.006401, 0.090446, 0.498147, 0.414907, 0.00251, -0.096375, -0.139844, 0.138453, 0.427289, 0.266545, 0.06141, 0.000902, 0.000123, 0.010495, 0.131797, 0.41386, 0.618545, 0.558845, 0.402823, 0.430741, 0.354456, 0.081638, 0.002904, 0.088932, 0.24865, 0.369681, 0.585738, 0.561861, 0.535392, 0.234594, 0.016588, 0.016309, 0.13018, 3.2e-05, 0.094348, 0.346921, 0.44622, 0.018135, -0.15141, -0.141789, 0.001098, 0.501931, 0.36849, 0.041803, 0.001772, 4.8e-05, 0.021461, 0.186994, 0.469222, 0.510604, 0.50132, 0.604289, 0.56889, 0.282916, 0.017566, 0.05784, 0.195969, 0.530793, 0.586395, 0.591681, 0.535012, 0.207853, 0.260898, 0.012275, 0.509569, 0.07825, 0.016482, 0.014162, 0.08465, 0.43225, 0.40393, 0.102138, -0.142535, -0.104845, 0.088779, 0.401216, 0.236489, 0.071378, 0.030046, 0.000642, 0.000655, 0.001684, 0.040367, 0.266648, 0.33879, 0.470003, 0.649943, 0.685458, 0.463617, 3.2e-05, 0.00149, 0.040225, 0.290638, 0.47283, 0.533441, 0.551051, 0.302288, 0.422371, 0.053092, 6.3e-05, 0.380558, 0.311838, 0.088565, 0.000894, 0.012276, 0.181547, 0.504922, 0.395288, -0.032707, -0.036273, -0.141605, 0.093776, 0.421341, 0.230928, 0.136189, 0.018859, 0.006571, 5.2e-05, 0.008693, 0.138772, 0.220268, 0.441116, 0.640959, 0.712771, 0.57549, 0.000261, 0.040544, 0.201459, 0.354766, 0.578337, 0.562544, 0.533925, 0.439241, 0.151905, 0.029095, -0.098751, 0.348122, 0.49598, 0.092291, 0.013244, 0.006639, 0.079451, 0.269729, 0.502993, 0.092534, -0.108725, -0.095661, 0.578351, 0.443569, 0.379929, 0.155127, 0.047195, 0.001735, 0.00351, 0.007899, 0.173448, 0.410876, 0.572465, 0.571166, 0.016594, 0.002482, 0.053622, 0.16681, 0.493664, 0.575635, 0.433786, 0.573488, 0.427124, 0.192829, -0.084811, 0.014237, 0.384232, 0.421016, 0.139823, 0.011253, 0.001376, 0.000947, 0.012085, 0.062008, 0.36452, 0.404682, 0.160306, -0.10017, 0.631969, 0.534865, 0.512353, 0.318839, 0.148078, 0.03181, 1.5e-05, 0.067923, 0.248639, 0.44761, 0.517653, 0.156124, 0.545435, 0.563208, 0.241816, 0.072851, 0.001377, 0.001469, 0.069169, 0.393275, 0.575055, 0.368268, 0.225212, -0.146141, -0.132513, -0.056817, 0.165569, 0.438033, 0.475579, 0.470896, 0.463001, 0.324648, 0.422054, 0.473165, 0.327085, 0.16055, -0.042022, -0.134372, 0.323677, 0.54367, 0.579227, 0.330142, 0.098569, 0.001719, 0.002944, 0.124991, 0.391107, 0.57852, 0.469116, 0.184648, 0.025411, -0.145957, 0.029789, 0.321927, 0.514029, 0.499893, 0.466057, 0.267878, 0.322914, 0.366722, 0.417863, 0.30279, 0.077414, -0.148579, 0.251997, 0.281359, 0.313842, 0.568945, 0.447844, 0.101334, 0.007446, 0.000744, 7.6e-05, 0.050019, 0.225551, 0.564949, 0.507662, -0.130902, -0.124062, -0.116189, -0.103971, 0.077982, 0.41579, 0.485773, 0.511309, 0.355896, 0.348945, 0.296461, 0.498934, 0.47097, 0.326268, 0.000852, 0.56606, 0.475649, 0.283709, 0.497291, 0.569474, 0.250142, 0.034413, 0.007232, 0.001067, 0.031572, 0.272336, 0.522367, -0.126538, -0.144234, 0.045269, -0.128408, -0.136592, 0.165372, 0.323198, 0.470756, 0.449902, 0.383832, 0.263323, 0.514127, 0.518066, 0.492755, 0.130328, 0.477305, 0.576962, 0.264422, 0.289339, 0.23947, 0.556722, 0.478979, 0.349237, 0.098787, 0.01109, 0.0002, 0.001055, 0.010526, 0.079294, 0.251988, 0.156747, 0.125233, -0.106004, -0.143664, 0.005948, -0.129393, -0.020014, 0.173613, 0.397289, 0.494977, 0.466561, 0.506832, 0.512547, 0.518745, 0.336895, 0.225093, 0.494614, 0.313465, 0.117195, -0.148647, 0.256093, 0.578757, 0.503656, 0.153264, 0.008642, 0.002755, 0.052097, 0.44974, 0.395822, 0.132821, -0.025662, -0.090341, -0.15012, -0.086698, 0.173402, 0.399813, 0.513997, 0.346634, 0.444494, 0.323242, 0.331313, 0.513399, 0.005, 0.072029, 0.541064, 0.567334, 0.167902, 0.292239, 0.57045, 0.575866, 0.241647, 0.016307, 0.486662, 0.512732, 0.386043, 0.173842, -0.154904, -0.020179, -0.121287, -0.061764, 0.171561, 0.435888, 0.434265, 0.430419, 0.230299, 0.176841, 0.417271, 2e-05, 0.005049, 0.265767, 0.381716, 0.548448, 0.519219, 0.570287, 0.553749, 0.47889, 0.152579, 0.018546, 0.49203, 0.506627, 0.462285, 0.278155, -0.140817, -0.182219, -0.039915, -0.093663, -0.136599, 0.022946, 0.440705, 0.491357, 0.475157, 0.387471, 0.501915, 0.062939, 0.08034, 0.492065, 0.575547, 0.582644, 0.448407, 0.58484, 0.495156, 0.240632, 0.037372, 0.002876, 8.5e-05, 0.483796, 0.473411, 0.51955, 0.459667, 0.022558, -0.037327, -0.115128, -0.099148, -0.045624, -0.197757, 0.079084, 0.248404, 0.468829, 0.523518, 0.516412, 0.00392, 0.00291, 0.255273, 0.482156, 0.5582, 0.170845, 0.20926, 0.427404, 0.580331, 0.312207, 0.067366, 0.013923, 0.324822, 0.258185, 0.35531, 0.437074, 0.400225, 0.37986, 0.2451, -0.00385, -0.158176, -0.009003, -0.053964, 0.213334, 0.392945, 0.513041, 0.50994, 0.000996, 0.098194, 0.275634, 0.567944, 0.319438, 0.058307, -0.026475, 0.24044, 0.559702, 0.421358, 0.219353, 0.00547, 2.3e-05, 0.406713, 0.298855, 0.33455, 0.357197, 0.502141, 0.512687, 0.476876, 0.289481, -0.032216, -0.139426, -0.162214, 0.063573, 0.195366, 0.349764, 0.487809, 0.001558, 0.088724, 0.419653, 0.58389, 0.444965, 0.422088, 0.510473, 0.541134, 0.372191, 0.013347, 0.48449, 0.364808, 0.305259, 0.262567, 0.476898, 0.363412, 0.434421, 0.45825, 0.149939, -0.118737, -0.088009, -0.142418, -0.120428, 0.01823, 0.325539, 0.054054, 0.000122, 0.010759, 0.114063, 0.305081, 0.547219, 0.587873, 0.524176, 0.560671, 0.578812, 0.308793, 0.120933, 0.230948, 0.406363, 0.488892, 0.516561, 0.502973, 0.469499, 0.437283, 0.493689, 0.264681, 0.082405, -0.156887, -0.138516, 0.079123, -0.158278, -0.113471, 0.238741, 0.004999, 0.002319, 0.000675, 0.035702, 0.185777, 0.500994, 0.579178, 0.291854, 0.164043, 0.170438, 0.576126, 0.410356, 0.178086, 0.369863, 0.474758, 0.509128, 0.510054, 0.326628, 0.221585, 0.450471, 0.491349, 0.400684, 0.103795, -0.037381, -0.171071, 0.079646, -0.128626, 0.517008, 0.074926, 0.029054, 0.008451, 0.07859, 0.344279, 0.535425, 0.377238, 0.005653, -0.156319, 0.370801, 0.5712, 0.060427, 0.269667, 0.381764, 0.504383, 0.511641, 0.324806, 0.164871, 0.353199, 0.501461, 0.511733, 0.344778, 0.210512, -0.132675, -0.110829, -0.151079, 0.555786, 0.361622, 0.230766, 0.018417, 0.007806, 0.000918, 0.008157, 0.057075, 0.141399, 0.462925, 0.565438, 0.37244, 0.389117, 0.498964, -0.123987, -0.116499, -0.025997, 0.188498, 0.32258, 0.517355, 0.41024, 0.486333, 0.512533, 0.512856, 0.467827, 0.354386, -0.031133, -0.149277, -0.088956]}, "base": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.00269, 0.00392, 0.00604, 0.00251, -0.00282, -0.00559, -0.00513, -0.00382, -0.00326, -0.00241, -3e-05, 0.00243, 0.00174, -0.00295, -0.00793, -0.00816, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "A": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "isf": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], "sl": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2], "rd": [[-0.095, -0.08124], [-0.05668, -0.11141], [-0.00973, -0.12462], [0.0387, -0.11886], [0.08124, -0.095], [0.11141, -0.05668], [0.12462, -0.00973], [0.11886, 0.0387], [0.095, 0.08124], [0.05668, 0.11141], [0.00973, 0.12462], [-0.0387, 0.11886], [-0.08124, 0.095], [-0.11141, 0.05668], [-0.12462, 0.00973], [-0.11886, -0.0387], [-0.10311, 0.07066], [-0.1223, 0.02583], [-0.12288, -0.02294], [-0.10474, -0.06822], [-0.07066, -0.10311], [-0.02583, -0.1223], [0.02294, -0.12288], [0.06822, -0.10474], [0.10311, -0.07066], [0.1223, -0.02583], [0.12288, 0.02294], [0.10474, 0.06822], [0.07066, 0.10311], [0.02583, 0.1223], [-0.02294, 0.12288], [-0.06822, 0.10474], [-0.06567, 0.10636], [-0.10137, 0.07313], [-0.12164, 0.02877], [-0.12339, -0.01997], [-0.10636, -0.06567], [-0.07313, -0.10137], [-0.02877, -0.12164], [0.01997, -0.12339], [0.06567, -0.10636], [0.10137, -0.07313], [0.12164, -0.02877], [0.12339, 0.01997], [0.10636, 0.06567], [0.07313, 0.10137], [0.02877, 0.12164], [-0.01997, 0.12339]], "fa": [[-0.76002, -0.6499], [-0.45346, -0.89128], [-0.07786, -0.99696], [0.30958, -0.95087], [0.6499, -0.76002], [0.89128, -0.45346], [0.99696, -0.07786], [0.95087, 0.30958], [0.76002, 0.6499], [0.45346, 0.89128], [0.07786, 0.99696], [-0.30958, 0.95087], [-0.6499, 0.76002], [-0.89128, 0.45346], [-0.99696, 0.07786], [-0.95087, -0.30958], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0]], "fb": [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [-0.52537, 0.85087], [-0.81099, 0.58505], [-0.97315, 0.23016], [-0.98716, -0.15976], [-0.85087, -0.52537], [-0.58505, -0.81099], [-0.23016, -0.97315], [0.15976, -0.98716], [0.52537, -0.85087], [0.81099, -0.58505], [0.97315, -0.23016], [0.98716, 0.15976], [0.85087, 0.52537], [0.58505, 0.81099], [0.23016, 0.97315], [-0.15976, 0.98716]]}}, "geometry": {"checkpoint": "6f3cf7eba1776aef27e708876400282176ca90e75d0546d6ee44d3570d6b3a75", "xyz": [[-0.46275320649147034, -0.44482943415641785, 0.5604656934738159], [-0.34807851910591125, -0.5530615448951721, 0.5043768286705017], [-0.0803949311375618, -0.6137884259223938, 0.5325875878334045], [0.1908445507287979, -0.464606910943985, 0.4912644624710083], [0.38728976249694824, -0.3971283733844757, 0.5517034530639648], [0.6026195287704468, -0.28524836897850037, 0.5328176617622375], [0.5456265807151794, -0.06147640198469162, 0.4698192775249481], [0.5919018387794495, 0.24395529925823212, 0.4908253252506256], [0.4525356888771057, 0.4382689297199249, 0.46910399198532104], [0.3374314606189728, 0.4443037509918213, 0.48769524693489075], [0.049090612679719925, 0.5895472764968872, 0.47867316007614136], [-0.2288188338279724, 0.47629669308662415, 0.45787250995635986], [-0.365207314491272, 0.4783395230770111, 0.5928276777267456], [-0.49763405323028564, 0.35520556569099426, 0.46277374029159546], [-0.6419245600700378, 0.03968397155404091, 0.5246058106422424], [-0.582291841506958, -0.1974000185728073, 0.5510179400444031], [-0.5987102389335632, 0.5036354064941406, 1.5945374965667725], [-0.8381906747817993, 0.19454988837242126, 1.5785918235778809], [-0.7467202544212341, -0.16849325597286224, 1.6191550493240356], [-0.7966586351394653, -0.4524278938770294, 1.6487517356872559], [-0.4530104696750641, -0.6793901324272156, 1.6445136070251465], [-0.1834351271390915, -0.8176332712173462, 1.5924766063690186], [0.16877835988998413, -0.7740268707275391, 1.5401225090026855], [0.4210060238838196, -0.6975978016853333, 1.610372543334961], [0.6422341465950012, -0.4668819308280945, 1.5568740367889404], [0.8086953163146973, -0.15787373483181, 1.5615921020507812], [0.8467390537261963, 0.09644737839698792, 1.5489096641540527], [0.7477859854698181, 0.47398534417152405, 1.586377739906311], [0.4627196192741394, 0.6846140027046204, 1.5723010301589966], [0.2500416338443756, 0.7864353060722351, 1.609320878982544], [-0.20848895609378815, 0.7884219884872437, 1.5699272155761719], [-0.4446581304073334, 0.6562135815620422, 1.566192388534546], [-0.35783103108406067, 0.46095404028892517, 2.469141721725464], [-0.4685541093349457, 0.3873215317726135, 2.5352401733398438], [-0.541063666343689, 0.19313541054725647, 2.4731576442718506], [-0.567803144454956, 0.000866815447807312, 2.5305747985839844], [-0.3832321763038635, -0.2729922831058502, 2.47511887550354], [-0.3839273452758789, -0.47887924313545227, 2.4382357597351074], [-0.21763873100280762, -0.6519268155097961, 2.5247561931610107], [0.01937955617904663, -0.5911274552345276, 2.575327157974243], [0.26335006952285767, -0.4784620702266693, 2.5709102153778076], [0.5109460353851318, -0.41038841009140015, 2.4701106548309326], [0.6113885045051575, -0.2022131383419037, 2.39611554145813], [0.6953527927398682, 0.06823310256004333, 2.5254933834075928], [0.4423510432243347, 0.3053494095802307, 2.557103157043457], [0.3823109269142151, 0.48354336619377136, 2.4571008682250977], [0.23727361857891083, 0.58046954870224, 2.4022583961486816], [-0.04348351061344147, 0.5117058753967285, 2.49127197265625]], "B": [[0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394]], "G": [[-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802]], "density": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], "centres": [0.0, 0.4000000059604645, 0.800000011920929, 1.2000000476837158], "reach": 1.6, "width": 0.3}, "material": {"contraction": 0.12, "yield_strain": 0.0002, "plasticity": 0.7, "clearance": 5.0, "diffusion": 3}, "bonds": [[0, 19, 1.1383835388599575], [0, 20, 1.1091769565623653], [1, 20, 1.1519034246129303], [1, 21, 1.1318422023917456], [2, 21, 1.084220796036372], [2, 22, 1.0501858433299598], [3, 23, 1.166045434598642], [4, 22, 1.080172180956126], [4, 23, 1.1009990491914925], [4, 24, 1.039341185629235], [4, 25, 1.1201341465243473], [5, 24, 1.0407937009649832], [5, 25, 1.0569145550265606], [5, 26, 1.1125326706905114], [7, 26, 1.0982909728625305], [7, 27, 1.1302427978138583], [8, 27, 1.1561786313942923], [8, 28, 1.1304128946793452], [9, 28, 1.1179516289986107], [9, 29, 1.1758975470982724], [10, 29, 1.1651225143157404], [10, 30, 1.1387422003965855], [11, 31, 1.1433851678057199], [12, 16, 1.0288761143118617], [12, 30, 1.0370319600085875], [12, 31, 0.9926683600667531], [13, 16, 1.1459219052689713], [14, 17, 1.0832314413088329], [14, 18, 1.119087990961493], [15, 17, 1.1291665194052964], [15, 18, 1.0811055397683276], [15, 19, 1.1471755861640938], [16, 17, 0.3913297856714992], [16, 18, 0.6886725836695544], [16, 19, 0.9778444587972649], [16, 29, 0.8947480500906888], [16, 30, 0.483716562456642], [16, 31, 0.2186677772278923], [16, 32, 0.908172363849937], [16, 34, 0.9336523650522544], [17, 18, 0.37658005488870805], [17, 19, 0.65209475868808], [17, 30, 0.865611576427469], [17, 31, 0.6067577565064293], [17, 34, 0.9426210624873467], [17, 35, 1.0084116887438594], [18, 19, 0.2898080128537035], [18, 20, 0.5898509239419202], [18, 21, 0.859874777701598], [18, 31, 0.8798795020220184], [18, 35, 0.9441292948380361], [18, 36, 0.9357978955592161], [19, 20, 0.41185419882443436], [19, 21, 0.7159503674015064], [19, 36, 0.94127638079701], [19, 37, 0.8912529471125689], [20, 21, 0.30739206262234575], [20, 22, 0.6375538896080327], [20, 23, 0.8748725406953155], [20, 37, 0.8215667657006712], [20, 38, 0.9115816472422325], [21, 22, 0.35874337641258514], [21, 23, 0.6165045689656821], [21, 24, 0.8977882797932624], [21, 37, 0.9328772516133305], [21, 38, 0.947509231580079], [22, 23, 0.27275495302951197], [22, 24, 0.564605180416788], [22, 25, 0.8885940250866308], [22, 39, 1.061800764734265], [22, 41, 1.055551798628866], [23, 24, 0.32408916295732926], [23, 25, 0.6663216845175762], [23, 26, 0.9030692366745435], [23, 41, 0.9108940995786905], [23, 42, 0.9481790509724434], [24, 25, 0.35102371195852655], [24, 26, 0.5993543183328327], [24, 27, 0.9472290580174898], [24, 41, 0.9243533991732047], [24, 42, 0.8805267324229504], [25, 26, 0.25746339316721223], [25, 27, 0.6352717293779238], [25, 41, 0.9888499665071897], [25, 42, 0.8586764999756001], [26, 27, 0.3920847893238186], [26, 28, 0.7028214993793875], [26, 42, 0.9286257501361662], [26, 43, 0.9886503962915814], [27, 28, 0.3547187881812445], [27, 29, 0.5881333232333119], [27, 45, 0.9443633518939908], [27, 46, 0.9683093554198353], [28, 29, 0.2386838337903532], [28, 30, 0.6791926711584584], [28, 31, 0.9078426515870387], [28, 45, 0.9109147666580609], [28, 46, 0.8663147210393363], [29, 30, 0.4602239775724784], [29, 31, 0.708114063321801], [29, 45, 0.9099283506368172], [29, 46, 0.8193502435176386], [30, 31, 0.270682268888585], [30, 32, 0.9685685523126032], [30, 46, 0.9668110903090619], [31, 32, 0.9278915518232748], [31, 33, 1.0059461026739576]], "body": {"version": 1, "receptors": ["light", "velocity", "acceleration"], "effector": "rolling velocity", "need": "retain mobility", "tag": 0.12, "recovery": 0.42, "drive": 0.045}}], "cards": [{"format": "frankenbolt-v1", "cloud": 1, "eligibility_ms": 900, "recovery_ms": 420, "drive_mps": 0.045, "contraction": 0.12, "yield_strain": 0.0002, "plasticity": 0.7, "diffusion": 3}, {"format": "frankenbolt-v1", "cloud": 1, "eligibility_ms": 120, "recovery_ms": 420, "drive_mps": 0.045, "contraction": 0.12, "yield_strain": 0.0002, "plasticity": 0.7, "diffusion": 3}]};
const createTwin=(()=>{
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

  function step(next = command, { surfaceDrag = 0, surfaceAcceleration = [0, 0], restrained = false } = {}, sample = true) {
    if (!Number.isFinite(next?.speed) || !Number.isFinite(next?.heading)) {
      throw new TypeError('Expected a command with finite speed and heading');
    }
    if (!Number.isFinite(surfaceDrag) || surfaceDrag < 0) {
      throw new RangeError('Surface drag must be finite and nonnegative');
    }
    if (!finitePair(surfaceAcceleration)) throw new TypeError('Expected finite surface acceleration');
    command = { speed: clamp(next.speed, 0, config.maxSpeed), heading: next.heading };
    const desired = scale(direction(command.heading), command.speed);
    const drive = sub(scale(sub(desired, robot.velocity), 1 / config.motorTau),
                      scale(robot.velocity, config.rollingDrag + surfaceDrag));
    const max = length(drive);
    const applied = max > config.traction ? scale(drive, config.traction / max) : drive;
    robot.velocity = add(robot.velocity, scale(add(applied, surfaceAcceleration), config.dt));
    if (restrained) robot.velocity = [0, 0];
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
    if (sample) return latest();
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

  function interval(next, surface, ticks) {
    if (!Number.isSafeInteger(ticks) || ticks < 1) throw Error('Invalid interval');
    for (let k=0; k<ticks; k++) step(next, surface, false);
    return latest();
  }
  return { config: Object.freeze(config), observe: latest, step, interval, snapshot,
    contactCount: kind => counts.get(kind) ?? 0, events: () => structuredClone(events) };
}

const TARGET_MODES = Object.freeze({ still: 0, approaching: -0.24, receding: 0.24 });

function makeBumpTrial({ mode = 'still', speed = 0.62, heading = 0,
                                parameters = {}, seed = 11, targetSpeed = 0.24 } = {}) {
  if (!Object.hasOwn(TARGET_MODES, mode) || !Number.isFinite(targetSpeed) || targetSpeed < 0 ||
      !Number.isFinite(speed) || speed < 0 || !Number.isFinite(heading)) {
    throw new RangeError('Choose a target mode, valid speed and heading');
  }
  const settings = { ...DEFAULT, ...parameters };
  const start = [0.15 * settings.width, settings.height / 2];
  const radius = 0.095;
  const station = [0.59 * settings.width, settings.height / 2];
  const contactX = station[0] - settings.radius - radius;
  const command = { speed, heading };
  const straight = createTwin({ parameters, start });
  const steps = Math.ceil(8 / settings.dt);
  let impactTime = 0;
  for (let i = 0; i < steps; i++) {
    const previous = straight.snapshot().robot.position[0];
    straight.step({ speed, heading: 0 });
    const next = straight.snapshot().robot.position[0];
    if (next >= contactX && previous < contactX) {
      impactTime = (i + (contactX - previous) / (next - previous)) * settings.dt;
      break;
    }
  }
  const vx = Math.sign(TARGET_MODES[mode]) * targetSpeed;
  const position = [station[0] - vx * impactTime, station[1]];
  // A slow launch can require a target to start outside the station's usable approach.
  // Keep the starting disk separated in that case and report the resulting trajectory.
  if (position[0] < start[0] + radius + settings.radius + EPS) {
    position[0] = start[0] + radius + settings.radius + 0.15;
  }
  return { mode, command, options: { parameters, seed, start, target: { position, velocity: [vx, 0], radius } } };
}

function record(trial, controller = () => trial.command, seconds = 4) {
  if (typeof controller !== 'function' || !(seconds > 0) || !Number.isFinite(seconds)) {
    throw new TypeError('Expected a controller function and a positive duration');
  }
  const world = createTwin(trial.options);
  const { dt, observeEvery } = world.config;
  const observationCount = Math.round(seconds / (dt * observeEvery));
  const telemetry = [world.observe()];
  const poses = [world.snapshot()];
  for (let frame = 0; frame < observationCount; frame++) {
    const command = controller(world.observe(), frame);
    for (let tick = 0; tick < observeEvery; tick++) world.step(command);
    telemetry.push(world.observe());
    poses.push(world.snapshot());
  }
  return { mode: trial.mode, parameters: world.config, telemetry, truth: { poses, impacts: world.events() } };
}

return createTwin;})();
// Live fly_field_adder cell update from volumes.portable.FieldRunner.
// Two field ports, one cloud. No trial clock, hand, teacher or world access.
function field(part, old, a, b) {
  const {weights:w,alpha}=part, {i,j,w:gain}=w.W;
  const next=Array(w.n).fill(0);
  for(let k=0;k<i.length;k++) next[i[k]]+=gain[k]*old[j[k]];
  let x=0,y=0;
  for(let k=0;k<w.n;k++){
    if(w.isf[k]) next[k]=a[0]*w.fa[k][0]+a[1]*w.fa[k][1]+b[0]*w.fb[k][0]+b[1]*w.fb[k][1];
    else next[k]=(1-alpha)*old[k]+alpha*Math.tanh(w.A[k]*old[k]+next[k]+w.base[k]);
    if(w.sl[k]===1){ x+=next[k]*w.rd[k][0]; y+=next[k]*w.rd[k][1]; }
  }
  return {next,arrow:[x,y]};
}

const clip=x=>Math.min(1,Math.max(0,x));
function birth(board, seed, rest){
  const zeros=()=>Array(board.bonds.length).fill(0);
  return {activity:Array(board.part.weights.n).fill(0), strain:zeros(), tag:zeros(),
    rest:rest?.slice()??zeros(), light:null, phase:seed*2.399963, expected:0,
    dose:0, cost:0, reserve:1, prediction:0, missing:0};
}

// One axial spring per compiled nearest-neighbour bond. This reduced material
// law retains longitudinal strain, without integrating 3-D node translations.
function sense(board,s,{light,velocity,acceleration},dt=.1,cut={}){
  if(![light,...velocity,...acceleration,dt].every(Number.isFinite)||dt<=0) throw Error('Invalid sample');
  const {body,material:p,bonds,geometry:g}=board;
  const speed=Math.hypot(...velocity);
  const mismatch=clip((s.expected-speed-.012)/Math.max(.025,s.expected));
  s.dose=cut.modulation?0:Math.max(0,mismatch-(s.last??0)); s.last=mismatch;
  s.missing=s.missing*Math.exp(-dt/3)+s.dose*dt;
  const contrast=Math.tanh(4*(light-(s.light??light))/Math.max(5,s.light??light));
  s.light=light;
  const impact=Math.tanh(Math.hypot(...acceleration)*.25);
  const relax=Math.exp(-dt/body.recovery), fade=Math.exp(-dt/body.tag);
  const exchange=1-Math.exp(-dt*p.diffusion);
  const heat=Array(s.activity.length).fill(0), degree=heat.slice();
  for(let k=0;k<bonds.length;k++){
    const [i,j]=bonds[k];
    heat[i]+=s.strain[k]; heat[j]+=s.strain[k]; degree[i]++; degree[j]++;
  }
  let response=0;
  for(let k=0;k<bonds.length;k++){
    const [i,j,length]=bonds[k];
    const [x,y,z]=g.xyz[j], a=g.xyz[i];
    // Opposed receptors encode both polarities. Local orientation sets sensitivity.
    const lightAxis=(x-a[0])/length, motionAxis=(y-a[1])/length;
    const drive=clip(contrast*lightAxis+impact*motionAxis-.12);
    const around=.5*(heat[i]/degree[i]+heat[j]/degree[j]);
    const strain=s.strain[k]=relax*(s.strain[k]+exchange*(around-s.strain[k]))+p.contraction*drive;
    if(!cut.freeze){
      const excess=Math.max(0,s.tag[k]-p.yield_strain);
      s.rest[k]=Math.min(.06,s.rest[k]+p.plasticity*dt*s.dose*excess);
    }
    s.tag[k]=Math.max(s.tag[k]*fade,p.contraction*drive);
    // Retained shortening changes transmission at this bond on reactivation.
    response+=strain*s.rest[k];
  }
  s.prediction=1-Math.exp(-800*response/bonds.length);
  s.phase+=dt*(.35+impact);
  const unit=[Math.cos(s.phase),Math.sin(s.phase)];
  const tonic=unit.map(v=>cut.drive?0:v*body.drive);
  const recruited=unit.map(v=>v*s.prediction*.65*s.reserve);
  let arrow;
  for(let t=0;t<2;t++){
    const result=field(board.part,s.activity,tonic,recruited);
    s.activity=result.next; arrow=result.arrow;
  }
  const effort=cut.motor?0:Math.min(.65,Math.hypot(...arrow));
  s.expected+=(effort-s.expected)*(1-Math.exp(-dt/.21));
  s.cost+=dt*effort;
  s.reserve=clip(s.reserve+dt*(.6*(1-s.reserve)-effort*.5));
  return {speed:effort,heading:Math.atan2(arrow[1],arrow[0])};
}

function random(seed){
  let x=seed>>>0;
  return ()=>((x=(Math.imul(x,1664525)+1013904223)>>>0)/4294967296);
}
const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
function habitat(board,seed,rest,drag=.24,size=10){
  const world=createTwin({parameters:{width:size,height:size,observeEvery:20,rollingDrag:drag},start:[size/2,size/2]});
  const brain=birth(board,seed,rest);
  let obs=world.observe(),held=0,light=0,action;
  function tick({lamp=60,noise=0,shadow,depth=0,grip=false,brake=false}={},cut={}){
    const d=shadow?distance(obs.position,shadow):Infinity;
    const shade=Math.min(1,Math.max(0,(.25-d)/.11));
    light=Math.max(0,lamp*(1-depth*shade)+noise);
    const caught=grip&&d<.11;
    if(caught||brake) held=5;
    action=sense(board,brain,{light,velocity:obs.velocity,acceleration:obs.acceleration},.1,cut);
    const restrained=held>0;
    obs=world.interval(action,{restrained},20);
    if(held) held--;
    return {position:obs.position,light,action,caught,restrained,clearance:d};
  }
  return {brain,tick,position:()=>obs.position};
}

// The training apparatus imposes a brief brake independent of position.
// Each block has one dimming and one brake. Unpaired onset is independent.
function childhood(board,seed,paired,delay=10,cut={},record){
  const rng=random(seed*7919), home=habitat(board,seed);
  let doses=0,restrictions=0;
  for(let trial=0;trial<16;trial++){
    const onset=10+Math.floor(rng()*26), independent=5+Math.floor(rng()*48);
    const stop=paired?onset+delay:independent;
    let shadow;
    for(let t=0;t<62;t++){
      if(t===onset) shadow=home.position();
      const age=t-onset;
      const frame=home.tick({lamp:60,noise:rng()-.5,shadow,
        depth:age>=0&&age<5?.65:0,brake:t===stop},cut);
      if(frame.restrained) restrictions++;
      doses+=home.brain.dose;
      if(record) record(frame,home.brain,trial);
    }
  }
  return {brain:home.brain,doses,restrictions,shadows:16};
}

function probe(board,seed,rest,room,kind='hand',record){
  const rng=random(seed*883+room);
  const home=habitat(board,seed,rest,[.35,.55,.8,1.1][room]);
  const lamp=44+room*12, onset=10+Math.floor(rng()*9);
  let centre,frame,atStart;
  for(let t=0;t<=onset+12;t++){
    if(t===onset){ centre=home.position(); atStart=home.brain.cost; }
    const age=t-onset;
    const drop=age<0||kind==='clear'?0:kind==='slow'?.6*age/12:.55+.035*room;
    const global=kind!=='hand'&&kind!=='sham';
    frame=home.tick({lamp:global?lamp*(1-drop):lamp,noise:2*(rng()-.5),shadow:centre,
      depth:global?0:drop,grip:age===12&&kind==='hand'}, {freeze:true});
    if(record) record(frame,home.brain,age);
  }
  return {clear:Number(frame.clearance>=.11),metres:frame.clearance,
          effort:home.brain.cost-atStart,caught:frame.caught};
}
// Same sequence of noise draws, onsets and brakes. Only the time of relighting changes.
function extended(board,seed,paired,delay=10){
  const rng=random(seed*7919), home=habitat(board,seed);
  for(let trial=0;trial<16;trial++){
    const onset=10+Math.floor(rng()*26), independent=5+Math.floor(rng()*48);
    let shadow;
    for(let t=0;t<62;t++){
      if(t===onset)shadow=home.position();
      home.tick({lamp:60,noise:rng()-.5,shadow,depth:t>=onset&&t<onset+delay+6 ? .65 : 0,
                 brake:t===(paired?onset+delay:independent)});
    }
  }
  return home;
}

// Bundled offline by pandora.shadow_page. Replaying inputs also restores the twin's integrator.
const $=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d'), pen=Pyro.kit(ctx);
ctx.scale(2,2);
const seed=701, zoom=545;
let board,pair,variant,delay,history=[],saved,paused=false,view=null,hand=null,age=0;
let originRest,inputs=[],outcome='',manual=false,large=false,note='',rng;
const meanValue=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
let released=false;
document.querySelector('[data-material]').addEventListener('materialclear',()=>{released=true;});
function start(rests){
  released=false;
  originRest=rests;
  rng=random(seed*883);
  pair=rests.map(rest=>habitat(board,seed,rest,.35,30));
  inputs=[];history=[];view=null;hand=null;outcome='';age=0;
  $('genes').textContent=JSON.stringify(specimens.cards[variant],null,2);
  $('lineage').textContent=note;
}
function growPair(){
  variant=+$('gene').value;delay=+$('delay').value;
  board=specimens.boards[variant];
  note='Seed 701 · '+board.body.tag*1000+' ms · delay '+delay/10+' s\n16 shadows and 16 brakes each';
  const long=$('long').checked;
  note+=long?' · extended shade':' · brief shade';
  start([true,false].map(flag=>(long?extended:childhood)(board,seed,flag,delay).brain.rest));
  resumeLive();stepLive();
}
function advance(input){
  if(input.clear) pair.forEach(h=>Object.assign(h.brain,birth(board,seed,h.brain.rest)));
  const frames=pair.map((h,i)=>{
    if(input.released) HyperBench.forget(h.brain.strain);
    if(!input.freeze) HyperBench.springs(h.brain,board.material.contraction);
    const shadow=input.hand?.[i];
    const frame=h.tick({lamp:input.lamp,noise:input.noise,shadow,depth:shadow ? .65 : 0,grip:input.age===12&&!!shadow},
      {freeze:input.freeze});
    return {...frame,shadow,state:structuredClone(h.brain)};
  });
  if(input.hand&&input.age===12) outcome=frames.map((f,i)=>(i?'B':'A')+(f.caught?' held':' clear')+' · '+Math.round(f.clearance*100)+' cm').join('     ');
  inputs.push(input);history.push({frames,outcome,age:input.age});
  if(history.length>600) history.shift();
}
function stepLive(clear=false){
  const noise=$('quiet').checked?0:2*rng()-1;
  advance({hand,age,noise,lamp:+$('lamp').value,freeze:$('freeze').checked,clear,released});
  released=false;
  if(hand&&++age>16) hand=null;
  render();
}
function resumeLive(){
  view=null;paused=false;$('pause').textContent='Pause';
}
function reach(dx=0,dy=0){
  resumeLive();age=0;outcome='';
  hand=pair.map(h=>{const [x,y]=h.position();return [x+dx,y+dy];});
}
function pointer(e){
  const box=canvas.getBoundingClientRect();
  const x=(e.clientX-box.left)*760/box.width,y=(e.clientY-box.top)*540/box.height%270;
  if(large||x>500)return;
  reach((x-250)/zoom,(y-143)/zoom);
}
canvas.onpointerdown=e=>{manual=true;canvas.setPointerCapture(e.pointerId);pointer(e);};
canvas.onpointermove=e=>{if(manual)pointer(e);};
canvas.onlostpointercapture=()=>manual=false;

function drawHand(x,y){
  ctx.save();ctx.translate(x,y);
  pen.smudge(0,0,136,136,{a:.6});
  pen.circle(0,0,60,{w:1.6,a:.6});
  const outline=[[-32,-165],[-41,-95],[-62,-49],[-63,-17],[-53,-12],[-40,-35],
    [-39,9],[-30,16],[-24,9],[-20,-21],[-17,22],[-7,26],[0,18],[1,-15],
    [6,17],[16,21],[22,14],[22,-23],[29,2],[38,6],[44,0],[46,-55],[30,-100],[32,-165]];
  pen.hatchPoly(outline,{a:.32,spacing:4});pen.nervous(outline,{w:1.7});
  ctx.restore();
}
function cloud(s,cx,cy,r){
  const pts=board.geometry.xyz.map(([x,y,z])=>[cx+r*(x+.28*(z-1.6)),cy+r*(y*.7+.54*(z-1.6))]);
  board.bonds.forEach(([i,j],k)=>{
    const retained=s.rest[k]/.06, elastic=Math.min(1,s.strain[k]/.1);
    ctx.strokeStyle=elastic>.12?Pyro.tint('ash',.35+.6*elastic):Pyro.tint('ember',.09+.9*retained);
    ctx.lineWidth=.6+retained*2+elastic*2;
    ctx.beginPath();ctx.moveTo(...pts[i]);ctx.lineTo(...pts[j]);ctx.stroke();
  });
  pts.forEach(([x,y],i)=>pen.ball(x,y,2+Math.min(7,Math.abs(s.activity[i])*16),
    {wash:Pyro.tint(s.activity[i]>0?'ember':'ash',.5),seed:i}));
}
function render(){
  const idx=view??history.length-1, item=history[idx];
  if(!item)return;
  pen.ground(760,540,41);
  const metrics=[];
  item.frames.forEach(({position,action,light,state:s,shadow,restrained},i)=>{
    ctx.save();ctx.translate(0,i*270);ctx.beginPath();ctx.rect(0,0,760,270);ctx.clip();
    const toScreen=([x,y])=>[250+(x-position[0])*zoom,143+(y-position[1])*zoom];
    if(!large){
      for(let k=0;k<10;k++){
        const x=(k*55-position[0]*zoom%55);
        pen.seg(x,0,x,270,{a:.09});pen.seg(0,x,490,x,{a:.09});
      }
      pen.trail(history.slice(Math.max(0,idx-39),idx+1).map(h=>toScreen(h.frames[i].position)),{w:4,a:.7});
      if(shadow)drawHand(...toScreen(shadow));
      pen.smudge(255,154,38,19);pen.ball(250,143,20,{wash:Pyro.tint(i?'ash':'ember',.28)});
      pen.nervous([[231,139],[240,143],[253,144],[269,138]]);
      for(const x of [243,257]) pen.ball(x,135,2.7,{wash:Pyro.ink(.9)});
      pen.arrow(250,143,250+action.speed*310*Math.cos(action.heading),143+action.speed*310*Math.sin(action.heading));
      pen.seg(488,12,488,258,{a:.45});pen.seg(25,232,25+.1*zoom,232);
      pen.label('10 cm',25,253,{size:16});
    }
    cloud(s,large?380:622,139,large?112:81);
    pen.label(i?'B   /   Unrelated':'A   /   Paired',20,31,{size:23,bold:true});
    pen.label((restrained?'Held  ·  ':'')+light.toFixed(1)+' light  /  '+(100*action.speed).toFixed(1)+' cm/s',large?520:260,250,{size:17});
    pen.label('Memory   '+(100*meanValue(s.rest)/.06).toFixed(1)+'%',large?554:545,30,{size:18});
    metrics.push((i?'B':'A')+'   pulse '+s.dose.toFixed(2)+' · response '+s.prediction.toFixed(2)+'\n    '+s.rest.filter(v=>v>=.06).length+' / '+s.rest.length+' bonds saturated');
    ctx.restore();
  });
  pen.nervous([[0,269],[375,270],[760,269]]);
  $('metrics').textContent=metrics.join('\n');
  $('event').textContent=item.outcome||(item.frames[0].shadow?'Closing in '+((12-item.age)/10).toFixed(1)+' s':'A and B · tracking each ball');
  $('scrub').max=history.length-1;$('scrub').value=idx;
  $('time').textContent=view===null?'Live':((idx-history.length+1)/10).toFixed(1)+' s';
  $('level').textContent=$('lamp').value;
}
$('pause').onclick=()=>{if(paused)resumeLive();else{paused=true;$('pause').textContent='Resume';}};
$('reach').onclick=()=>reach();
$('interrupt').onclick=()=>{hand=null;outcome='Hand lifted';};
$('dim').onclick=()=>{$('lamp').value=+$('lamp').value>35?21:60;resumeLive();};
$('lamp').oninput=resumeLive;
$('anatomy').onclick=()=>{large=!large;$('anatomy').textContent=large?'Show habitat':'Magnify tissue';render();};
$('grow').onclick=growPair;
$('clear').onclick=()=>{resumeLive();stepLive(true);};
$('birth').onclick=()=>{note='Newborn pair · '+board.body.tag*1000+' ms';start([null,null]);resumeLive();stepLive();};
$('scrub').oninput=()=>{paused=true;view=+$('scrub').value;$('pause').textContent='Resume';render();};
$('live').onclick=resumeLive;
$('save').onclick=()=>{
  saved=structuredClone({originRest,inputs,released,hand,age,variant,delay,note,lamp:$('lamp').value,freeze:$('freeze').checked,quiet:$('quiet').checked});
  $('restore').disabled=false;
};
$('restore').onclick=()=>{
  variant=saved.variant;delay=saved.delay;board=specimens.boards[variant];note=saved.note;
  $('gene').value=variant;$('delay').value=delay;$('lamp').value=saved.lamp;$('freeze').checked=saved.freeze;
  $('quiet').checked=saved.quiet;
  start(saved.originRest);saved.inputs.forEach(input=>{if(input.noise!==0)rng();advance(input);});hand=saved.hand;age=saved.age;released=saved.released;
  paused=true;$('pause').textContent='Resume';render();
};
growPair();
setInterval(()=>{if(!paused)stepLive();},100);</script>
<script data-pin="#stage">/* Keeps a page's animated or interactive part in view while the text and controls scroll (owner, 2026-12-08).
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
</script></body></html>
