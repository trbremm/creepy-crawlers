/* hero.js: the landing page's living drawing (2026-12-13), in the owner's pyrography style (pyro.js).
   A loop volume: points on a ring, each hearing only its neighbours, carry one pulse round and round.
   A seam (a twist in the join) turns the pulse over as it passes; two seams cancel. A small bug walks
   the rim. Click or tap the ring to add a seam there, or click a seam to take it away.
   It is a drawing of the idea, not a trained part: the trained loops are on the seams page. */
(function () {
  'use strict';
  var cv = document.getElementById('hero'); if (!cv || !window.Pyro) return;
  var g = cv.getContext('2d'), P = Pyro.kit(g), hn = Pyro.hn;
  var N = 36, TAU = Math.PI * 2, seams = [2.35], theta = -1.2, parity = 0, last = 0, trail = [], W = 0, H = 0, dpr = 1;
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, visible = true, bugA = 0.4;
  var pts = []; for (var i = 0; i < N; i++) pts.push({ a: i / N * TAU, j: (hn(i * 3.7) - 0.5) * 0.08, r: (hn(i * 9.1) - 0.5) * 0.05 });

  function size() {
    var r = cv.getBoundingClientRect(); dpr = Math.min(2, window.devicePixelRatio || 1);
    W = r.width; H = r.height; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
  }
  function geo() { var R = Math.min(W, H) * 0.3; return { cx: W * 0.5, cy: H * 0.47, R: R }; }
  function wrap(a) { a %= TAU; return a < 0 ? a + TAU : a; }
  function crossed(a0, a1, s) { a0 = wrap(a0); a1 = wrap(a1); s = wrap(s); return a0 <= a1 ? (s > a0 && s <= a1) : (s > a0 || s <= a1); }

  function draw(t) {
    var o = geo(), cx = o.cx, cy = o.cy, R = o.R, m, tint = parity ? 'ash' : 'ember';
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    P.ground(W, H, 3);
    // where it started: two families of rings, slightly apart, make a moiré (MOIRE_HISTORY.txt)
    for (var m = 1; m < 22; m++) { P.circle(cx - 5, cy, m * 9, { seed: m, w: 0.7, a: 0.13 }); P.circle(cx + 5, cy, m * 9.4, { seed: m + 40, w: 0.7, a: 0.13 }); }
    // the links: each point hears its two neighbours (threads)
    var xy = pts.map(function (p) { var rr = R * (1 + p.r); return [cx + Math.cos(p.a + p.j) * rr, cy + Math.sin(p.a + p.j) * rr * 0.92]; });
    for (var i = 0; i < N; i++) { var b = xy[(i + 1) % N]; P.thread(xy[i], b, { seed: i + 5, a: 0.28, sag: 1.2, w: 0.8 }); }
    // the pulse's fading trail
    if (trail.length > 1) P.trail(trail, { tint: tint, a: 0.55, w: 5 });
    // the points, lit near the pulse
    for (i = 0; i < N; i++) {
      var d = Math.abs(((pts[i].a - wrap(theta)) % TAU + TAU + Math.PI) % TAU - Math.PI), lit = Math.exp(-d * d * 30);
      if (lit > 0.05) P.smudge(xy[i][0], xy[i][1], 7 + 14 * lit, 7 + 14 * lit, { tint: tint, a: 0.55 * lit });
      P.ball(xy[i][0], xy[i][1], 5.5 + 3 * lit, { seed: i + 1, wash: lit > 0.3 ? Pyro.tint(tint, 0.35) : null });
    }
    // seams: a burnt twist across the ring
    seams.forEach(function (s, k) {
      var c = Math.cos(s), sn = Math.sin(s), r0 = R * 0.8, r1 = R * 1.2;
      g.strokeStyle = Pyro.tint('rust', 0.5); g.lineWidth = 7; g.lineCap = 'round'; g.beginPath();
      g.moveTo(cx + c * r0, cy + sn * r0 * 0.92); g.lineTo(cx + c * r1, cy + sn * r1 * 0.92); g.stroke();
      P.seg(cx + c * r0, cy + sn * r0 * 0.92, cx + c * r1, cy + sn * r1 * 0.92, { w: 1.6, seed: 40 + k });
      P.label('seam', cx + c * (R * 1.32), cy + sn * (R * 1.3) * 0.92 + 4, { size: 13, align: 'center', a: 0.7 });
    });
    // the centre: a rule small enough to remember
    P.circle(cx, cy, 15, { seed: 77, w: 1.1, a: 0.7 }); P.knot(cx, cy, 3, 0.8);
    for (var k = 0; k < 4; k++) { var aa = k * TAU / 4 + 0.4; P.seg(cx + Math.cos(aa) * 5, cy + Math.sin(aa) * 5, cx + Math.cos(aa) * 13, cy + Math.sin(aa) * 13, { w: 0.9, a: 0.6, seed: 90 + k }); }
    P.label('one rule', cx, cy + 34, { size: 14, align: 'center', a: 0.75 });
    // the bug on the rim
    bug(cx, cy, R * 1.4, t);
    P.label(seams.length ? (seams.length + (seams.length === 1 ? ' seam: the pulse turns over as it passes' : ' seams: they multiply out')) : 'no seam: the pulse goes round unchanged',
      W / 2, H - 16, { size: 14, align: 'center', a: 0.7 });
  }

  function bug(cx, cy, Rb, t) {    // inked like the doodle page: a dark segmented body, thin splayed legs, fast feelers
    var a = bugA, x = cx + Math.cos(a) * Rb, y = cy + Math.sin(a) * Rb * 0.9, step = Math.sin(t / 150);
    g.save(); g.translate(x, y); g.rotate(a + Math.PI / 2); g.scale(1.9, 1.9);
    P.smudge(2, 4, 18, 11, { a: 0.16 });
    for (var s = -1; s <= 1; s += 2) for (var k = -1; k <= 1; k++) {
      var sw = ((k + 3 + (s > 0 ? 1 : 0)) % 2 ? 1 : -1) * step * 2.5, bx = k * 2.6;
      var kx = bx + k * 4 + sw, ky = s * 7, fx = bx + k * 9 + sw * 1.6, fy = s * (12 - Math.abs(k));
      P.line([[bx, s * 2], [kx, ky], [fx, fy]], { w: 0.9, a: 0.85, seed: 61 + k * 3 + s });
      P.knot(kx, ky, 0.9, 0.8);
    }
    P.ball(-8, 0, 7, { ry: 4.8, seed: 70, sa: 0.95, n: 110, fill: 'rgba(120,80,50,.55)' });
    for (var r = -12; r <= -5; r += 3.5) P.seg(r, -4, r + 0.8, 4, { w: 0.6, a: 0.5, seed: 80 + r });
    P.ball(0.5, 0, 3.8, { ry: 3.2, seed: 71, sa: 0.95, fill: 'rgba(110,70,45,.6)' });
    P.ball(5.6, 0, 2.6, { seed: 72, fill: 'rgba(90,55,35,.7)' });
    P.line([[7.5, -1], [12, -4], [16, -8]], { w: 0.6, a: 0.8, seed: 90 });
    P.line([[7.5, 1], [12, 4], [16, 7.5]], { w: 0.6, a: 0.8, seed: 91 });
    g.restore();
  }

  function tick(t) {
    var dt = last ? Math.min(50, t - last) : 16; last = t;
    var o = geo(), th0 = theta; theta += dt * 0.0016;
    seams.forEach(function (s) { if (crossed(th0, theta, s)) parity ^= 1; });
    var p = [o.cx + Math.cos(theta) * o.R, o.cy + Math.sin(theta) * o.R * 0.92];
    trail.push(p); if (trail.length > 26) trail.shift();
    bugA += dt * 0.00022;
    draw(t);
    if (!still && visible) requestAnimationFrame(tick); else last = 0;
  }

  cv.addEventListener('click', function (e) {
    var r = cv.getBoundingClientRect(), o = geo(), x = e.clientX - r.left - o.cx, y = (e.clientY - r.top - o.cy) / 0.92;
    var a = wrap(Math.atan2(y, x)), near = -1;
    seams.forEach(function (s, k) { var d = Math.abs(((s - a) % TAU + TAU + Math.PI) % TAU - Math.PI); if (d < 0.22) near = k; });
    if (near >= 0) seams.splice(near, 1); else if (seams.length < 5) seams.push(a); else seams = [a];
    if (still) { theta += 0.5; draw(performance.now()); }
  });
  window.addEventListener('resize', function () { size(); draw(performance.now()); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
    var v = es[0].isIntersecting; if (v && !visible && !still) { visible = true; requestAnimationFrame(tick); } visible = v;
  }).observe(cv);
  var guide = document.getElementById('guided');
  if (guide) {
    function reveal() {
      var target = document.getElementById(location.hash.slice(1));
      if (!target || !guide.contains(target)) return;
      guide.open = true;
      if (target.tagName === 'DETAILS') target.open = true;
      target.scrollIntoView();
    }
    guide.addEventListener('toggle', function () {
      if (guide.open) { size(); draw(performance.now()); }
    });
    window.addEventListener('hashchange', reveal);
    reveal();
  }
  size();
  if (still) draw(0); else requestAnimationFrame(tick);
})();
