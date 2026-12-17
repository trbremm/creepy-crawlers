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
<main><header><div><small>Frankenbolt &nbsp; / &nbsp; Phase II</small><h1>@@AG:fields:h1@@</h1></div>
<a href="shadow.html">Two childhoods ↗</a></header>
<div class="layout"><div id="stage">
<canvas width="1560" height="960" aria-label="Rotatable living spring cloud with a close-up of the first sprout"></canvas>
<div class="pad"><div class="row"><button id="play" class="primary">@@AG:fields:button@@</button><button id="block">@@AG:fields:button-2@@</button><button id="skip">@@AG:fields:button-3@@</button><button id="reset">@@AG:fields:button-4@@</button></div>
<output id="clock"></output></div></div>
<aside>
<div data-material="Living springs">Advance a block. Each new bond begins with a fresh material history.</div>
<section><small>01 &nbsp; Continue a lifetime</small><h2 id="status"></h2>
<p>@@AG:fields:p@@</p>
<label>@@AG:fields:label@@ <select id="origin"><option value="paired">@@AG:fields:option@@</option><option value="independent">@@AG:fields:option-2@@</option></select></label>
<label>@@AG:fields:label-2@@ <select id="mode"><option value="local">@@AG:fields:option-3@@</option><option value="immediate">@@AG:fields:option-4@@</option><option value="fixed">@@AG:fields:option-5@@</option></select></label>
<label><input type="checkbox" id="free"> Remove further brakes</label>
<output id="proof"></output></section>
<section><small>02 &nbsp; What grows</small><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p></section>
<section><small>03 &nbsp; The test</small><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p></section>
</aside></div></main>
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
<script type="module">const specimens={"board": {"format": "field-board-v1", "program": {"version": 1, "names": ["root/@travel", "root/@probe", "root/tissue"], "depth": 1, "inputs": {"travel": [0, "arrow64"], "probe": [1, "arrow64"]}, "outputs": {"response": [2, "arrow64"]}, "steps": [[2, "fly_field_adder", [[0, 0, "0"], [1, 0, "0"]]]]}, "part": {"kernel": "fly_field_adder", "seed": 1, "density": 1, "alpha": 0.5, "weights": {"n": 48, "W": {"i": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 14, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 15, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 17, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 18, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 19, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 20, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 21, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 22, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 23, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 25, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 26, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 27, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 29, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 31, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 32, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 33, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 34, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 35, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 36, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 37, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 38, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 40, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 41, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 42, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 44, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 45, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 46, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47, 47], "j": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 31, 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 0, 1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 24, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 24, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 17, 18, 25, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 26, 27, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 28, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21, 22, 29, 30, 31, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 19, 20, 21, 22, 23, 30, 31, 0, 1, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 44, 45, 46, 47, 0, 1, 2, 10, 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22, 23, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 45, 46, 47, 0, 1, 2, 3, 4, 10, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 44, 45, 46, 47, 0, 1, 2, 3, 12, 13, 14, 15, 16, 17, 18, 20, 21, 22, 23, 24, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 47, 0, 1, 2, 3, 4, 5, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 26, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 47, 0, 1, 2, 3, 4, 5, 6, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 27, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 0, 1, 2, 3, 4, 5, 6, 7, 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 26, 27, 28, 29, 31, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 0, 1, 2, 3, 4, 5, 6, 7, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 29, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 16, 18, 19, 20, 21, 22, 23, 25, 26, 27, 28, 29, 30, 31, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 2, 3, 4, 5, 6, 7, 8, 9, 10, 16, 18, 20, 21, 22, 23, 24, 26, 27, 28, 29, 30, 31, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 20, 21, 22, 23, 24, 25, 27, 28, 29, 30, 31, 32, 36, 39, 40, 41, 42, 43, 44, 45, 46, 47, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 21, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 40, 41, 42, 43, 44, 45, 46, 47, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 17, 18, 22, 23, 24, 25, 26, 27, 29, 30, 31, 32, 33, 34, 35, 36, 40, 41, 42, 43, 44, 45, 46, 47, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 18, 22, 23, 24, 25, 26, 27, 28, 30, 31, 32, 33, 34, 35, 36, 40, 41, 42, 43, 44, 45, 46, 47, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 24, 25, 26, 27, 28, 29, 31, 32, 33, 34, 35, 36, 37, 42, 43, 44, 45, 46, 47, 0, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 42, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 26, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 27, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 27, 28, 29, 30, 31, 32, 33, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 28, 29, 30, 31, 32, 33, 34, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 35, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 30, 31, 32, 33, 34, 35, 36, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 32, 33, 34, 35, 36, 37, 39, 40, 41, 42, 43, 44, 45, 46, 47, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 32, 33, 34, 35, 36, 37, 38, 40, 41, 42, 43, 44, 45, 46, 47, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 32, 33, 34, 35, 36, 37, 38, 39, 41, 42, 43, 44, 45, 46, 47, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 32, 33, 34, 35, 36, 37, 38, 39, 40, 42, 43, 44, 45, 46, 47, 18, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 44, 45, 46, 47, 16, 18, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 45, 46, 47, 16, 17, 18, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 46, 47, 16, 17, 18, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 47, 16, 17, 18, 19, 20, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46], "w": [0.115046, -0.14899, 0.009238, 0.320278, 0.512842, 0.515762, 0.274282, 0.251269, 0.387323, 0.450953, 0.445378, 0.436993, 0.203353, -0.105874, -0.095865, 0.042511, 0.194361, 0.365771, 0.351979, 0.39181, 0.366001, 0.263627, 0.051497, 0.010325, 0.009517, -0.114594, -0.117687, -0.06748, 0.219587, 0.49208, 0.508879, 0.322349, 0.248064, 0.361499, 0.363072, 0.515022, 0.512088, 0.410399, 0.085508, -0.124705, 0.002186, 0.049588, 0.205866, 0.218405, 0.328198, 0.360833, 0.303131, 0.082037, 0.022997, -0.134119, -0.086222, -0.114056, -0.075272, 0.192702, 0.272623, 0.508577, 0.414332, 0.46972, 0.363146, 0.504541, 0.467821, 0.518594, 0.335492, 0.07259, 0.003803, 0.086975, 0.099318, 0.300464, 0.427487, 0.475968, 0.280707, 0.190455, 0.029205, 0.001508, 0.119122, -0.050208, -0.137215, -0.122075, -0.113769, -0.080922, 0.270616, 0.439195, 0.418682, 0.515167, 0.512906, 0.491131, 0.514755, 0.48188, 0.312031, 0.008053, 0.003915, 0.095697, 0.246048, 0.415598, 0.311228, 0.328812, 0.172673, 0.074622, 0.001611, 0.328245, 0.152773, -0.097618, 0.023529, -0.058347, -0.153831, 0.038103, 0.270853, 0.28525, 0.517584, 0.518554, 0.440321, 0.44089, 0.488052, 0.491388, 0.000308, 0.043104, 0.192919, 0.438132, 0.405107, 0.490434, 0.384341, 0.272141, 0.048869, 0.00998, 1.8e-05, 0.508955, 0.48803, 0.192381, -0.145843, -0.091345, -0.013308, -0.099334, 0.124465, 0.189843, 0.514998, 0.481895, 0.312696, 0.25001, 0.22598, 0.394484, 0.000123, 0.034683, 0.275364, 0.313024, 0.488008, 0.466089, 0.393748, 0.133534, 0.031923, 0.000839, 0.502197, 0.509338, 0.334999, -0.053537, -0.137521, -0.129041, -0.130443, -0.092979, -0.046112, 0.282326, 0.444248, 0.506905, 0.481478, 0.383057, 0.45604, 0.002278, 0.097372, 0.123122, 0.317126, 0.366797, 0.362365, 0.192909, 0.102086, 0.021031, 0.000146, 0.2637, 0.319941, 0.501778, 0.27111, 0.13456, -0.047008, -0.117905, -0.052097, -0.130776, 0.037866, 0.312632, 0.498659, 0.50479, 0.285081, 0.274519, 0.004024, 0.013815, 0.161837, 0.319068, 0.408778, 0.362232, 0.30313, 0.150053, 0.021981, 0.001393, 0.238555, 0.243142, 0.401077, 0.447638, 0.350596, 0.217029, -0.092172, -0.091632, -0.016403, -0.135007, 0.085898, 0.355406, 0.457478, 0.423892, 0.340237, 0.001941, 0.031707, 0.145458, 0.270139, 0.324816, 0.361222, 0.250634, 0.105036, 0.028619, 0.372674, 0.35826, 0.46038, 0.420438, 0.345778, 0.248953, -0.069733, -0.132057, 0.115866, -0.129099, -0.058167, 0.211836, 0.295933, 0.513024, 0.474623, 0.02128, 0.027275, 0.11953, 0.233643, 0.303683, 0.379922, 0.297589, 0.188747, 0.088359, 0.433596, 0.358074, 0.352718, 0.513761, 0.512783, 0.512858, 0.272596, 0.057076, -0.141, -0.132894, -0.111523, -0.091886, -0.020121, 0.387185, 0.506674, 0.145665, 0.015567, 0.000108, 0.004317, 0.034426, 0.12172, 0.304347, 0.311257, 0.351186, 0.273505, 0.475916, 0.51309, 0.491135, 0.512199, 0.506211, 0.466617, 0.448628, 0.34216, 0.103638, -0.016257, -0.126531, -0.237563, -0.117261, 0.053218, 0.267447, 0.269295, 0.130194, 0.031809, 0.000204, 0.008855, 0.107418, 0.152934, 0.326689, 0.343116, 0.422595, 0.515231, 0.480111, 0.508932, 0.449042, 0.323274, 0.521249, 0.485271, 0.225874, 0.050343, -0.174212, 0.187988, 0.090063, -0.121338, 0.09859, 0.504511, 0.374289, 0.17785, 0.014326, 0.000545, 4e-05, 0.009422, 0.146814, 0.237631, 0.49409, 0.553069, 0.317163, 0.430683, 0.511853, 0.511125, 0.422028, 0.240254, 0.480072, 0.50002, 0.459431, 0.320262, 0.003622, -0.113293, -0.201097, -0.143998, 0.022447, 0.337209, 0.295833, 0.142596, 0.015555, 0.000371, 0.006653, 0.0275, 0.234648, 0.341489, -0.063572, 0.053377, 0.342258, 0.474988, 0.482751, 0.224925, 0.394232, 0.290541, 0.435658, 0.516854, 0.354597, -0.048107, -0.038997, -0.139203, -0.099446, 0.315152, 0.429263, 0.377414, 0.215466, 0.091255, 0.024346, 0.002778, 3.6e-05, 0.082243, 0.236895, -0.106562, -0.153002, 0.043355, 0.246819, 0.491481, 0.398235, 0.472949, 0.283986, 0.355756, 0.487251, 0.50332, 0.140886, 0.16284, -0.100913, -0.054727, 0.195363, 0.3706, 0.431074, 0.339093, 0.265063, 0.171236, 0.073109, 0.00191, 0.016433, 0.106119, 0.077149, 0.00394, 0.003567, 0.039901, 0.281816, 0.49973, 0.519501, 0.575456, 0.541872, 0.35814, -0.14807, 0.121819, 0.486831, 0.383707, 0.083865, 0.013214, 0.000365, 0.000368, 0.001453, 0.009983, 0.130787, 0.512668, 0.390107, -0.12301, -0.018317, 0.650646, 0.59944, 0.619177, 0.463103, 0.297954, 0.137588, 0.00303, 1.2e-05, 0.031272, 0.144288, 0.345693, 0.474958, 0.351046, 0.092516, 0.006718, 0.028914, 0.252954, 0.575022, 0.529953, 0.588155, 0.579586, -0.143254, -0.142108, 0.113254, 0.471716, 0.366627, 0.071632, 0.002501, 0.078528, 0.306549, 0.340987, -0.004648, 0.485046, 0.486309, 0.610822, 0.531081, 0.409852, 0.315599, 0.041895, 0.002947, 0.003118, 0.046838, 0.214091, 0.581857, 0.392286, 0.165009, 0.01506, 0.000542, 0.000197, 0.062156, 0.323995, 0.283123, 0.592159, 0.588102, 0.083092, -0.14886, -0.125052, 0.00481, 0.324919, 0.506302, 0.233408, 0.050628, 0.001384, 0.016906, 0.089059, 0.504582, 0.345232, 0.391542, 0.410201, 0.594712, 0.611904, 0.611867, 0.590989, 0.349021, 0.151762, 0.036562, 0.002487, 0.000662, 7.5e-05, 0.001487, 0.018811, 0.138642, 0.578355, 0.421049, 0.192286, 0.007384, 0.025879, 0.030452, 0.41116, 0.570514, 0.476577, 0.001971, -0.098781, -0.144165, 0.094172, 0.509991, 0.306108, 0.036808, 0.096506, 0.438518, 0.149951, 0.197769, 0.452696, 0.518425, 0.599756, 0.643884, 0.459571, 0.224863, 0.047327, 0.00188, 0.011584, 0.594358, 0.569576, 0.534639, 0.189676, 0.081155, 0.000222, 0.000952, 0.000696, 0.176951, 0.483009, 0.393903, 0.452585, -0.032683, -0.142146, -0.106577, -0.041907, 0.344596, 0.493367, 0.105905, 0.006735, 0.013788, 0.14622, 0.045532, 0.058994, 0.284931, 0.392952, 0.616317, 0.711438, 0.647829, 0.482189, 0.301067, 0.157855, 0.06383, 0.004938, 0.57771, 0.583794, 0.589071, 0.456042, 0.353312, 0.063718, 0.004186, 0.044677, 0.315211, 0.083768, 0.369365, 0.347815, 0.180032, -0.13925, -0.142765, 0.029669, 0.3783, 0.393805, 0.092704, 3.2e-05, 0.011413, 0.000866, 0.001042, 0.060992, 0.144368, 0.473873, 0.61322, 0.610955, 0.50475, 0.377364, 0.302248, 0.172882, 0.00095, 0.453314, 0.520218, 0.554868, 0.591298, 0.581777, 0.476839, 0.183062, 0.007126, 0.004808, 0.130157, 0.012832, 0.070099, 0.492339, 0.510375, 0.12253, -0.143327, -0.140646, -0.028971, 0.384206, 0.496563, 0.091908, 0.013918, 0.000862, 0.001358, 0.00449, 0.019717, 0.289506, 0.426619, 0.458122, 0.459212, 0.439926, 0.47247, 0.398999, 0.050239, 0.006162, 0.000417, 0.094692, 0.15746, 0.501277, 0.548481, 0.592844, 0.541232, 0.24231, 0.025915, 0.003378, 0.000368, 0.002543, 0.232243, 0.299619, 0.370779, 0.002043, -0.058409, -0.12063, 0.036102, 0.378283, 0.351478, 0.086491, 0.012283, 0.000473, 0.004394, 0.212517, 0.329436, 0.398686, 0.477102, 0.545457, 0.643087, 0.58524, 0.251158, 0.065867, 0.022232, 0.005508, 0.000577, 0.017924, 0.041768, 0.345592, 0.554965, 0.538404, 0.541277, 0.54775, 0.302905, 0.059176, 0.050189, 0.00036, 0.048901, 0.034986, 0.476171, 0.400645, -0.052302, -0.142385, -0.141461, -0.009475, 0.456351, 0.428978, 0.176182, 0.006593, 0.000942, 0.058155, 0.091749, 0.136893, 0.274912, 0.433139, 0.639148, 0.672971, 0.404266, 0.169917, 0.10977, 0.048472, 0.00491, 0.052499, 0.323431, 0.583337, 0.564415, 0.587467, 0.546248, 0.277323, 0.22549, 0.007802, 0.001429, 0.001343, 0.101034, 0.387487, 0.369536, 0.113566, -0.141024, -0.077919, 0.057115, 0.409817, 0.49663, 0.079078, 0.012055, 0.006736, 0.005372, 0.009587, 0.084237, 0.288377, 0.553831, 0.695782, 0.547267, 0.335932, 0.314043, 0.212448, 0.033642, 0.002599, 0.138715, 0.469841, 0.587082, 0.583212, 0.592686, 0.487002, 0.426558, 0.063651, 0.000364, 6.6e-05, 0.009742, 0.006401, 0.090446, 0.498147, 0.414907, 0.00251, -0.096375, -0.139844, 0.138453, 0.427289, 0.266545, 0.06141, 0.000902, 0.000123, 0.010495, 0.131797, 0.41386, 0.618545, 0.558845, 0.402823, 0.430741, 0.354456, 0.081638, 0.002904, 0.088932, 0.24865, 0.369681, 0.585738, 0.561861, 0.535392, 0.234594, 0.016588, 0.016309, 0.13018, 3.2e-05, 0.094348, 0.346921, 0.44622, 0.018135, -0.15141, -0.141789, 0.001098, 0.501931, 0.36849, 0.041803, 0.001772, 4.8e-05, 0.021461, 0.186994, 0.469222, 0.510604, 0.50132, 0.604289, 0.56889, 0.282916, 0.017566, 0.05784, 0.195969, 0.530793, 0.586395, 0.591681, 0.535012, 0.207853, 0.260898, 0.012275, 0.509569, 0.07825, 0.016482, 0.014162, 0.08465, 0.43225, 0.40393, 0.102138, -0.142535, -0.104845, 0.088779, 0.401216, 0.236489, 0.071378, 0.030046, 0.000642, 0.000655, 0.001684, 0.040367, 0.266648, 0.33879, 0.470003, 0.649943, 0.685458, 0.463617, 3.2e-05, 0.00149, 0.040225, 0.290638, 0.47283, 0.533441, 0.551051, 0.302288, 0.422371, 0.053092, 6.3e-05, 0.380558, 0.311838, 0.088565, 0.000894, 0.012276, 0.181547, 0.504922, 0.395288, -0.032707, -0.036273, -0.141605, 0.093776, 0.421341, 0.230928, 0.136189, 0.018859, 0.006571, 5.2e-05, 0.008693, 0.138772, 0.220268, 0.441116, 0.640959, 0.712771, 0.57549, 0.000261, 0.040544, 0.201459, 0.354766, 0.578337, 0.562544, 0.533925, 0.439241, 0.151905, 0.029095, -0.098751, 0.348122, 0.49598, 0.092291, 0.013244, 0.006639, 0.079451, 0.269729, 0.502993, 0.092534, -0.108725, -0.095661, 0.578351, 0.443569, 0.379929, 0.155127, 0.047195, 0.001735, 0.00351, 0.007899, 0.173448, 0.410876, 0.572465, 0.571166, 0.016594, 0.002482, 0.053622, 0.16681, 0.493664, 0.575635, 0.433786, 0.573488, 0.427124, 0.192829, -0.084811, 0.014237, 0.384232, 0.421016, 0.139823, 0.011253, 0.001376, 0.000947, 0.012085, 0.062008, 0.36452, 0.404682, 0.160306, -0.10017, 0.631969, 0.534865, 0.512353, 0.318839, 0.148078, 0.03181, 1.5e-05, 0.067923, 0.248639, 0.44761, 0.517653, 0.156124, 0.545435, 0.563208, 0.241816, 0.072851, 0.001377, 0.001469, 0.069169, 0.393275, 0.575055, 0.368268, 0.225212, -0.146141, -0.132513, -0.056817, 0.165569, 0.438033, 0.475579, 0.470896, 0.463001, 0.324648, 0.422054, 0.473165, 0.327085, 0.16055, -0.042022, -0.134372, 0.323677, 0.54367, 0.579227, 0.330142, 0.098569, 0.001719, 0.002944, 0.124991, 0.391107, 0.57852, 0.469116, 0.184648, 0.025411, -0.145957, 0.029789, 0.321927, 0.514029, 0.499893, 0.466057, 0.267878, 0.322914, 0.366722, 0.417863, 0.30279, 0.077414, -0.148579, 0.251997, 0.281359, 0.313842, 0.568945, 0.447844, 0.101334, 0.007446, 0.000744, 7.6e-05, 0.050019, 0.225551, 0.564949, 0.507662, -0.130902, -0.124062, -0.116189, -0.103971, 0.077982, 0.41579, 0.485773, 0.511309, 0.355896, 0.348945, 0.296461, 0.498934, 0.47097, 0.326268, 0.000852, 0.56606, 0.475649, 0.283709, 0.497291, 0.569474, 0.250142, 0.034413, 0.007232, 0.001067, 0.031572, 0.272336, 0.522367, -0.126538, -0.144234, 0.045269, -0.128408, -0.136592, 0.165372, 0.323198, 0.470756, 0.449902, 0.383832, 0.263323, 0.514127, 0.518066, 0.492755, 0.130328, 0.477305, 0.576962, 0.264422, 0.289339, 0.23947, 0.556722, 0.478979, 0.349237, 0.098787, 0.01109, 0.0002, 0.001055, 0.010526, 0.079294, 0.251988, 0.156747, 0.125233, -0.106004, -0.143664, 0.005948, -0.129393, -0.020014, 0.173613, 0.397289, 0.494977, 0.466561, 0.506832, 0.512547, 0.518745, 0.336895, 0.225093, 0.494614, 0.313465, 0.117195, -0.148647, 0.256093, 0.578757, 0.503656, 0.153264, 0.008642, 0.002755, 0.052097, 0.44974, 0.395822, 0.132821, -0.025662, -0.090341, -0.15012, -0.086698, 0.173402, 0.399813, 0.513997, 0.346634, 0.444494, 0.323242, 0.331313, 0.513399, 0.005, 0.072029, 0.541064, 0.567334, 0.167902, 0.292239, 0.57045, 0.575866, 0.241647, 0.016307, 0.486662, 0.512732, 0.386043, 0.173842, -0.154904, -0.020179, -0.121287, -0.061764, 0.171561, 0.435888, 0.434265, 0.430419, 0.230299, 0.176841, 0.417271, 2e-05, 0.005049, 0.265767, 0.381716, 0.548448, 0.519219, 0.570287, 0.553749, 0.47889, 0.152579, 0.018546, 0.49203, 0.506627, 0.462285, 0.278155, -0.140817, -0.182219, -0.039915, -0.093663, -0.136599, 0.022946, 0.440705, 0.491357, 0.475157, 0.387471, 0.501915, 0.062939, 0.08034, 0.492065, 0.575547, 0.582644, 0.448407, 0.58484, 0.495156, 0.240632, 0.037372, 0.002876, 8.5e-05, 0.483796, 0.473411, 0.51955, 0.459667, 0.022558, -0.037327, -0.115128, -0.099148, -0.045624, -0.197757, 0.079084, 0.248404, 0.468829, 0.523518, 0.516412, 0.00392, 0.00291, 0.255273, 0.482156, 0.5582, 0.170845, 0.20926, 0.427404, 0.580331, 0.312207, 0.067366, 0.013923, 0.324822, 0.258185, 0.35531, 0.437074, 0.400225, 0.37986, 0.2451, -0.00385, -0.158176, -0.009003, -0.053964, 0.213334, 0.392945, 0.513041, 0.50994, 0.000996, 0.098194, 0.275634, 0.567944, 0.319438, 0.058307, -0.026475, 0.24044, 0.559702, 0.421358, 0.219353, 0.00547, 2.3e-05, 0.406713, 0.298855, 0.33455, 0.357197, 0.502141, 0.512687, 0.476876, 0.289481, -0.032216, -0.139426, -0.162214, 0.063573, 0.195366, 0.349764, 0.487809, 0.001558, 0.088724, 0.419653, 0.58389, 0.444965, 0.422088, 0.510473, 0.541134, 0.372191, 0.013347, 0.48449, 0.364808, 0.305259, 0.262567, 0.476898, 0.363412, 0.434421, 0.45825, 0.149939, -0.118737, -0.088009, -0.142418, -0.120428, 0.01823, 0.325539, 0.054054, 0.000122, 0.010759, 0.114063, 0.305081, 0.547219, 0.587873, 0.524176, 0.560671, 0.578812, 0.308793, 0.120933, 0.230948, 0.406363, 0.488892, 0.516561, 0.502973, 0.469499, 0.437283, 0.493689, 0.264681, 0.082405, -0.156887, -0.138516, 0.079123, -0.158278, -0.113471, 0.238741, 0.004999, 0.002319, 0.000675, 0.035702, 0.185777, 0.500994, 0.579178, 0.291854, 0.164043, 0.170438, 0.576126, 0.410356, 0.178086, 0.369863, 0.474758, 0.509128, 0.510054, 0.326628, 0.221585, 0.450471, 0.491349, 0.400684, 0.103795, -0.037381, -0.171071, 0.079646, -0.128626, 0.517008, 0.074926, 0.029054, 0.008451, 0.07859, 0.344279, 0.535425, 0.377238, 0.005653, -0.156319, 0.370801, 0.5712, 0.060427, 0.269667, 0.381764, 0.504383, 0.511641, 0.324806, 0.164871, 0.353199, 0.501461, 0.511733, 0.344778, 0.210512, -0.132675, -0.110829, -0.151079, 0.555786, 0.361622, 0.230766, 0.018417, 0.007806, 0.000918, 0.008157, 0.057075, 0.141399, 0.462925, 0.565438, 0.37244, 0.389117, 0.498964, -0.123987, -0.116499, -0.025997, 0.188498, 0.32258, 0.517355, 0.41024, 0.486333, 0.512533, 0.512856, 0.467827, 0.354386, -0.031133, -0.149277, -0.088956]}, "base": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -0.00269, 0.00392, 0.00604, 0.00251, -0.00282, -0.00559, -0.00513, -0.00382, -0.00326, -0.00241, -3e-05, 0.00243, 0.00174, -0.00295, -0.00793, -0.00816, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "A": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, -1.21347, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "isf": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], "sl": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2], "rd": [[-0.095, -0.08124], [-0.05668, -0.11141], [-0.00973, -0.12462], [0.0387, -0.11886], [0.08124, -0.095], [0.11141, -0.05668], [0.12462, -0.00973], [0.11886, 0.0387], [0.095, 0.08124], [0.05668, 0.11141], [0.00973, 0.12462], [-0.0387, 0.11886], [-0.08124, 0.095], [-0.11141, 0.05668], [-0.12462, 0.00973], [-0.11886, -0.0387], [-0.10311, 0.07066], [-0.1223, 0.02583], [-0.12288, -0.02294], [-0.10474, -0.06822], [-0.07066, -0.10311], [-0.02583, -0.1223], [0.02294, -0.12288], [0.06822, -0.10474], [0.10311, -0.07066], [0.1223, -0.02583], [0.12288, 0.02294], [0.10474, 0.06822], [0.07066, 0.10311], [0.02583, 0.1223], [-0.02294, 0.12288], [-0.06822, 0.10474], [-0.06567, 0.10636], [-0.10137, 0.07313], [-0.12164, 0.02877], [-0.12339, -0.01997], [-0.10636, -0.06567], [-0.07313, -0.10137], [-0.02877, -0.12164], [0.01997, -0.12339], [0.06567, -0.10636], [0.10137, -0.07313], [0.12164, -0.02877], [0.12339, 0.01997], [0.10636, 0.06567], [0.07313, 0.10137], [0.02877, 0.12164], [-0.01997, 0.12339]], "fa": [[-0.76002, -0.6499], [-0.45346, -0.89128], [-0.07786, -0.99696], [0.30958, -0.95087], [0.6499, -0.76002], [0.89128, -0.45346], [0.99696, -0.07786], [0.95087, 0.30958], [0.76002, 0.6499], [0.45346, 0.89128], [0.07786, 0.99696], [-0.30958, 0.95087], [-0.6499, 0.76002], [-0.89128, 0.45346], [-0.99696, 0.07786], [-0.95087, -0.30958], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0]], "fb": [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [-0.52537, 0.85087], [-0.81099, 0.58505], [-0.97315, 0.23016], [-0.98716, -0.15976], [-0.85087, -0.52537], [-0.58505, -0.81099], [-0.23016, -0.97315], [0.15976, -0.98716], [0.52537, -0.85087], [0.81099, -0.58505], [0.97315, -0.23016], [0.98716, 0.15976], [0.85087, 0.52537], [0.58505, 0.81099], [0.23016, 0.97315], [-0.15976, 0.98716]]}}, "geometry": {"checkpoint": "6f3cf7eba1776aef27e708876400282176ca90e75d0546d6ee44d3570d6b3a75", "xyz": [[-0.46275320649147034, -0.44482943415641785, 0.5604656934738159], [-0.34807851910591125, -0.5530615448951721, 0.5043768286705017], [-0.0803949311375618, -0.6137884259223938, 0.5325875878334045], [0.1908445507287979, -0.464606910943985, 0.4912644624710083], [0.38728976249694824, -0.3971283733844757, 0.5517034530639648], [0.6026195287704468, -0.28524836897850037, 0.5328176617622375], [0.5456265807151794, -0.06147640198469162, 0.4698192775249481], [0.5919018387794495, 0.24395529925823212, 0.4908253252506256], [0.4525356888771057, 0.4382689297199249, 0.46910399198532104], [0.3374314606189728, 0.4443037509918213, 0.48769524693489075], [0.049090612679719925, 0.5895472764968872, 0.47867316007614136], [-0.2288188338279724, 0.47629669308662415, 0.45787250995635986], [-0.365207314491272, 0.4783395230770111, 0.5928276777267456], [-0.49763405323028564, 0.35520556569099426, 0.46277374029159546], [-0.6419245600700378, 0.03968397155404091, 0.5246058106422424], [-0.582291841506958, -0.1974000185728073, 0.5510179400444031], [-0.5987102389335632, 0.5036354064941406, 1.5945374965667725], [-0.8381906747817993, 0.19454988837242126, 1.5785918235778809], [-0.7467202544212341, -0.16849325597286224, 1.6191550493240356], [-0.7966586351394653, -0.4524278938770294, 1.6487517356872559], [-0.4530104696750641, -0.6793901324272156, 1.6445136070251465], [-0.1834351271390915, -0.8176332712173462, 1.5924766063690186], [0.16877835988998413, -0.7740268707275391, 1.5401225090026855], [0.4210060238838196, -0.6975978016853333, 1.610372543334961], [0.6422341465950012, -0.4668819308280945, 1.5568740367889404], [0.8086953163146973, -0.15787373483181, 1.5615921020507812], [0.8467390537261963, 0.09644737839698792, 1.5489096641540527], [0.7477859854698181, 0.47398534417152405, 1.586377739906311], [0.4627196192741394, 0.6846140027046204, 1.5723010301589966], [0.2500416338443756, 0.7864353060722351, 1.609320878982544], [-0.20848895609378815, 0.7884219884872437, 1.5699272155761719], [-0.4446581304073334, 0.6562135815620422, 1.566192388534546], [-0.35783103108406067, 0.46095404028892517, 2.469141721725464], [-0.4685541093349457, 0.3873215317726135, 2.5352401733398438], [-0.541063666343689, 0.19313541054725647, 2.4731576442718506], [-0.567803144454956, 0.000866815447807312, 2.5305747985839844], [-0.3832321763038635, -0.2729922831058502, 2.47511887550354], [-0.3839273452758789, -0.47887924313545227, 2.4382357597351074], [-0.21763873100280762, -0.6519268155097961, 2.5247561931610107], [0.01937955617904663, -0.5911274552345276, 2.575327157974243], [0.26335006952285767, -0.4784620702266693, 2.5709102153778076], [0.5109460353851318, -0.41038841009140015, 2.4701106548309326], [0.6113885045051575, -0.2022131383419037, 2.39611554145813], [0.6953527927398682, 0.06823310256004333, 2.5254933834075928], [0.4423510432243347, 0.3053494095802307, 2.557103157043457], [0.3823109269142151, 0.48354336619377136, 2.4571008682250977], [0.23727361857891083, 0.58046954870224, 2.4022583961486816], [-0.04348351061344147, 0.5117058753967285, 2.49127197265625]], "B": [[0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394], [0.16246454417705536, -0.22003965079784393, 0.15398378670215607, 1.945555567741394]], "G": [[-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802], [-0.4965326189994812, 0.0035329237580299377, 0.9878190159797668, -0.79523766040802]], "density": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0], "centres": [0.0, 0.4000000059604645, 0.800000011920929, 1.2000000476837158], "reach": 1.6, "width": 0.3}, "material": {"contraction": 0.12, "yield_strain": 0.0002, "plasticity": 0.7, "clearance": 5.0, "diffusion": 3}, "bonds": [[0, 19, 1.1383835388599575], [0, 20, 1.1091769565623653], [1, 20, 1.1519034246129303], [1, 21, 1.1318422023917456], [2, 21, 1.084220796036372], [2, 22, 1.0501858433299598], [3, 23, 1.166045434598642], [4, 22, 1.080172180956126], [4, 23, 1.1009990491914925], [4, 24, 1.039341185629235], [4, 25, 1.1201341465243473], [5, 24, 1.0407937009649832], [5, 25, 1.0569145550265606], [5, 26, 1.1125326706905114], [7, 26, 1.0982909728625305], [7, 27, 1.1302427978138583], [8, 27, 1.1561786313942923], [8, 28, 1.1304128946793452], [9, 28, 1.1179516289986107], [9, 29, 1.1758975470982724], [10, 29, 1.1651225143157404], [10, 30, 1.1387422003965855], [11, 31, 1.1433851678057199], [12, 16, 1.0288761143118617], [12, 30, 1.0370319600085875], [12, 31, 0.9926683600667531], [13, 16, 1.1459219052689713], [14, 17, 1.0832314413088329], [14, 18, 1.119087990961493], [15, 17, 1.1291665194052964], [15, 18, 1.0811055397683276], [15, 19, 1.1471755861640938], [16, 17, 0.3913297856714992], [16, 18, 0.6886725836695544], [16, 19, 0.9778444587972649], [16, 29, 0.8947480500906888], [16, 30, 0.483716562456642], [16, 31, 0.2186677772278923], [16, 32, 0.908172363849937], [16, 34, 0.9336523650522544], [17, 18, 0.37658005488870805], [17, 19, 0.65209475868808], [17, 30, 0.865611576427469], [17, 31, 0.6067577565064293], [17, 34, 0.9426210624873467], [17, 35, 1.0084116887438594], [18, 19, 0.2898080128537035], [18, 20, 0.5898509239419202], [18, 21, 0.859874777701598], [18, 31, 0.8798795020220184], [18, 35, 0.9441292948380361], [18, 36, 0.9357978955592161], [19, 20, 0.41185419882443436], [19, 21, 0.7159503674015064], [19, 36, 0.94127638079701], [19, 37, 0.8912529471125689], [20, 21, 0.30739206262234575], [20, 22, 0.6375538896080327], [20, 23, 0.8748725406953155], [20, 37, 0.8215667657006712], [20, 38, 0.9115816472422325], [21, 22, 0.35874337641258514], [21, 23, 0.6165045689656821], [21, 24, 0.8977882797932624], [21, 37, 0.9328772516133305], [21, 38, 0.947509231580079], [22, 23, 0.27275495302951197], [22, 24, 0.564605180416788], [22, 25, 0.8885940250866308], [22, 39, 1.061800764734265], [22, 41, 1.055551798628866], [23, 24, 0.32408916295732926], [23, 25, 0.6663216845175762], [23, 26, 0.9030692366745435], [23, 41, 0.9108940995786905], [23, 42, 0.9481790509724434], [24, 25, 0.35102371195852655], [24, 26, 0.5993543183328327], [24, 27, 0.9472290580174898], [24, 41, 0.9243533991732047], [24, 42, 0.8805267324229504], [25, 26, 0.25746339316721223], [25, 27, 0.6352717293779238], [25, 41, 0.9888499665071897], [25, 42, 0.8586764999756001], [26, 27, 0.3920847893238186], [26, 28, 0.7028214993793875], [26, 42, 0.9286257501361662], [26, 43, 0.9886503962915814], [27, 28, 0.3547187881812445], [27, 29, 0.5881333232333119], [27, 45, 0.9443633518939908], [27, 46, 0.9683093554198353], [28, 29, 0.2386838337903532], [28, 30, 0.6791926711584584], [28, 31, 0.9078426515870387], [28, 45, 0.9109147666580609], [28, 46, 0.8663147210393363], [29, 30, 0.4602239775724784], [29, 31, 0.708114063321801], [29, 45, 0.9099283506368172], [29, 46, 0.8193502435176386], [30, 31, 0.270682268888585], [30, 32, 0.9685685523126032], [30, 46, 0.9668110903090619], [31, 32, 0.9278915518232748], [31, 33, 1.0059461026739576]], "body": {"version": 1, "receptors": ["light", "velocity", "acceleration"], "effector": "rolling velocity", "need": "retain mobility", "tag": 0.9, "recovery": 0.42, "drive": 0.045}}, "parents": {"paired": {"activity": [0.03944946958829351, 0.028161296012892786, 0.012585509560983347, -0.004905638242004129, -0.021650408316295215, -0.03509919624612832, -0.04320402269488799, -0.0447316623698593, -0.03944946958829351, -0.028161296012892786, -0.012585509560983347, 0.004905638242004129, 0.021650408316295215, 0.03509919624612832, 0.04320402269488799, 0.0447316623698593, 0.04743328638632025, 0.05232722975930735, 0.03172754660644798, 0.02217285827387904, 0.015499620343813948, 0.020749241304234275, 0.015666320702817982, 0.0001410014271968421, -0.0165299730503884, -0.0500985987168929, -0.0668952449452464, -0.05831564602032952, -0.05233632969785487, -0.034733236653604685, 0.015320198476125901, 0.03681247979492561, 7.349596678746495e-06, 1.4552194655358884e-05, 1.9539483353415412e-05, 2.1552088781064666e-05, 2.028334467641219e-05, 1.592676660185954e-05, 9.145478124960022e-06, 9.720943034928264e-07, -7.349596678746495e-06, -1.4552194655358884e-05, -1.9539483353415412e-05, -2.1552088781064666e-05, -2.028334467641219e-05, -1.592676660185954e-05, -9.145478124960022e-06, -9.720943034928264e-07], "strain": [2.3856139118980864e-06, 2.5685689725339886e-06, 2.7186209520775106e-06, 2.8057483530008276e-06, 3.0160732153428113e-06, 3.292553996524248e-06, 3.628472848513827e-06, 3.572752974336291e-06, 3.644066437392822e-06, 3.6813300786226563e-06, 3.7203576584528555e-06, 3.7374192107228626e-06, 3.7764449230947503e-06, 3.7202670701318068e-06, 3.5360670961551667e-06, 3.2793118543282135e-06, 2.984187011933625e-06, 2.7618131668263294e-06, 2.558646222081298e-06, 2.4528073109474827e-06, 2.3827408606169844e-06, 2.322165932678143e-06, 2.3295853303523996e-06, 2.2748468576562255e-06, 2.3086687225832803e-06, 2.3067964608738694e-06, 2.2478887611603924e-06, 2.22661743320362e-06, 2.2662527598036285e-06, 2.230121133811753e-06, 2.269739576070374e-06, 2.287493139888863e-06, 2.2500972704131627e-06, 2.2897318848422755e-06, 2.3074853510956375e-06, 2.3605384350360483e-06, 2.300052353597425e-06, 2.298225587685609e-06, 2.27448399635923e-06, 2.2422501913134106e-06, 2.273743418943653e-06, 2.291493691268607e-06, 2.2840906010523076e-06, 2.282253091210128e-06, 2.2262648351909845e-06, 2.2290503713165566e-06, 2.3311292442544913e-06, 2.514095879534167e-06, 2.601227654859755e-06, 2.3219322639013443e-06, 2.2686836006112683e-06, 2.280914175737187e-06, 2.531860169744748e-06, 2.618987649807416e-06, 2.2986694692809403e-06, 2.458272968839333e-06, 2.8019437575172708e-06, 3.078424246265737e-06, 3.1497387098812465e-06, 2.6412176171374998e-06, 2.720005370221643e-06, 3.165551389124555e-06, 3.236866332117361e-06, 3.274189668151328e-06, 2.7283672750157323e-06, 2.8071277580744956e-06, 3.5133694656637505e-06, 3.5507163477629965e-06, 3.589785485486166e-06, 3.4464914056435888e-06, 3.5753006556440303e-06, 3.6220800755601012e-06, 3.661132015848989e-06, 3.6049419619674498e-06, 3.6465907576751333e-06, 3.686449889004748e-06, 3.6984100658014346e-06, 3.6422151292373846e-06, 3.38546718063705e-06, 3.6838347036952955e-06, 3.723622709876929e-06, 3.6812432939149292e-06, 3.4244840090951137e-06, 3.7228583090527844e-06, 3.762639489863796e-06, 3.3682602623763245e-06, 3.1458371518824853e-06, 3.7064317218606697e-06, 3.6856846006187798e-06, 2.888990454339402e-06, 2.783126262428742e-06, 2.8965006168338106e-06, 2.848793619406161e-06, 2.5607195805617554e-06, 2.5001225825778797e-06, 2.4982633379801405e-06, 2.674130490913169e-06, 2.6264234886943273e-06, 2.3942814358109373e-06, 2.3924220662132075e-06, 2.5682899311845753e-06, 2.520582062178563e-06, 2.331848208005395e-06, 2.308288585831148e-06, 2.460019262861365e-06, 2.306429284444075e-06, 2.3293466279861794e-06], "tag": [0.0001229808176961271, 0, 0, 2.582889171615268e-05, 0, 0.0001437753455756093, 9.221610696453348e-05, 5.6843058558825674e-05, 0, 0.00015619676124563477, 0.00032883199929000016, 0, 9.779041355445789e-05, 0.000134603292455605, 0.00013766476139802212, 2.8069669491625907e-05, 0.00017153379630855393, 0, 0, 6.875373894712202e-06, 7.07115197166904e-05, 7.551009131800016e-05, 4.8686694942762686e-05, 7.559941260197528e-05, 4.7283449987809006e-05, 0, 0, 4.321666201142372e-05, 0, 7.633391267394907e-05, 2.2056964055198996e-05, 4.6185513972577686e-05, 0.000348583211556218, 6.399874998872029e-05, 5.506068605413012e-05, 0.0010533838845575478, 0.0008817994468402352, 0.0007558368770170515, 0.0001818837418581937, 0, 0.00012906464428635888, 0, 0.000784477997743944, 0.0006870154573868222, 0.0002461315306591934, 0.00018163739253063596, 3.350966980882907e-05, 0.00045331340024932744, 0.0006544615309874003, 0.0007317369526863028, 9.247011631515378e-05, 0.00033549360849712126, 0.000886063808276486, 0.0009150644821370302, 0.00040767160357833534, 0.00043185327153374276, 0.0009424866069494633, 0.001074541693924319, 0.0011079206238362625, 0, 0.00017508717508622285, 0.0010900277619485818, 0.0010902723295565637, 0.0010189168634418782, 7.01988637686512e-05, 0, 0.0010223414948838535, 0.0009207557685978638, 0.0007754454053141452, 1.4345081590029862e-05, 0.00026671386367941067, 0.000728614991870145, 0.0006191695889086141, 0.0006822520746767056, 4.898939199032631e-05, 0.00027831701668719203, 0.0006836088782595919, 0.0007342963194968389, 0.0007693037796280028, 1.4963123133882934e-05, 2.078303203972874e-05, 0.0007669010393766807, 0.0007512211063433884, 0.0001278096785002995, 7.739609508005742e-05, 0.0007028396640711456, 0.0005414898020036395, 9.351258894686443e-05, 2.2629213790906968e-05, 0.0004898409458705842, 0.0005201789819775696, 0.00019005348496648353, 0.000290654506177918, 0.0005518652346022176, 0.0006205777772404967, 0.0006280693150265904, 0, 9.89771981530156e-05, 0.0006259101074403786, 0.0006144272666154389, 2.3035034471886797e-05, 0, 0.0005358565317331689, 2.2463686414205594e-05, 0.0004243141392701683, 0, 0], "rest": [0.006395733324404545, 0, 0, 0.0013283950970287414, 0, 0.007600580669209798, 0.0048658126629526925, 0.002852096236540815, 0, 0.008214893189117424, 0.017298014446420415, 0, 0.004971999314538796, 0.006811083610947952, 0.007262117882487271, 0.001185633718066855, 0.008977923193784753, 0, 0, 5.649641079040079e-09, 0.003491653853518399, 0.003850757012037117, 0.0024131388556016867, 0.003856075859899182, 0.0021579396822035525, 0, 0, 0.0021200071901863625, 0, 0.003894301380432257, 0.0009863021047451276, 0.0022804251760476383, 0.018490335344961795, 0.003237847329218148, 0.002758791507450169, 0.05606655508529021, 0.04670710350205601, 0.03989099578131931, 0.00957941617375855, 0, 0.007299986127981615, 0, 0.04143295590602969, 0.03616478858495733, 0.0129952313050584, 0.009653416516517842, 0.0016037080651760671, 0.024618251555478508, 0.03533131288144744, 0.015682260925996422, 0.004651489164118853, 0.017850540395425836, 0.04762079174249344, 0.049150363346898075, 0.02153698545205364, 0.022965356757804554, 0.05058367949779297, 0.05747965884392338, 0.0591917838914748, 0, 0.009168815285047496, 0.05814729441730523, 0.05811643032679857, 0.0541745478799683, 0.003447910293890425, 0, 0.05442448604082223, 0.04882174599507063, 0.04094447568706896, 0.000572445597112927, 0.013890294951055905, 0.038423630112159136, 0.03169516242185307, 0.024292315567180357, 9.163689094500075e-08, 0.005702314911697013, 0.024481547787109266, 0.015543158511287718, 0.0036845578701722777, 0.0006059649402926129, 3.4034708272950914e-08, 0.004472783662840125, 0.0035532731239231825, 0.006655431112070515, 0.0039526443113682, 0.005718513013385248, 0.01623210188702893, 0.004817411629913633, 0.0010171692773517744, 0.026056562148830786, 0.027682840514508342, 0.009990632129328044, 0.01538228826455537, 0.029381529730457042, 0.033065351454997144, 0.03346753466080014, 0, 0.005109590319032597, 0.03335167946141102, 0.03273688913243719, 0.0012382492580795895, 0, 0.028526736291919815, 0.0010093935960077281, 0.022672772422062625, 0, 0], "light": 59.901053932262585, "phase": 1718.6567022446634, "expected": 0.04958615968094965, "dose": 0, "cost": 6.375893055246756, "reserve": 0.9488341951892754, "prediction": 3.5003723790061336e-05, "missing": 0.03468029186632254, "last": 0}, "independent": {"activity": [0.018698760434882222, 0.0016116297633791965, -0.01572085105547971, -0.03065957866246953, -0.040931127388075736, -0.0449712666016401, -0.04216440999256864, -0.03293899119846178, -0.018698760434882222, -0.0016116297633791965, 0.01572085105547971, 0.03065957866246953, 0.040931127388075736, 0.0449712666016401, 0.04216440999256864, 0.03293899119846178, 0.0875889053931345, 0.056159338367113724, -0.00877369879798015, -0.02783498526378933, -0.033976840830747916, -0.014469817567423158, 0.0007836117708971274, -0.000957391938038725, -0.006550014852943806, -0.051679210779076286, -0.08183107831364708, -0.07198088671948114, -0.05119079914993278, -0.017905649351774564, 0.05948317158619773, 0.08464271033106396, 3.1749926030136817e-06, 3.7342544433693847e-06, 3.7250278529107643e-06, 3.1487264596123036e-06, 2.0929930356986056e-06, 7.186568821681069e-07, -7.651026495735482e-07, -2.1323537617822692e-06, -3.1749926030136817e-06, -3.7342544433693847e-06, -3.7250278529107643e-06, -3.1487264596123036e-06, -2.0929930356986056e-06, -7.186568821681069e-07, 7.651026495735482e-07, 2.1323537617822692e-06], "strain": [1.5850613375620958e-06, 1.6657487740917965e-06, 1.7220648288626176e-06, 1.7243762898397455e-06, 1.7292431277783205e-06, 1.7275472532785423e-06, 1.6380231141743975e-06, 1.6531797003092568e-06, 1.6139385809116778e-06, 1.570458372965444e-06, 1.5575765547434122e-06, 1.4808116142419618e-06, 1.4679279467283798e-06, 1.3851303648556607e-06, 1.2695623515254753e-06, 1.1959352994109172e-06, 1.1410309102903113e-06, 1.1020096672192268e-06, 1.0920470769445412e-06, 1.0964217167550515e-06, 1.1244750009622355e-06, 1.1494886944856017e-06, 1.1893918197908385e-06, 1.23245084647082e-06, 1.1853225292994357e-06, 1.2004395550281492e-06, 1.2609641159677623e-06, 1.3355217109446458e-06, 1.3921159176532987e-06, 1.3660364163329143e-06, 1.422630590431682e-06, 1.472233023543941e-06, 1.290922622353545e-06, 1.3475161168971883e-06, 1.3971184524106053e-06, 1.1917674077387218e-06, 1.216778311514122e-06, 1.2318933278422718e-06, 1.2332077826878015e-06, 1.271358785224873e-06, 1.374555234870506e-06, 1.4241542671259338e-06, 1.243811849511381e-06, 1.258927580826242e-06, 1.2984009039482768e-06, 1.337955220131281e-06, 1.4807487003345409e-06, 1.5614478096014318e-06, 1.5637636058586095e-06, 1.3155124078372901e-06, 1.3945472873905369e-06, 1.4600519344210812e-06, 1.611060933340846e-06, 1.6133724423014604e-06, 1.5096560629422068e-06, 1.6077920269472638e-06, 1.6940609190597412e-06, 1.6923647006551151e-06, 1.6531245673906e-06, 1.6884690477743834e-06, 1.7234381541437358e-06, 1.694675846440226e-06, 1.655434892615808e-06, 1.6119489771620593e-06, 1.6907800383916733e-06, 1.7257445789579921e-06, 1.6537337088199777e-06, 1.6102470313991737e-06, 1.597357294985571e-06, 1.7256840679958327e-06, 1.652277964712766e-06, 1.5710012666107934e-06, 1.5581120564998253e-06, 1.4753101461059164e-06, 1.613030397354448e-06, 1.5519689910692852e-06, 1.5146245967006779e-06, 1.4318219697694233e-06, 1.3581904904877269e-06, 1.5695463286624527e-06, 1.5084820451605718e-06, 1.4189298160378169e-06, 1.345304112703942e-06, 1.556660567844799e-06, 1.4955961797079952e-06, 1.26250592243958e-06, 1.2234896204744097e-06, 1.4127977521451168e-06, 1.3057236896242894e-06, 1.1498659156113805e-06, 1.1542407302317768e-06, 1.1401122589132524e-06, 1.1513071935420878e-06, 1.1152239218894113e-06, 1.1402394749972377e-06, 1.1553576436075354e-06, 1.1010947315268896e-06, 1.112289661394535e-06, 1.1446141077691267e-06, 1.1597321515241215e-06, 1.1054699838360597e-06, 1.1166640091501982e-06, 1.1847468892033116e-06, 1.1860740655140239e-06, 1.1416898365477415e-06, 1.2011921707792422e-06, 1.1891531530716604e-06], "tag": [0.0001229811261105329, 0, 0, 2.6891331241018827e-05, 0, 0.000144468846800832, 9.312428321356248e-05, 5.685918093739989e-05, 0, 0.0001565017999133122, 0.0003278611831210975, 0, 9.724265427704408e-05, 0.0001330439151155018, 0.00013827520366801695, 2.714463167620291e-05, 0.00017139338904139157, 0, 0, 0, 6.994346105848679e-05, 7.550202172102069e-05, 4.867942422854788e-05, 7.559827658593672e-05, 4.5924411555176795e-05, 0, 0, 4.321005610697218e-05, 0, 7.631787393310472e-05, 2.205572859414372e-05, 4.619578598305555e-05, 0.0003486197065630259, 6.404384591574364e-05, 5.510586276051807e-05, 0.0010519473199540287, 0.0008791235138338945, 0.0007526654531014146, 0.00018209734945872212, 0, 0.00013344639429987304, 0, 0.0007813597074860332, 0.000683557202050988, 0.0002461383509936911, 0.00018251036483754522, 3.355493930742883e-05, 0.0004572501486027147, 0.0006578927610812171, 0.0003025237504337761, 9.165479982559104e-05, 0.00033600115618548886, 0.0008885685144108085, 0.0009173829491347605, 0.00040680516426964974, 0.00043198816580988504, 0.0009445306856261577, 0.0010752163610285679, 0.001108015216235535, 0, 0.0001749502433588964, 0.0010894752864546262, 0.0010893873770430333, 0.0010171411532849896, 6.798960044304433e-05, 0, 0.0010210678962196901, 0.0009182832180590128, 0.0007722937991190469, 1.4337122434695027e-05, 0.0002651480613616743, 0.0007253793560664471, 0.000600483328107404, 0.0004628041922888909, 0, 0.00011354525596346303, 0.0004663421428656692, 0.00029994530473032857, 1.1380759889565893e-05, 1.496029917547779e-05, 0, 5.707354013429806e-05, 5.514467189247518e-07, 0.0001278214777370856, 7.739848101152948e-05, 9.655379507423716e-05, 0.00030651024205182196, 9.35274494935669e-05, 2.2630532423663712e-05, 0.0004898135092279459, 0.0005201544347535496, 0.00019005301731038867, 0.00029064942494901237, 0.0005518455233895382, 0.0006205707151143588, 0.0006280707605059494, 0, 9.898275282157318e-05, 0.0006259099079798793, 0.000614435763856119, 2.4547993583484223e-05, 0, 0.0005358790999351969, 2.247930839614633e-05, 0.0004252917569962283, 0, 0], "rest": [0.004410649688077888, 0, 0, 0.0003214684487708861, 0, 0.0020167391094585894, 0.0012760213893748585, 0.0019685937253966796, 0, 0.002182013995273958, 0.004642066270290563, 0, 0.0013000470023088774, 0.0017953300039447793, 0.001924707140095158, 0.0002790172182875435, 0.00238742111563182, 0, 0, 0, 0.0008979915474853622, 0.0026560879471739783, 0.001665166916417031, 0.0026600074146018865, 0.0005344794065770917, 0, 0, 0.001463136538232655, 0, 0.0026858121514284285, 0.0006916489894530462, 0.001574328327846355, 0.01275138071999704, 0.0022355498664786886, 0.0019053397831059425, 0.015204459587889062, 0.012644432357307143, 0.010783081946985521, 0.002551649239559341, 0, 0.0019473099420732726, 0, 0.011203960849697115, 0.009765470579349437, 0.003477030698570875, 0.0025738682492863624, 0.0011112984959633886, 0.006648056494930715, 0.00956159534575101, 0.0041917253241266494, 0.00121227863730594, 0.004797160507541442, 0.012911406044729524, 0.013328087605126037, 0.005794584204610339, 0.00618615129917815, 0.013718273050180075, 0.015597865387363068, 0.01606370070959377, 0, 0.0024391850294731066, 0.015776065325678365, 0.01576648564819358, 0.014686303198049923, 0.0023780840477819016, 0, 0.014756329200499747, 0.013222070889561401, 0.011070573609137178, 0.000419181108951481, 0.003714546188897938, 0.01038251704006881, 0.00854625565051955, 0.006532969203598864, 0, 0.0014919761723989663, 0.006584389025770382, 0.004153874602805556, 7.69556619178662e-05, 0.0004411721373491281, 0, 0.0006302629922008781, 2.312376574618085e-05, 0.0045900793298531955, 0.002726700789646253, 0.003432435558530403, 0.011190128203154247, 0.003323241649272959, 0.0007124526339239533, 0.01796971389663695, 0.019091946333520755, 0.006888590248980612, 0.010605319509377322, 0.02026421320148702, 0.022806733404600366, 0.023084679165560472, 0, 0.0035243010366605423, 0.02300464198290477, 0.022580558625910588, 0.00029946948567503086, 0, 0.019675954518225878, 0.0007077620358182113, 0.006109427491440046, 0, 0], "light": 59.901053932262585, "phase": 1718.0163609955346, "expected": 0.048625148570685825, "dose": 0, "cost": 5.268353604080141, "reserve": 0.9566344975942748, "prediction": 6.11679635775797e-06, "missing": 0.05351971291283835, "last": 0}}};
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

// A local constitutive law, fixed for the second runtime. No schedule or task input.
// Bud perpendicular to the parent using the closest third neighbour as a reference.
function sprout(board,state,k){
  const xyz=board.geometry.xyz, [i,j,len]=board.bonds[k];
  const a=xyz[i], b=xyz[j], mid=a.map((v,d)=>(v+b[d])/2);
  const axis=b.map((v,d)=>(v-a[d])/len);
  let nearest=Infinity, normal;
  for(let m=0;m<xyz.length;m++){
    if(m===i||m===j)continue;
    const delta=xyz[m].map((v,d)=>v-mid[d]);
    const projection=delta.reduce((sum,v,d)=>sum+v*axis[d],0);
    const across=delta.map((v,d)=>v-projection*axis[d]);
    const r=Math.hypot(...across);
    if(r>1e-8 && Math.hypot(...delta)<nearest){
      nearest=Math.hypot(...delta);
      normal=across.map(v=>v/r);
    }
  }
  if(!normal)throw Error('Degenerate tissue');
  const tip=mid.map((v,d)=>v-normal[d]*len*.5);
  const node=xyz.length;
  xyz.push(tip);
  const span=m=>Math.hypot(...xyz[m].map((v,d)=>v-tip[d]));
  board.bonds.push([i,node,span(i)],[node,j,span(j)]);
  for(const name of ['rest','strain','tag'])state[name].push(0,0);
  return {parent:k,node,tip,ends:[i,j]};
}

function moltingHome(base,seed,saved,mode='local',drag=.24,size=30){
  const board={...base,bonds:base.bonds.slice(),geometry:{...base.geometry,xyz:base.geometry.xyz.slice()}};
  const home=habitat(board,seed,null,drag,size), s=home.brain;
  const full=board.bonds;
  let event=null, ticks=0;
  if(saved?.event){
    event=saved.event;
    if(event.node!=null)sprout(board,s,event.parent);
  }
  if(saved?.brain)Object.assign(s,structuredClone(saved.brain));
  if(s.rest.length!==board.bonds.length)throw Error('Incomplete anatomy');
  function tick(world,cut={}){
    // Auxiliary mechanical nodes participate in local exchange only. The original
    // motor cloud still has exactly 48 recurrent sites and reads its original ports.
    while(s.activity.length<board.geometry.xyz.length)s.activity.push(0);
    // Uncommitted buds receive a copy of the local input but cannot load the
    // old field. Their first retained change opens the join on the next tick.
    const incubating=!event?.immediate&&event?.node!=null&&s.rest.at(-1)===0&&s.rest.at(-2)===0;
    if(incubating)board.bonds=base.bonds;
    const frame=home.tick(world,cut);
    if(incubating){
      board.bonds=full;
      const p=board.material;
      const exchange=1-Math.exp(-.1*p.diffusion);
      for(let k=base.bonds.length;k<full.length;k++){
        const excess=Math.max(0,s.tag[k]-p.yield_strain);
        if(!cut.freeze)s.rest[k]=Math.min(.06,p.plasticity*.1*s.dose*excess);
        s.strain[k]=exchange*s.strain[event.parent];
        s.tag[k]=Math.max(s.tag[k]*Math.exp(-.1/board.body.tag),s.strain[k]);
      }
    }
    ticks++;
    if(!event&&!cut.freeze&&mode!=='fixed'){
      const k=s.rest.findIndex(v=>v>=.06);
      if(k>=0){
        const before=structuredClone(s);
        let change={parent:k};
        if(mode==='clear')s.rest[k]=0;
        else change=sprout(board,s,mode==='displaced'?(k+Math.floor(base.bonds.length/2))%base.bonds.length:k);
        event={...change,immediate:mode==='immediate',trigger:k,tick:ticks,before,after:structuredClone(s)};
      }
    }
    return frame;
  }
  return {tick,board,brain:s,position:home.position,get event(){return event;},
    save:()=>({brain:structuredClone(s),event:structuredClone(event)})};
}

function lesson(seed){
  const rng=random(seed*7919+191);
  let onset;
  return function stimulus(t,extended=false){
    const step=t%62;
    if(!step)onset=10+Math.floor(rng()*26);
    const age=step-onset;
    return {noise:rng()-.5,depth:age>=0&&age<(extended?16:5) ? .65 : 0,
            begin:age===0,brake:age===10};
  };
}

function encounter(home,input,target){
  const {begin,noise,depth,brake}=input;
  if(begin)target.centre=home.position();
  return home.tick({shadow:target.centre,depth,brake,noise});
}

function assay(base,seed,saved,room,quiet=false,clear=false){
  const rng=random(seed*883+room);
  const home=moltingHome(base,seed,{event:saved.event,brain:{rest:saved.brain.rest}},'fixed',
                          [.35,.55,.8,1.1][room],10);
  const onset=10+Math.floor(rng()*9);
  let shadow;
  for(let t=0;t<onset+12;t++){
    if(t===onset)shadow=home.position();
    home.tick({lamp:44+room*12,noise:quiet?0:2*(rng()-.5),shadow,
      depth:clear?0:.55+.035*room},{freeze:true});
  }
  return distance(home.position(),shadow);
}
const ui=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), context=canvas.getContext('2d'), pen=Pyro.kit(context);
context.scale(2,2);
let animal,plan,target,step,playing=false,angle=0,frame,down;
function run(value){
  playing=value;
  ui('play').textContent=playing?'Pause':'Continue';
}
function reset(){
  run(false);step=0;frame=null;target={};plan=lesson(701);
  animal=moltingHome(specimens.board,701,{brain:specimens.parents[ui('origin').value]},ui('mode').value);
  paint();
}
function advance(){
  const input=plan(step,step>=992);
  if(ui('free').checked)input.brake=false;
  HyperBench.springs(animal.brain,animal.board.material.contraction);
  frame=encounter(animal,input,target);
  step++;
  if(step===animal.event?.tick||step===1984)run(false);
}
function batch(n){
  for(let i=0;i<n&&step<1984;i++){
    advance();
    if(step===animal.event?.tick)break;
  }
  paint();
}
function paint(){
  const s=animal.brain,e=animal.event,b=animal.board;
  const k=e?.trigger??s.rest.indexOf(Math.max(...s.rest));
  const [i,j]=b.bonds[k], tip=e?.node;
  const pts=b.geometry.xyz.map(([x,y,z])=>[244+164*(x*Math.cos(angle)-y*Math.sin(angle)),
    233+115*(z-1.6)+74*(x*Math.sin(angle)+y*Math.cos(angle))]);
  pen.ground(780,480,24);
  pen.label('I    /    The whole tissue',24,32,{size:21});
  pen.label('II    /    Bond '+k,507,32,{size:21});
  pen.seg(480,20,480,456,{a:.4});
  for(let n=0;n<b.bonds.length;n++){
    const [a,c]=b.bonds[n], fraction=s.rest[n]/.06;
    pen.line([pts[a],pts[c]],{a:.13+.75*fraction,w:1+3*fraction,ends:false,seed:n});
  }
  pts.forEach(([x,y],n)=>pen.ball(x,y,3+9*Math.abs(s.activity[n]??0),{seed:n,wash:Pyro.tint('ash',.32)}));
  pen.nervous([pts[i],pts[j]],{w:4});
  const a=[537,235],c=[717,235],m=[627,122];
  pen.nervous([a,c],{w:4});
  if(tip!=null){
    const [left,right]=e.ends;
    pen.line([pts[left],pts[tip],pts[right]],{w:5,col:Pyro.tint('moss',1)});
    pen.ball(...pts[tip],9,{wash:Pyro.tint('moss',.9)});
    pen.line([a,m,c],{w:3});
    pen.ball(...m,16,{wash:Pyro.tint('moss',.7)});
    pen.label('New site '+tip,627,86,{size:19,align:'center'});
    pen.label('New lengths · retained strain',506,319,{size:18});
    pen.label(s.rest.slice(-2).map(v=>(v*100).toFixed(3)+'%').join('    /    '),506,348,{size:21});
  }else{
    pen.circle(...m,15,{a:.3});
    pen.label('Waiting for strain',627,86,{size:18,align:'center'});
  }
  for(const [p,n] of [[a,i],[c,j]]){
    pen.ball(...p,14,{wash:Pyro.tint('ember',.55)});
    pen.label(String(n),p[0],p[1]+35,{size:18,align:'center'});
    pen.circle(...pts[n],10,{w:2});
  }
  pen.label('Original · '+(s.rest[k]*100).toFixed(3)+'% / 6%',508,399,{size:18});
  pen.seg(510,424,740,424,{a:.2,w:6});
  pen.seg(510,424,510+230*s.rest[k]/.06,424,{w:6});
  pen.label('Drag to rotate    ·    '+pts.length+' sites    /    '+b.bonds.length+' bonds',24,451,{size:19});
  ui('clock').textContent=(step/10).toFixed(1)+' s   /   '+(frame?.restrained?'Braking':'Rolling')+'   /   Light '+s.light.toFixed(1);
  ui('status').textContent=!e?'Waiting for the first full bond':('Grew at '+e.tick/10+' s · '+(s.rest.at(-1)>0?'exchanging':'new tissue'));
  ui('proof').textContent=!e?'All 107 old bonds are still present.':e.before.rest.filter((v,n)=>v===e.after.rest[n]).length+' of 107 old values unchanged at birth.';
}
ui('play').onclick=()=>{if(step>=1984)reset();run(!playing);};
ui('block').onclick=()=>{run(false);batch(62);};
ui('skip').onclick=()=>{run(false);batch(1984-step);};
ui('reset').onclick=reset;
ui('mode').onchange=ui('origin').onchange=reset;
canvas.onpointerdown=e=>{down=e.clientX;canvas.setPointerCapture(e.pointerId);};
canvas.onpointermove=e=>{if(down!=null){angle+=(e.clientX-down)*.012;down=e.clientX;paint();}};
canvas.onlostpointercapture=()=>down=null;
reset();
setInterval(()=>{if(playing)batch(1);},100);</script>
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
