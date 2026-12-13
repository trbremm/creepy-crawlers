/* idea.js: one drawing that changes with the text (docs/idea/). Six scenes in the owner's pyrography style:
   burn (a line burnt into the grain), moire (two ring families), ring (one rule, a loop and a seam),
   bug (a doodle bug from the critters page's way of inking), shelf (parts on planks joined at ports),
   lean (a small readable ring beside a tangle). Drawn with pyro.js only; the owner's drawings are not used. */
(function () {
  'use strict';
  var cv = document.getElementById('idea'), cap = document.getElementById('cap');
  if (!cv || !window.Pyro) return;
  var g = cv.getContext('2d'), P = Pyro.kit(g), hn = Pyro.hn, TAU = Math.PI * 2;
  var W = 0, H = 0, dpr = 1, scene = 'burn', since = 0, last = 0, still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var CAPS = {
    burn: 'A burnt line: darker where the burner rested, following the grain.',
    moire: 'Two families of rings, a little apart. The broad bands belong to neither.',
    ring: 'The same rule at every point. A pulse goes round; the seam turns it over.',
    bug: 'Dense body, thin quick legs, feelers in one stroke: inked from memory.',
    shelf: 'Each part schooled alone, then joined at a standard port.',
    lean: 'A ring you can read, beside a tangle you cannot.'
  };
  function size() { var r = cv.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }

  function burn(t) {
    var k = Math.min(1, t / 2600), n = 60, pts = [];
    for (var i = 0; i <= n * k; i++) { var u = i / n; pts.push([W * (0.14 + 0.72 * u), H * (0.55 + 0.12 * Math.sin(u * 5.2) - 0.18 * u * u)]); }
    for (var j = 0; j < 9; j++) P.line([[W * 0.05, H * (0.2 + j * 0.08)], [W * 0.5, H * (0.22 + j * 0.08 + 0.01 * Math.sin(j))], [W * 0.95, H * (0.19 + j * 0.08)]], { w: 0.6, a: 0.07, seed: j });
    if (pts.length > 1) { P.line(pts, { w: 2.4, a: 0.9, seed: 3 }); var e = pts[pts.length - 1]; P.smudge(e[0], e[1], 14, 14, { tint: 'ember', a: 0.5 }); P.knot(e[0], e[1], 3.2, 0.9); }
    P.label('the grain was here first', W * 0.5, H * 0.88, { size: 16, align: 'center', a: 0.6 });
  }
  function moire(t) {
    var cx = W / 2, cy = H / 2, d = 16 + 12 * Math.sin(t / 2400);
    for (var m = 1; m < 24; m++) { P.circle(cx - d, cy, m * 11, { seed: m, w: 1.6, a: 0.42 }); P.circle(cx + d, cy, m * 11, { seed: m + 50, w: 1.6, a: 0.42 }); }
  }
  function ring(t) {
    var cx = W / 2, cy = H / 2, R = Math.min(W, H) * 0.32, N = 28, th = t / 900, seam = 2.4;
    var passes = th > seam ? Math.floor((th - seam) / TAU) + 1 : 0, tint = passes % 2 ? 'ash' : 'ember';   // each pass over the seam turns it over
    var xy = []; for (var i = 0; i < N; i++) { var a = i / N * TAU; xy.push([cx + Math.cos(a) * R, cy + Math.sin(a) * R]); }
    for (i = 0; i < N; i++) P.thread(xy[i], xy[(i + 1) % N], { seed: i, a: 0.3, sag: 1 });
    for (i = 0; i < N; i++) { var aa = i / N * TAU, dd = Math.abs(((aa - th) % TAU + TAU + Math.PI) % TAU - Math.PI), lit = Math.exp(-dd * dd * 25);
      if (lit > 0.05) P.smudge(xy[i][0], xy[i][1], 10 + 14 * lit, 10 + 14 * lit, { tint: tint, a: 0.5 * lit });
      P.ball(xy[i][0], xy[i][1], 6 + 3 * lit, { seed: i + 1, wash: lit > 0.3 ? Pyro.tint(tint, 0.4) : null }); }
    var c = Math.cos(seam), s = Math.sin(seam);
    g.strokeStyle = Pyro.tint('rust', 0.55); g.lineWidth = 8; g.lineCap = 'round'; g.beginPath(); g.moveTo(cx + c * R * 0.8, cy + s * R * 0.8); g.lineTo(cx + c * R * 1.2, cy + s * R * 1.2); g.stroke();
    P.label('seam', cx + c * R * 1.35, cy + s * R * 1.35, { size: 15, align: 'center' });
    P.label('listen to your neighbours, answer them', cx, cy + 5, { size: 15, align: 'center', a: 0.7 });
  }
  function bug(t) {
    var x = W * 0.5 + Math.sin(t / 3000) * W * 0.12, y = H * 0.52, step = Math.sin(t / 160);
    g.save(); g.translate(x, y); g.rotate(-0.25 + 0.15 * Math.sin(t / 3000)); var S = Math.min(W, H) / 70; g.scale(S, S);
    P.smudge(1, 5, 22, 9, { a: 0.2 });
    for (var s = -1; s <= 1; s += 2) for (var k = -1; k <= 1; k++) {
      var sw = ((k + 3 + (s > 0 ? 1 : 0)) % 2 ? 1 : -1) * step * 2.2, bx = k * 3;
      var kx = bx + k * 5 + sw, ky = s * 9, fx = bx + k * 10 + sw * 1.6, fy = s * (14 - 2 * Math.abs(k));
      P.line([[bx, s * 3], [kx, ky], [fx, fy]], { w: 0.5, a: 0.85, seed: 61 + k * 3 + s }); P.knot(kx, ky, 0.6, 0.8);
      P.seg(fx, fy, fx + k * 2 + 1, fy + s * 2, { w: 0.35, a: 0.7, seed: 7 + k });
    }
    var body = [[-20, 0, 9, 6.4], [-9.5, 0, 6.5, 5.4], [-1, 0, 4.6, 4.2], [6, 0, 3.4, 3.2]];
    body.forEach(function (b, i) {
      g.save(); g.beginPath(); g.ellipse(b[0], b[1], b[2], b[3], 0, 0, TAU); g.clip();
      P.hatch(b[0] - b[2], b[1] - b[3], 2 * b[2], 2 * b[3], { gap: 1.1, w: 0.35, a: 0.75, len: 30, seed: i });
      P.hatch(b[0] - b[2], b[1] - b[3], 2 * b[2], 2 * b[3], { gap: 1.6, w: 0.3, a: 0.5, ang: 0.9, len: 30, seed: i + 9 });
      g.restore(); P.circle(b[0], b[1], b[2], { ry: b[3], w: 0.6, seed: 20 + i });
    });
    P.line([[8.5, -1.5], [14, -6], [20, -12]], { w: 0.35, seed: 90 }); P.line([[8.5, 1.5], [14, 6], [20, 11]], { w: 0.35, seed: 91 });
    g.restore();
    P.label('senses · needs · wants', W * 0.5, H * 0.88, { size: 16, align: 'center', a: 0.65 });
  }
  function shelf(t) {
    var names = [['eye ring', 'sees'], ['relay', 'carries'], ['adder', 'sums'], ['chooser', 'picks'], ['leg', 'steps']];
    for (var r = 0; r < 2; r++) { var py = H * (0.38 + r * 0.36); P.line([[W * 0.08, py], [W * 0.92, py + 2]], { w: 2.2, a: 0.7, seed: 30 + r }); P.hatch(W * 0.08, py + 2, W * 0.84, 6, { gap: 3, w: 0.5, a: 0.35, seed: r }); }
    var lit = Math.floor(t / 900) % 5;
    names.forEach(function (n, i) {
      var row = i < 3 ? 0 : 1, col = row ? i - 3 + 0.5 : i, x = W * (0.2 + col * 0.3), y = H * (0.38 + row * 0.36) - 38;
      if (i === lit) P.smudge(x, y, 46, 30, { tint: 'ochre', a: 0.35 });
      P.circle(x, y, 34, { ry: 24, w: 1.3, seed: 40 + i });
      for (var k = 0; k < 7; k++) P.knot(x + Math.cos(k * 0.9 + i) * 18, y + Math.sin(k * 1.3 + i) * 11, 1.6, 0.6);
      P.ball(x + 34, y, 4.5, { seed: 60 + i, wash: Pyro.tint('ochre', 0.5) });
      P.label(n[0], x, y - 32, { size: 15, align: 'center' });
    });
    P.label('ports', W * 0.5 + 60, H * 0.38 - 38 + 4, { size: 12, a: 0.5 });
  }
  function lean(t) {
    var cx = W * 0.3, cy = H * 0.5, R = Math.min(W, H) * 0.17, th = t / 900;
    for (var i = 0; i < 16; i++) { var a = i / 16 * TAU, dd = Math.abs(((a - th) % TAU + TAU + Math.PI) % TAU - Math.PI), lit = Math.exp(-dd * dd * 20);
      if (lit > 0.1) P.smudge(cx + Math.cos(a) * R, cy + Math.sin(a) * R, 16, 16, { tint: 'ember', a: 0.45 * lit });
      P.ball(cx + Math.cos(a) * R, cy + Math.sin(a) * R, 5.5, { seed: i }); }
    P.label('can be read', cx, cy + R + 36, { size: 16, align: 'center' });
    var tx = W * 0.72, ty = H * 0.5, pts = [];
    for (i = 0; i < 46; i++) pts.push([tx + (hn(i * 2.1) - 0.5) * R * 2.2, ty + (hn(i * 5.3) - 0.5) * R * 2.2]);
    for (i = 0; i < 46; i++) for (var j = i + 1; j < 46; j += 3) P.thread(pts[i], pts[j], { seed: i * 50 + j, a: 0.08, sag: 2 });
    pts.forEach(function (p, k) { P.knot(p[0], p[1], 2, 0.35); });
    P.label('scores well', tx, ty + R + 36, { size: 16, align: 'center', a: 0.45 });
  }
  var DRAW = { burn: burn, moire: moire, ring: ring, bug: bug, shelf: shelf, lean: lean };

  function frame(now) {
    if (!last) last = now; var t = now - since;
    g.setTransform(dpr, 0, 0, dpr, 0, 0); P.ground(W, H, 5);
    g.globalAlpha = Math.min(1, t / 500); DRAW[scene](still ? 99999 : t); g.globalAlpha = 1;
    if (!still) requestAnimationFrame(frame);
  }
  function show(s) { if (s === scene || !DRAW[s]) return; scene = s; since = performance.now(); cap.textContent = CAPS[s]; if (still) frame(performance.now()); }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) show(e.target.getAttribute('data-scene')); });
  }, { rootMargin: '-45% 0px -45% 0px' });
  document.querySelectorAll('[data-scene]').forEach(function (el) { io.observe(el); });
  addEventListener('resize', function () { size(); if (still) frame(performance.now()); });
  size(); cap.textContent = CAPS[scene]; since = performance.now(); requestAnimationFrame(frame);
})();
