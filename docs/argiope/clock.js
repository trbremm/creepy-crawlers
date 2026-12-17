(() => {
  // the compiler's odd rings (autobrain/dna/parity.py E3): cells, slow link -> beat
  const COMPILED = [[4, 5], [6, 7], [8, 9], [10, 11], [12, 13], [14, 15]];
  const cv = document.getElementById('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx);
  const S = 52, X0 = 110, Y0 = 70, GW = 13, GH = 8;
  let n, slow, cells, pos, t, hist, paused = false, acc = 0, glow = 0;
  function layout(n) {            // a rectangle loop with n perimeter cells, head at its top-left
    const half = n / 2 + 2; const w = Math.ceil(half / 2), h = half - w;
    const c = [];
    for (let x = 0; x < w; x++) c.push([x, 0]);
    for (let y = 1; y < h; y++) c.push([w - 1, y]);
    for (let x = w - 2; x >= 0; x--) c.push([x, h - 1]);
    for (let y = h - 2; y >= 1; y--) c.push([0, y]);
    return c.map(([x, y]) => [x + 2, y + 1]);
  }
  // a world: one spark; links of one tick, the head -> cell 1 link of two ticks if slow
  function World(n, slow) {
    const W = { n, slow, at: 0, mid: false, t: 0, flashes: [0] };
    W.step = () => {
      if (W.mid) { W.mid = false; W.at = 1; }
      else if (W.at === 0 && slow) { W.mid = true; }
      else W.at = (W.at + 1) % n;
      W.t++;
      if (!W.mid && W.at === 0) { W.flashes.push(W.t); return true; }
      return false;
    };
    return W;
  }
  let pass = 0;
  for (const [c, beat] of COMPILED) { const w = World(c, true); for (let i = 0; i < 4 * beat; i++) w.step(); const f = w.flashes; if (f[f.length - 1] - f[f.length - 2] === beat) pass++; }
  let evenOK = 0;
  for (let c = 4; c <= 16; c += 2) { const w = World(c, false); for (let i = 0; i < 40; i++) w.step(); const f = w.flashes; if (f[f.length - 1] - f[f.length - 2] === c) evenOK++; }
  document.getElementById('check').textContent = `${pass} of ${COMPILED.length} odd beats match, ${evenOK} of 7 plain rings even`;
  let W;
  const reset = () => { n = +document.getElementById('cells').value; slow = document.getElementById('slow').checked;
    document.getElementById('ncells').textContent = n; cells = layout(n); W = World(n, slow); draw(); readout(); };
  const xy = ([gx, gy]) => [X0 + gx * S, Y0 + gy * S];
  function draw() {
    P.ground(cv.width, cv.height);
    for (let gx = 0; gx < GW; gx++) for (let gy = 0; gy < GH; gy++) {
      const [x, y] = xy([gx, gy]);
      if ((gx + gy) % 2 === 0) P.stippleRect(x - S / 2 + 3, y - S / 2 + 3, S - 6, S - 6, { side: 'even', n: 90, seed: gx * 31 + gy, a: .35 });
    }
    P.grid(X0 - S / 2, Y0 - S / 2, GW * S, GH * S, S);
    for (let i = 0; i < n; i++) { const a = xy(cells[i]), b = xy(cells[(i + 1) % n]); P.seg(a[0], a[1], b[0], b[1], { w: 2.2 }); }
    if (slow) { const a = xy(cells[0]), b = xy(cells[1]); P.tube([a, b], 9); P.label('slow link', (a[0] + b[0]) / 2, a[1] - 26, { size: 13, align: 'center' }); }
    for (let i = 0; i < n; i++) { const [x, y] = xy(cells[i]); P.ball(x, y, 12, { seed: i + 3, wash: i === 0 ? Pyro.tint('moss', .5) : null }); }
    const [hx, hy] = xy(cells[0]);
    P.label('head', hx - 40, hy + 4, { size: 13, align: 'right' });
    let sx, sy;
    if (W.mid) { const a = xy(cells[0]), b = xy(cells[1]); sx = (a[0] + b[0]) / 2; sy = (a[1] + b[1]) / 2; }
    else [sx, sy] = xy(cells[W.at]);
    P.smudge(sx, sy, 16, 16, { tint: 'ember' }); P.ball(sx, sy, 7, { seed: 99, wash: Pyro.tint('ember', .85) });
    P.ball(780, 480, 34, { seed: 5, wash: glow > 0 ? Pyro.tint('ochre', .4 + .5 * glow) : null }); P.label('lamp', 780, 535, { size: 14, align: 'center' });
    const y0 = 560, x0 = 70, x1 = 690, span = 60; P.thread([x0, y0], [x1, y0]);
    for (const f of W.flashes) { const x = x1 - (W.t - f) * (x1 - x0) / span; if (x >= x0) P.knot(x, y0, 4); }
    for (let k = 0; k <= span; k += 2) { const x = x1 - k * (x1 - x0) / span; P.seg(x, y0 - 4, x, y0 + 4, { w: .6 }); }
    P.label('flashes, newest right; marks every 2 ticks', x0, y0 + 22, { size: 12 });
  }
  function readout() {
    document.getElementById('tick').textContent = W.t;
    const c = W.mid ? null : cells[W.at];
    document.getElementById('colour').textContent = c === null ? 'link (between)' : ((c[0] + c[1]) % 2 === 0 ? 'dark' : 'light');
    const f = W.flashes; document.getElementById('beat').textContent = f.length > 1 ? `every ${f[f.length - 1] - f[f.length - 2]} ticks` : '?';
  }
  function tick() { if (W.step()) glow = 1; readout(); }
  let last = performance.now();
  function frame(now) {
    const rate = +document.getElementById('speed').value;
    if (!paused) { acc += (now - last) / 1000 * rate; while (acc >= 1) { tick(); acc -= 1; } }
    glow = Math.max(0, glow - (now - last) / 400); last = now; draw(); requestAnimationFrame(frame);
  }
  document.getElementById('cells').oninput = reset; document.getElementById('slow').onchange = reset;
  document.getElementById('pause').onclick = e => { paused = !paused; e.target.textContent = paused ? 'Run' : 'Pause'; };
  document.getElementById('step').onclick = () => { tick(); draw(); };
  reset(); requestAnimationFrame(frame);
})();
