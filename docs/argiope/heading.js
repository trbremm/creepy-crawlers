(() => {
  const D = window.HEADING, L = window.HeadingLaw;
  const cv = document.getElementById('view'), g = cv.getContext('2d'), P = Pyro.kit(g);
  const W = cv.width, H = cv.height, CX = W * 0.5, CY = H * 0.52, R = H * 0.42;
  const $ = id => document.getElementById(id);
  const state = { cloud: 1, way: 'numbered', signs: null, roll: false };
  let layout = null, coin = 1;

  function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32); }
  function reset() {
    const c = D.clouds[state.cloud], n = c.bonds.length;
    if (state.way === 'numbered') state.signs = new Array(n).fill(1);
    if (state.way === 'toward') state.signs = L.design(c, +$('dial').value);
    if (state.way === 'balanced') state.signs = L.balance(c);
    if (state.way === 'coins') { const r = rng(coin++); state.signs = Array.from({ length: n }, () => (r() < .5 ? -1 : 1)); }
    const xs = c.xyz.map(p => p[0]), ys = c.xyz.map(p => p[1]);
    const mx = (Math.min(...xs) + Math.max(...xs)) / 2, my = (Math.min(...ys) + Math.max(...ys)) / 2;
    const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys));
    const k = R * 1.45 / span;
    layout = { at: p => [CX + (p[0] - mx) * k, CY - (p[1] - my) * k] };
    draw();
  }
  const dir = (angle, r) => [CX + r * Math.cos(angle * Math.PI / 180), CY + r * Math.sin(angle * Math.PI / 180)];

  function draw() {
    const c = D.clouds[state.cloud], s = state.signs;
    const b = L.birth(c, s), cmd = L.command(c, s), moves = cmd.speed.some(v => v > .005);
    const head = cmd.heading[cmd.heading.length - 1];
    P.ground(W, H);
    // compass ring, sagging thread
    P.circle(CX, CY, R, { a: .35, w: 1.6, seed: 4 });
    for (let a = 0; a < 360; a += 30) {
      const [x0, y0] = dir(a, R - 10), [x1, y1] = dir(a, R + 10);
      P.seg(x0, y0, x1, y1, { a: .5, w: 1.4 });
      const [lx, ly] = dir(a, R + 44); P.label(a + '°', lx, ly + 8, { size: 24, align: 'center', a: .6 });
    }
    // springs, faint, with an arrow tick at the end read last
    c.bonds.forEach(([i, j], k) => {
      let [p, q] = [layout.at(c.xyz[i]), layout.at(c.xyz[j])];
      if (s[k] < 0) [p, q] = [q, p];
      const flip = s[k] < 0 && state.way === 'numbered';
      P.seg(p[0], p[1], q[0], q[1], { a: .32, w: 1.3, col: flip ? Pyro.tint('ember', .8) : undefined, seed: k });
      const mx = p[0] + (q[0] - p[0]) * .62, my = p[1] + (q[1] - p[1]) * .62, L2 = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1;
      const ux = (q[0] - p[0]) / L2, uy = (q[1] - p[1]) / L2;
      P.line([[mx - 10 * ux - 6 * uy, my - 10 * uy + 6 * ux], [mx, my], [mx - 10 * ux + 6 * uy, my - 10 * uy - 6 * ux]], { a: .55, w: 1.4, seed: k + 300 });
    });
    c.xyz.forEach((p, i) => { const [x, y] = layout.at(p); c.isf[i] ? P.circle(x, y, 7, { a: .55, w: 1.2, seed: i }) : P.ball(x, y, 9); });
    // the sum of the arrows
    const size = b.size, lenS = Math.min(R * .9, 22 * size + 30);
    const [sx, sy] = dir(b.bare, lenS);
    g.save(); g.lineWidth = 9; g.strokeStyle = Pyro.tint('ochre', .35); g.beginPath(); g.moveTo(CX, CY); g.lineTo(sx, sy); g.stroke(); g.restore();
    P.arrow(CX, CY, sx, sy, { w: 3.6, a: .95, head: 34 });
    // heading needle on the ring
    const [hx, hy] = dir(head, R);
    P.ball(hx, hy, moves ? 16 : 9);
    if (moves) P.label(head.toFixed(1) + '°', hx + (hx > CX ? 26 : -26), hy - 22, { size: 30, align: hx > CX ? 'left' : 'right' });
    let say = moves ? `It will roll toward <b>${head.toFixed(2)}°</b>. The arrows add up to ${size.toFixed(1)}, out of ${b.A.reduce((t, a) => t + Math.hypot(...a), 0).toFixed(0)} if all lined up.`
      : `The arrows cancel (sum ${size.toFixed(2)}). This newborn stays still.`;
    if (state.roll) {
      const m = +$('move').value, e = L.experience(c, s, m, +$('secs').value, +$('after').value);
      const [m0x, m0y] = dir(m, R * .25), [m1x, m1y] = dir(m, R * .75);
      P.trail([[m0x, m0y], [(m0x + m1x) / 2, (m0y + m1y) / 2], [m1x, m1y]], { w: 12, a: .35, tint: 'sea' });
      P.smudge(m1x, m1y, 30, 22, { a: .3, tint: 'sea' });
      const [ex, ey] = dir(e.now, R * .92);
      g.save(); g.lineWidth = 7; g.strokeStyle = Pyro.tint('ember', .45); g.beginPath(); g.moveTo(CX, CY); g.lineTo(ex, ey); g.stroke(); g.restore();
      P.arrow(CX, CY, ex, ey, { w: 2.4, a: .8, head: 26 });
      say += ` After rolling toward ${m}° for ${(+$('secs').value).toFixed(1)} s${+$('after').value ? ` and ${(+$('after').value).toFixed(1)} s of stillness` : ''}, its arrow points to <b>${e.now.toFixed(1)}°</b> (memory ${e.hold.toFixed(2)}× the birth pull, rings cut).`;
    }
    $('say').innerHTML = say;
    $('dialv').textContent = $('dial').value + '°'; $('movev').textContent = $('move').value + '°';
    $('secsv').textContent = (+$('secs').value).toFixed(1) + ' s'; $('afterv').textContent = (+$('after').value).toFixed(1) + ' s';
  }

  function pick(seg, attr, fn) {
    document.querySelectorAll(`#${seg} .cc-btn`).forEach(btn => btn.addEventListener('click', () => {
      document.querySelectorAll(`#${seg} .cc-btn`).forEach(x => x.classList.toggle('on', x === btn));
      fn(btn.dataset[attr]); reset();
    }));
  }
  pick('clouds', 'c', v => { state.cloud = +v; });
  pick('ways', 'w', v => { state.way = v; });
  $('dial').addEventListener('input', () => { if (state.way !== 'toward') { state.way = 'toward'; document.querySelectorAll('#ways .cc-btn').forEach(x => x.classList.toggle('on', x.dataset.w === 'toward')); } reset(); });
  ['move', 'secs', 'after'].forEach(id => $(id).addEventListener('input', () => { if (!state.roll) $('roll').click(); else draw(); }));
  $('roll').addEventListener('click', () => { state.roll = !state.roll; $('roll').setAttribute('aria-pressed', state.roll); $('roll').classList.toggle('on', state.roll); draw(); });
  cv.addEventListener('click', ev => {   // flip the spring nearest the click
    const r = cv.getBoundingClientRect(), x = (ev.clientX - r.left) * W / r.width, y = (ev.clientY - r.top) * H / r.height;
    const c = D.clouds[state.cloud]; let best = -1, bd = 40;
    c.bonds.forEach(([i, j], k) => {
      const [p, q] = [layout.at(c.xyz[i]), layout.at(c.xyz[j])], vx = q[0] - p[0], vy = q[1] - p[1];
      const t = Math.max(0, Math.min(1, ((x - p[0]) * vx + (y - p[1]) * vy) / (vx * vx + vy * vy || 1)));
      const d = Math.hypot(x - p[0] - t * vx, y - p[1] - t * vy); if (d < bd) { bd = d; best = k; }
    });
    if (best >= 0) { state.signs[best] *= -1; draw(); }
  });
  reset();
})();
