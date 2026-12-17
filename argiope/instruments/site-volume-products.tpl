<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.pr-out{font:600 15px/1.6 system-ui,sans-serif;margin:.4em 0}
.cc-row label{min-width:5.5em}
#replay{font-size:13px;color:var(--mute)}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="cc-wide">
  <p class="cc-kicker">@@AG:fields:p@@</p>
  <h1 class="cc-title">@@AG:fields:h1@@</h1>
  <p class="cc-lede">@@AG:fields:p-2@@</p>

  <div class="cc-toy">
    <div class="cc-stage"><canvas id="stage" width="900" height="620" aria-label="Three bands. Top: ticks counted out for b, each letting a into a bucket. Middle: a switch flipping a's sign with a duty cycle, and its running mean. Bottom: a and b as arrows on a circle, a twisted both ways by b's angle; the midpoint's shadow on the horizontal axis is a·b. Right of each band, the answer per tick against the true product."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label for="a">@@AG:fields:label@@</label><input id="a" type="range" min="-1" max="1" step="0.01" value="@@AG:initial:a@@"><span id="av">0.70</span></div>
        <div class="cc-row"><label for="b">@@AG:fields:label-2@@</label><input id="b" type="range" min="-1" max="1" step="0.01" value="@@AG:initial:b@@"><span id="bv">-0.50</span></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <span class="cc-seg" id="kseg"><button class="cc-btn" type="button" data-k="4">@@AG:fields:button@@</button><button class="cc-btn on" type="button" data-k="8">@@AG:fields:button-2@@</button><button class="cc-btn" type="button" data-k="16">@@AG:fields:button-3@@</button></span></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="play">@@AG:fields:button-4@@</button><button class="cc-btn" type="button" id="step">@@AG:fields:button-5@@</button><button class="cc-btn" type="button" id="restart">@@AG:fields:button-6@@</button></div>
        <p class="pr-out" id="out"></p>
        <p id="replay"></p>
      </div>
      <p><b>Try first:</b> press <i>Restart</i> and watch the right-hand plots. The plane (bottom) is right on the first tick. The count (top) climbs to the answer and is done after K ticks. The mixer (middle) wobbles toward it and takes about twice as long. Now set K to 16: the count gets twice as precise, and twice as slow.</p>
      <p>@@AG:fields:p-3@@</p>
      <div class="cc-note"><b>Honest note.</b> All three boards here are built from the compiler's exact geometry (switch, turn, add, scale), with no learned weights, and are replayed against Python. The plane answers in a single tick only because a and b arrive already as angles. When the shelf's learned number-to-angle cell has to make the angle (the <code>strip_glue</code> board), the answer takes about 5 ticks and is off by 0.02-0.03. The time comes back in the encoding.</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-4@@</p>
        <p>@@AG:fields:p-5@@</p>
        <table class="cc-claims"><tr><th>Board</th><th>Error (rms)</th><th>Ticks to 0.05</th></tr>
          <tr><td>Count, K = 4 / 8 / 16</td><td>0.043 / 0.020 / 0.010</td><td>3 / 6 / 11</td></tr>
          <tr><td>Ring mixer, K = 4 / 8 / 16</td><td>0.088 / 0.044 / 0.021</td><td>never / 15 / 30</td></tr>
          <tr><td>Plane, a and b given as angles</td><td class="ok">0.000</td><td>1</td></tr>
          <tr><td>Plane, angle made by the learned cell (strip_glue), arrows in the adder's range</td><td class="ok">0.023</td><td>5</td></tr>
          <tr><td>Same with unit arrows, outside the adder's schooled range</td><td>0.082 (gain 0.75)</td><td>never</td></tr>
          <tr><td>Plane with the shelf adder, arrows in range</td><td class="ok">0.013</td><td>3</td></tr>
          <tr><td>Shelf adder as the count's bucket</td><td class="fail">0.08-0.27: it answers a tick late, so the loop through it is two ticks long</td><td>never</td></tr>
        </table>
        <p><b>Pre-charging.</b> Most of the learned plane's wait goes into making b's angle. If b changes slowly, the angle can be made early and held, like a capacitor charged before it is needed. A new a then costs 2 ticks instead of 4, and those 2 are the learned adder's lag. An exact sample-and-hold (a switch that feeds back its own last value) keeps b's angle after b's input is gone. The shelf's learned hold part cannot store an angle. Radios work the same way: the mixer's local oscillator runs all the time, so its phase is always ready.</p>
        <table class="cc-claims"><tr><th>Pre-charged plane (learned cell and adder)</th><th>Ticks to 0.05</th><th>Error after</th></tr>
          <tr><td>Cold: a and b appear together</td><td>4</td><td>0.02</td></tr>
          <tr><td>a changes, b's angle already made</td><td class="ok">2</td><td>0.02</td></tr>
          <tr><td>b loaded, then unplugged; exact hold</td><td class="ok">2, and holds</td><td>0.02 after 32 ticks</td></tr>
          <tr><td>Same with no store (cell on its input)</td><td class="fail">never</td><td>0.30</td></tr>
          <tr><td>Same with the shelf hold part</td><td class="fail">never</td><td>0.38</td></tr>
        </table>
        <p><b>Seams read the remainder.</b> Halving the sum of the two turns keeps a·b and throws the rest away. Put a seam (a half-turn) on one branch and the same pair of turns gives the difference instead. That carries the products of the sines, so one pair of turns holds four products, at 0.02-0.04 each with the learned angle cell. For the count, carry b's remainder through a seam into a second, finer pass in which each tick lets in a/K. Two digits of 4 ticks match one digit of 16, and two digits of 8 match one digit of 64. Precision then grows like positional notation instead of one tick at a time. The body has to hand b over as digits.</p>
        <table class="cc-claims"><tr><th>Count in ticks</th><th>One digit</th><th>Two digits (remainder carried)</th></tr>
          <tr><td>8</td><td>0.020</td><td class="ok">0.010</td></tr>
          <tr><td>16</td><td>0.010</td><td class="ok">0.0026</td></tr>
        </table>
        <p>@@AG:fields:p-6@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/volumes/products.py">volumes/products.py</a> and the boards in <code>volumes/products/</code>. The log entries are 2026-12-13 17:59, 18:02 18:40 (pre-charging, <a href="https://github.com/trbremm/creepy-crawlers/blob/main/volumes/precharge.py">volumes/precharge.py</a>) and 18:41 (seams, <a href="https://github.com/trbremm/creepy-crawlers/blob/main/volumes/seam_remainder.py">volumes/seam_remainder.py</a>). The between-worlds probe (<a href="universe.html">tiny universes</a>) checks that all of these are real products. A nudge to a moves the answer one way in one context and the other way in another (align 0.07-0.31, where a sum gives 1.00). Companions: <a href="tensors.html">Can a volume do what a tensor does?</a> and <a href="transformers.html">Remembering in a travelling wave</a>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="products_data.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script>
'use strict';
const $ = id => document.getElementById(id), D = window.PRODUCTS_DATA;
const cv = $('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx), W = 900, H = 620;
cv.width = 2 * W; cv.height = 2 * H; ctx.scale(2, 2);

// ---- the three boards, tick by tick (same arithmetic as volumes/products/*.json)
function countFlags(b, K, T) { const n = Math.round(K * Math.abs(b)); return Array.from({ length: T }, (_, t) => t < n ? Math.sign(b) : 0); }
function carrier(b, K, T) { const share = Math.round(K * (1 + b) / 2) / K; let acc = 0; const out = []; for (let t = 0; t < T; t++) { acc += share; const on = acc >= 1 - 1e-9; if (on) acc -= 1; out.push(on ? 1 : 0); } return out; }
function timeBoard(a, b, K, T) { const f = countFlags(b, K, T); let acc = 0; return f.map(s => (acc += s * a, acc / K)); }
function mixerBoard(a, b, K, T) { const c = carrier(b, K, T); let y = 0; return c.map(on => (y = (on ? a : -a) / K + (K - 1) / K * y, y)); }
function planeBoard(a, b) {
  const al = Math.acos(Math.max(-1, Math.min(1, a))), be = Math.acos(Math.max(-1, Math.min(1, b)));
  const A = [Math.cos(al), Math.sin(al)], up = [Math.cos(al + be), Math.sin(al + be)], dn = [Math.cos(al - be), Math.sin(al - be)];
  return { al, be, A, up, dn, ab: (up[0] + dn[0]) / 2 };
}

(function replay() {
  let worst = 0;
  for (const c of D.cases) {
    const T = c.time.length, t = timeBoard(c.a, c.b, c.K, T), m = mixerBoard(c.a, c.b, c.K, T);
    for (let i = 0; i < T; i++) worst = Math.max(worst, Math.abs(t[i] - c.time[i]), Math.abs(m[i] - c.mixer[i]));
  }
  for (const c of D.plane) worst = Math.max(worst, Math.abs(planeBoard(c.a, c.b).ab - c.ab));
  $('replay').textContent = `Replay against the compiled boards in Python: ${D.cases.length * 2 + D.plane.length} runs, worst difference ${worst.toExponential(1)}.`;
})();

let a = 0.7, b = -0.5, K = 8, tick = 0, playing = true, last = 0;
const T = () => 3 * K;
// a and b may change while it runs: each board sees the current values tick by tick
let hist = { time: [], mixer: [], plane: [], truth: [] }, state = null;
function reset() { tick = 0; hist = { time: [], mixer: [], plane: [], truth: [] }; state = { acc: 0, y: 0, cacc: 0, flags: countFlags(b, K, 4 * K), b0: b }; }
function advance() {
  if (tick >= T()) { reset(); }
  const s = state, f = s.flags[tick] || 0;
  s.acc += f * a;
  const share = Math.round(K * (1 + b) / 2) / K; s.cacc += share; const on = s.cacc >= 1 - 1e-9; if (on) s.cacc -= 1; s.on = on;
  s.y = (on ? a : -a) / K + (K - 1) / K * s.y;
  hist.time.push(s.acc / K); hist.mixer.push(s.y); hist.plane.push(planeBoard(a, b).ab); hist.truth.push(a * b);
  tick++;
}

function band(y0, title, sub) { P.label(title, 20, y0 + 24, { size: 17 }); P.label(sub, 20, y0 + 44, { size: 12, a: 0.6 }); }
function plot(y0, key, wash) {
  const x0 = 600, w = 270, h = 150, top = y0 + 25, mid = top + h / 2, n = T();
  P.thread([x0, mid], [x0 + w, mid], { a: 0.25 }); P.thread([x0, top], [x0, top + h], { a: 0.25 });
  const yv = v => mid - v * h / 2;
  const tr = hist.truth; if (tr.length) P.thread([x0, yv(a * b)], [x0 + w, yv(a * b)], { a: 0.5, w: 1.2 });
  P.label('a·b', x0 + w + 4, yv(a * b) + 4, { size: 11, a: 0.6 });
  const pts = hist[key].map((v, i) => [x0 + (i + 1) * w / n, yv(v)]);
  if (pts.length > 1) P.line(pts, { w: 2 });
  for (const p of pts) P.knot(p[0], p[1], 2.2);
  if (key !== 'plane' && K > 0) { const xk = x0 + K * w / n; P.thread([xk, top], [xk, top + h], { a: 0.2 }); P.label('K', xk - 4, top + h + 14, { size: 11, a: 0.5 }); }
  P.label('ticks →', x0 + w - 44, top + h + 14, { size: 11, a: 0.5 });
  if (pts.length) { const v = hist[key][hist[key].length - 1]; P.label(v.toFixed(3), x0 + 4, top + 12, { size: 12 }); }
}

function draw() {
  P.ground(W, H);
  const n = T();
  // --- band 1: count
  band(0, 'Count it out in time', `b becomes ${Math.round(K * Math.abs(b))} of ${K} ticks; each lets ${b < 0 ? '−a' : 'a'} into the bucket`);
  const f = state.flags, bx = 20, by = 70, bw = Math.min(30, 540 / n);
  for (let t = 0; t < n; t++) {
    const x = bx + t * bw;
    P.line([[x, by], [x + bw - 4, by], [x + bw - 4, by + 26], [x, by + 26]], { close: true, w: 1, a: t < tick ? 0.8 : 0.3 });
    if (f[t]) P.wash(g => g.rect(x + 2, by + 2, bw - 8, 22), f[t] > 0 ? 'moss' : 'ember', t < tick ? 0.55 : 0.18);
  }
  P.label('tick', bx, by + 44, { size: 11, a: 0.5 });
  const bucketX = 380, bucketY = 120, lvl = (hist.time.at(-1) || 0);
  P.line([[bucketX, bucketY], [bucketX, bucketY + 60], [bucketX + 120, bucketY + 60], [bucketX + 120, bucketY]], { w: 2 });
  P.seg(bucketX, bucketY + 30, bucketX + 120, bucketY + 30, { a: 0.25, w: 1 });
  const hpx = lvl * 30; P.wash(g => g.rect(bucketX + 3, bucketY + 30 - Math.max(hpx, 0), 114, Math.abs(hpx)), lvl >= 0 ? 'moss' : 'ember', 0.5);
  P.label('bucket ÷ K', bucketX + 128, bucketY + 34, { size: 12, a: 0.7 });
  plot(0, 'time', 'moss');
  // --- band 2: ring mixer
  const y2 = 205; P.thread([0, y2], [W, y2], { a: 0.2 });
  band(y2, 'Flip its sign (ring mixer)', `on for ${Math.round(K * (1 + b) / 2)} of ${K} ticks: pass a; off: pass −a; keep a running mean`);
  const c = carrier(b, K, n); const sy = y2 + 95, sh = 22;
  const wave = []; for (let t = 0; t < n; t++) { const x = bx + t * bw, v = c[t] ? -sh : sh; wave.push([x, sy + v], [x + bw, sy + v]); }
  P.line(wave, { w: 1.6, a: 0.5 });
  P.knot(bx + Math.min(tick, n) * bw, sy + (c[Math.max(0, tick - 1)] ? -sh : sh), 3.5);
  P.label('a', bx - 12, sy - sh + 4, { size: 11, a: 0.6 }); P.label('−a', bx - 16, sy + sh + 4, { size: 11, a: 0.6 });
  P.label('running mean', 380, sy + 60, { size: 12, a: 0.7 });
  plot(y2, 'mixer', 'sea');
  // --- band 3: plane
  const y3 = 410; P.thread([0, y3], [W, y3], { a: 0.2 });
  band(y3, 'Turn it in the plane', 'a = shadow of arrow A, b = shadow of arrow B; turn A by B both ways, halve the sum');
  const pl = planeBoard(a, b), cx = 250, cy = y3 + 132, R = 66;
  P.circle(cx, cy, R, { a: 0.35 }); P.thread([cx - R - 14, cy], [cx + R + 14, cy], { a: 0.3 });
  const tip = v => [cx + R * v[0], cy - R * v[1]];
  P.arrow(cx, cy, ...tip(pl.A), { w: 2.2 }); P.label('A', ...tip(pl.A).map((v, i) => v + (i ? -6 : 6)), { size: 13 });
  P.arrow(cx, cy, ...tip([b, Math.sqrt(1 - b * b)]), { w: 1.2, a: 0.45 }); P.label('B', ...tip([b, Math.sqrt(1 - b * b)]).map((v, i) => v + (i ? -6 : 6)), { size: 12, a: 0.6 });
  P.arrow(cx, cy, ...tip(pl.up), { w: 1.4, col: Pyro.tint('moss', 0.9) }); P.arrow(cx, cy, ...tip(pl.dn), { w: 1.4, col: Pyro.tint('ember', 0.9) });
  const midp = tip([(pl.up[0] + pl.dn[0]) / 2, (pl.up[1] + pl.dn[1]) / 2]);
  P.thread(tip(pl.up), tip(pl.dn), { a: 0.4 }); P.knot(...midp, 3.5);
  P.thread([midp[0], midp[1]], [midp[0], cy], { a: 0.5 }); P.knot(midp[0], cy, 4);
  P.label('a·b', midp[0] - 10, cy + 18, { size: 12 });
  P.label('turned by +β', 380, y3 + 90, { size: 12, col: Pyro.tint('moss', 1) });
  P.label('turned by −β', 380, y3 + 110, { size: 12, col: Pyro.tint('ember', 1) });
  P.label('midpoint’s shadow = a·b', 380, y3 + 135, { size: 12, a: 0.7 });
  plot(y3, 'plane', 'ochre');
  const at = k => (hist[k].at(-1) ?? 0).toFixed(3);
  $('out').innerHTML = `tick ${tick} of ${n} · true a·b = <b>${(a * b).toFixed(3)}</b><br>count ${at('time')} · mixer ${at('mixer')} · plane ${at('plane')}`;
}

function frame(ts) {
  if (playing && ts - last > 320) { last = ts; advance(); draw(); }
  requestAnimationFrame(frame);
}
$('a').oninput = e => { a = +e.target.value; $('av').textContent = a.toFixed(2); draw(); };
$('b').oninput = e => { b = +e.target.value; $('bv').textContent = b.toFixed(2); draw(); };
for (const btn of $('kseg').querySelectorAll('button')) btn.onclick = () => { K = +btn.dataset.k; $('kseg').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === btn)); reset(); draw(); };
$('play').onclick = () => { playing = !playing; $('play').textContent = playing ? 'Pause' : 'Play'; };
$('step').onclick = () => { playing = false; $('play').textContent = 'Play'; advance(); draw(); };
$('restart').onclick = () => { reset(); draw(); };
reset(); draw(); requestAnimationFrame(frame);
</script>
</body>
</html>
