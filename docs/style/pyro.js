/* pyro.js: the owner's drawing style for every toy on the site (owner, 2026-12-09: "All toys should have my drawing style").
   The style is the owner's pyrography board (docs/style/STYLE.md, owner_pyrography_spider_and_moth.jpg):
   pale wood, burnt sepia lines that wobble a little and darken where they end, legs as outlined tubes with knots at the joints,
   shading by stippling (denser away from the light, upper left), short hatching, thin curved threads (the web) for grids,
   soft burnt smudges for anything fast, fading trails.

   Usage (canvas):
     <script src="../style/pyro.js"></script>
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
    // Some toys keep their first kit for life. Resolve style at draw time so
    // changing it never needs a reset or a new simulation.
    if (typeof window !== 'undefined') {
      const original = { ...K };
      for (const name of ['ball', 'leg', 'tube', 'line', 'curve', 'knot', 'ground']) {
        K[name] = function (...args) {
          const view = window.DaVinciView;
          if (view && view.active) return view.paint(original, name, args);
          return original[name](...args);
        };
      }
    }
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
