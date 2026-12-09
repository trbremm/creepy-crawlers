// The calibration page's live view: the fruit fly's trained bearing eye (vision/stack.Stack, mirror pair, density 1) stepped in the browser
// from docs/fly/fly_parts.js, with its calibration gain from docs/fly/fly_calib.js (fly/export_calib.py). A fruit sits at a bearing and a
// distance in the ring's plane; the eye's arrow should be a unit arrow pointing at it. Drawn with the owner's pyrography kit (style/pyro.js).
(function () {
  const P = window.FLY_PARTS, CAL = window.FLY_CALIB, NOM = P.consts.NOM, AL = P.consts.ALPHA, FR = P.consts.FR;
  class Sparse { constructor(n, W) { this.i = Int32Array.from(W.i); this.j = Int32Array.from(W.j); this.w = Float64Array.from(W.w); }
    mul(h, out) { out.fill(0); const I = this.i, J = this.j, w = this.w; for (let k = 0; k < w.length; k++) out[I[k]] += w[k] * h[J[k]]; return out; } }
  class Eye {   // same as docs/fly/index.html
    constructor(e) { this.e = e; this.W = new Sparse(e.n, e.W); this.h = [new Float64Array(e.n), new Float64Array(e.n)]; this.tmp = new Float64Array(e.n);
      this.mi = [...Array(NOM).keys()].map(i => (NOM - i) % NOM); this.o = new Float64Array(NOM); }
    step(b) {
      const e = this.e, o2 = [new Float64Array(NOM), new Float64Array(NOM)];
      for (let r = 0; r < 2; r++) {
        const x = r === 0 ? b : this.mi.map(i => b[i]), h = this.h[r]; this.W.mul(h, this.tmp);
        for (let k = 0; k < e.n; k++) { const dr = x[e.col[k]] * e.gin[k] + e.bias[k]; h[k] = (1 - AL) * h[k] + AL * Math.tanh(e.A[k] * h[k] + this.tmp[k] + dr); }
        for (let k = 0; k < NOM; k++) o2[r][k] = e.c;
        for (let k = 0; k < e.n; k++) o2[r][e.col[k]] += h[k] * e.ro[k];
      }
      let ax = 0, ay = 0;
      for (let i = 0; i < NOM; i++) { this.o[i] = 0.5 * (o2[0][i] + o2[1][this.mi[i]]); const ph = 2 * Math.PI * i / NOM; ax += this.o[i] * Math.cos(ph); ay += this.o[i] * Math.sin(ph); }
      return [ax * 2 / NOM, ay * 2 / NOM];
    }
  }
  function brightness(az, dist) {   // fly/fly.py ring_brightness, fruit in the ring's plane
    const acc = 0.5 * 2 * Math.PI / NOM, size = Math.atan(FR / dist), b = new Array(NOM);
    for (let i = 0; i < NOM; i++) { let d = 2 * Math.PI * i / NOM - az; d = Math.atan2(Math.sin(d), Math.cos(d)); b[i] = 0.05 + 0.6 * Math.exp(-d * d / (2 * (acc * acc + size * size))); }
    return b;
  }
  const $ = id => document.getElementById(id), cv = $('eyecv'), ctx = cv.getContext('2d'), K = Pyro.kit(ctx);
  let seed = '1', eye = new Eye(P.seeds[seed].eye), az = 0.6, dist = 0.15, spin = true, out = [0, 0], b = brightness(az, dist), hist = [];
  document.querySelectorAll('[data-eseed]').forEach(bt => bt.onclick = () => { seed = bt.dataset.eseed; eye = new Eye(P.seeds[seed].eye); hist = [];
    document.querySelectorAll('[data-eseed]').forEach(x => x.className = x === bt ? 'on' : ''); });
  $('edist').oninput = () => { dist = +$('edist').value / 100; $('edistv').textContent = `${$('edist').value} cm`; };
  $('espin').onclick = () => { spin = !spin; $('espin').textContent = spin ? 'Stop the fruit' : 'Move the fruit'; $('espin').className = spin ? 'on' : ''; };
  const pick = ev => { const r = cv.getBoundingClientRect(); az = Math.atan2(-(ev.clientY - r.top - r.height / 2), ev.clientX - r.left - r.width / 2); spin = false; $('espin').textContent = 'Move the fruit'; $('espin').className = ''; };
  cv.addEventListener('pointerdown', ev => { pick(ev); cv.setPointerCapture(ev.pointerId); });
  cv.addEventListener('pointermove', ev => { if (ev.buttons) pick(ev); });
  function frame() {
    if (spin) az += 0.006;
    b = brightness(az, dist); for (let k = 0; k < 3; k++) out = eye.step(b);
    const g = CAL.seeds[seed].eye, L = Math.hypot(...out); hist.push(L); if (hist.length > 240) hist.shift();
    draw(g); requestAnimationFrame(frame);
  }
  function draw(g) {
    const dpr = window.devicePixelRatio || 1, w = cv.clientWidth, h = cv.clientHeight;
    if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); K.ground(w, h, 3);
    const ha = h - 78, cx = w / 2, cy = 8 + ha / 2, R = Math.min(w, ha) / 2 / 1.8, X = (x) => cx + x * R, Y = (y) => cy - y * R;
    K.circle(cx, cy, R, { w: 1.1, a: 0.55, seed: 7 });                                   // the unit circle: what the port promises
    K.label('unit circle: the port’s promise', cx, cy + R * 0.55, { size: 13, a: 0.6, align: 'center' });
    for (let i = 0; i < NOM; i++) {                                                         // the eye's 12 columns, lit by the fruit
      const ph = 2 * Math.PI * i / NOM, ex = cx + 1.32 * R * Math.cos(ph), ey = cy - 1.32 * R * Math.sin(ph), bb = (b[i] - 0.05) / 0.6;
      if (bb > 0.05) K.smudge(ex, ey, 11, 11, { tint: 'ochre', a: 0.75 * bb });
      K.circle(ex, ey, 6, { w: 0.9, a: 0.45 + 0.5 * bb, seed: 20 + i }); if (bb > 0.3) K.knot(ex, ey, 2.2, bb);
    }
    const fx = cx + 1.62 * R * Math.cos(az), fy = cy - 1.62 * R * Math.sin(az);
    K.ball(fx, fy, 9, { seed: 21, wash: Pyro.tint('ember', 0.4) }); K.label('fruit', fx + 12, fy + 4, { size: 13, a: 0.75 });
    K.arrow(cx, cy, X(g * out[0]), Y(g * out[1]), { w: 4.5, col: Pyro.tint('rust', 0.85), head: 11, seed: 5 });   // calibrated arrow
    K.arrow(cx, cy, X(out[0]), Y(out[1]), { w: 1.6, a: 0.9, seed: 3 });                                             // raw arrow, drawn over it
    K.knot(cx, cy, 3);
    const L = Math.hypot(...out), err = Math.abs(Math.atan2(Math.sin(Math.atan2(out[1], out[0]) - az), Math.cos(Math.atan2(out[1], out[0]) - az))) * 180 / Math.PI;
    // length trace along the bottom
    const bx = 30, bw = w - 60, by = h - 16, bh = 44; K.seg(bx, by, bx + bw, by, { w: 0.8, a: 0.4, seed: 9 }); K.seg(bx, by - bh, bx + bw, by - bh, { w: 0.6, a: 0.25, seed: 10 });
    K.label('1.1', bx - 22, by - bh + 4, { size: 12, a: 0.6 }); K.label('0.5', bx - 22, by + 4, { size: 12, a: 0.6 }); K.seg(bx, by - bh * 0.5 / 0.6, bx + bw, by - bh * 0.5 / 0.6, { w: 0.6, a: 0.35, seed: 11 }); K.label('1', bx - 14, by - bh * 0.5 / 0.6 + 4, { size: 12, a: 0.6 }); K.label('arrow length over time: raw (ink), calibrated (rust)', bx, by - bh - 6, { size: 12, a: 0.6 });
    if (hist.length > 1) { K.trail(hist.map((v, i) => [bx + bw * i / 239, by - bh * Math.max(0, Math.min(1.2, v) - 0.5) / 0.6]), { w: 1.4 }); K.trail(hist.map((v, i) => [bx + bw * i / 239, by - bh * Math.max(0, Math.min(1.2, g * v) - 0.5) / 0.6]), { w: 2, tint: 'rust' }); }
    $('er1').textContent = `raw length ${L.toFixed(2)} · gain ${g.toFixed(2)} · calibrated ${(g * L).toFixed(2)}`;
    $('er2').textContent = `bearing error ${err.toFixed(1)}° (the gain does not change the direction)`;
  }
  requestAnimationFrame(frame);
})();
