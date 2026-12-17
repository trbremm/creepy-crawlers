<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.tv-out{font:600 15px/1.5 system-ui,sans-serif;margin:.4em 0}
.tv-out b{font-weight:700}
.cc-row label{min-width:7.5em}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="640" aria-label="Left: a ring of points multiplying two numbers, with a plot of its answers against the true product. Right: a ring choosing one of several bumps."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <span class="cc-seg" id="arm">
            <button class="cc-btn" type="button" data-arm="A">@@AG:fields:button@@</button>
            <button class="cc-btn on" type="button" data-arm="C4">@@AG:fields:button-2@@</button>
            <button class="cc-btn" type="button" data-arm="T">@@AG:fields:button-3@@</button>
            <button class="cc-btn" type="button" data-arm="Td">@@AG:fields:button-4@@</button></span></div>
        <div class="cc-row"><label for="a">@@AG:fields:label-2@@</label><input id="a" type="range" min="-1" max="1" step="0.01" value="@@AG:initial:a@@"></div>
        <div class="cc-row"><label for="b">@@AG:fields:label-3@@</label><input id="b" type="range" min="-1" max="1" step="0.01" value="@@AG:initial:b@@"></div>
        <div class="cc-row"><label for="dens">@@AG:fields:label-4@@</label><input id="dens" type="range" min="0" max="4" step="1" value="@@AG:initial:dens@@"><span id="densv">1x</span></div>
        <div class="cc-row"><label>@@AG:fields:label-5@@</label>
          <span class="cc-seg" id="place"><button class="cc-btn on" type="button" data-p="even">@@AG:fields:button-5@@</button><button class="cc-btn" type="button" data-p="jit">@@AG:fields:button-6@@</button><button class="cc-btn" type="button" data-p="random">@@AG:fields:button-7@@</button></span>
          <button class="cc-btn" type="button" id="redraw">@@AG:fields:button-8@@</button></div>
        <p class="tv-out" id="prodout"></p>
        <hr>
        <div class="cc-row"><label>@@AG:fields:label-6@@</label>
          <span class="cc-seg" id="inh"><button class="cc-btn on" type="button" data-i="G">@@AG:fields:button-9@@</button><button class="cc-btn" type="button" data-i="L">@@AG:fields:button-10@@</button></span></div>
        <div class="cc-row"><label for="gap">@@AG:fields:label-7@@</label><input id="gap" type="range" min="0" max="0.2" step="0.01" value="@@AG:initial:gap@@"><span id="gapv">5%</span></div>
        <div class="cc-row"><label>@@AG:fields:label-8@@</label>
          <span class="cc-seg" id="kopt"><button class="cc-btn" type="button" data-k="2">@@AG:fields:button-11@@</button><button class="cc-btn on" type="button" data-k="3">@@AG:fields:button-12@@</button><button class="cc-btn" type="button" data-k="4">@@AG:fields:button-13@@</button></span></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="restart">@@AG:fields:button-14@@</button><button class="cc-btn" type="button" id="fifty">@@AG:fields:button-15@@</button></div>
        <p class="tv-out" id="chooseout"></p>
        <p id="replay"></p>
      </div>
      <p><b>Try first:</b> pick <i>ring, arrow port</i>. Whatever a and b are, its answer barely moves: a ring that only hears and speaks through the arrow port cannot multiply, by symmetry. Switch to <i>4 slices</i> and drag density to ½x and 8x: the answer holds. Now pick <i>tensor</i> at ½x: half its units are gone and it falls apart.</p>
      <p>@@AG:fields:p-3@@ <i>Restart</i> a few times, then switch to <i>local</i>: every bump stays on, because no point hears all the options. Then shake the points (left controls set the right ring too) and watch near-ties go to whichever bump the points happen to favour.</p>
      <div class="cc-note"><b>Honest note.</b> These are small, made-for-the-question rings, not shelf parts: the multipliers are schooled (3 seeds each, numpy, <code>tensorvol/product.py</code>); the chooser is hand-set dynamics with no school (<code>tensorvol/choose.py</code>, 200 trials per cell). The left ring and tensor are seed 1, replayed here against Python.</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p><b>Volume to tensor: always.</b> Freeze one draw of points and a volume is a sparse tensor: each link weight is the shared rule evaluated at two positions, divided by the density. The compiler already does this, and its replays match the volume to 1e-12. What the tensor loses is the rule that made it: it cannot make the same part at another density.</p>
        <p><b>Tensor to volume: only with help.</b> Any weight table can be called a function of positions, but that gains nothing. With the volume's real limits (one smooth shared rule, short reach, low dimension) a plain volume is a convolution. Lopsided fields (a base or read-out that varies with angle) undo the symmetry; time, a ring-wide mean or the board's ports supply long-range wiring.</p>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Runs</th></tr>
          <tr><td>Arrow-port ring makes a·b or a²</td><td class="fail">never: error 1.00 of the target's spread at every density (a symmetry law)</td><td>3 seeds</td></tr>
          <tr><td>Ring with 4 slices, read-out harmonics 0-2, makes a·b</td><td class="ok">error 0.05 at ½x, 0.02 at 8x (40 weights)</td><td>3 seeds × 20 draws</td></tr>
          <tr><td>Tensor of 16 units makes a·b</td><td class="ok">0.01 at its own size</td><td>3 seeds</td></tr>
          <tr><td>Same tensor with half its units</td><td class="fail">1.57</td><td>3 seeds × 20 draws</td></tr>
          <tr><td>Tensor schooled with dropping units</td><td>0.55 at ½x, but 0.32 at full size</td><td>3 seeds</td></tr>
          <tr><td>Scattered (not even) ring at ½x</td><td>0.30: like a tensor with dropout</td><td>3 seeds × 20 draws</td></tr>
          <tr><td>Local inhibition picks one of 2-4 bumps</td><td class="fail">several stay on in ≥ 97% of trials</td><td>28,800 trials</td></tr>
          <tr><td>Ring-wide mean, even ring, 2x-3x, bump 2% taller</td><td class="ok">right 1.00 (tensor: 0.69-0.88)</td><td>200 trials per cell</td></tr>
          <tr><td>Same, points shaken by 0.02 rad (1x-3x)</td><td>right 0.36-0.69: the sample decides</td><td>200 trials per cell</td></tr>
        </table>
        <p>@@AG:fields:p-4@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/tensorvol/README.md">tensorvol/README.md</a>. Log: 2026-12-13 12:20. Companions: <a href="transformers.html">Remembering in a travelling wave</a> (volumes and transformers) and <a href="products.html">Paying for a product</a> (a product in time or in the plane).</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="tensors_data.js"></script>
<script>
'use strict';
const $ = id => document.getElementById(id), D = window.TENSORS_DATA;
const cv = $('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx), W = 900, H = 640;
cv.width = 2 * W; cv.height = 2 * H; ctx.scale(2, 2);
const densOf = () => [0.5, 1, 2, 3, 8][+$('dens').value];
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function gauss(r) { return Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r()); }
function harm(th, ks) { const out = []; for (const k of ks) { if (k === 0) out.push(1); else out.push(Math.cos(k * th), Math.sin(k * th)); } return out; }
const range = n => Array.from({ length: n }, (_, i) => i);

// ---------- the multiplier: ring (arms A, C4) or tensor (T, Td), the same forward as tensorvol/product.py
function ringOut(arm, x, th) {
  const p = D.arms[arm].P, hb = range(D.arms[arm].hb + 1), hr = D.arms[arm].hr, S = p.w.length, n = th.length; let y = 0; const hs = [];
  for (let s = 0; s < S; s++) {
    const row = [];
    for (const t of th) {
      let z = 0; for (let k = 0; k < x.length; k++) z += x[k] * (p.w[s][k][0] * Math.cos(t) + p.w[s][k][1] * Math.sin(t));
      const B = harm(t, hb); for (let c = 0; c < B.length; c++) z += B[c] * p.b[s][c];
      const h = Math.tanh(z), R = harm(t, hr); let cc = 0; for (let c = 0; c < R.length; c++) cc += R[c] * p.r[s][c];
      y += h * cc / n; row.push(h);
    }
    hs.push(row);
  }
  return { y, hs };
}
function tensorOut(units, x) {
  let y = 0; const hs = [];
  for (const u of units) { let z = u.b; for (let k = 0; k < x.length; k++) z += u.w[k] * x[k]; const h = Math.tanh(z); hs.push(h); y += u.r * h / units.length; }
  return { y, hs };
}
function tensorUnits(arm, m, r) {
  const p = D.arms[arm].P, n = p.r.length; let idx = range(n), noise = 0;
  if (m < 1) { idx = range(n).sort(() => r() - 0.5).slice(0, Math.max(1, Math.round(m * n))).sort((a, b) => a - b); }
  else if (m > 1) { idx = range(n).flatMap(i => Array(Math.round(m)).fill(i)); noise = 0.05; }
  return idx.map(i => ({ i, w: p.w[i].map(v => v + noise * gauss(r)), b: p.b[i] + noise * gauss(r), r: p.r[i] + noise * gauss(r) }));
}
function ringPoints(m, how, r) {
  const n = Math.max(2, Math.round(16 * m)), ph = r() * 2 * Math.PI;
  return range(n).map(i => how === 'random' ? r() * 2 * Math.PI : ph + 2 * Math.PI * i / n + (how === 'jit' ? 0.08 * gauss(r) : 0));
}

// replay against Python (reference outputs exported with the weights)
(function replay() {
  let worst = 0;
  for (const [arm, A] of Object.entries(D.arms)) {
    A.ref.cases.forEach((c, j) => {
      const y = arm.startsWith('T') ? tensorOut(range(A.P.r.length).map(i => ({ w: A.P.w[i], b: A.P.b[i], r: A.P.r[i] })), c).y : ringOut(arm, c, A.ref.th).y;
      worst = Math.max(worst, Math.abs(y - A.ref.out[j]));
    });
  }
  $('replay').textContent = `Replay against Python: worst difference ${worst.toExponential(1)} over 12 cases.` + (worst < 1e-9 ? '' : ' (MISMATCH)');
})();

let arm = 'C4', place = 'even', drawSeed = 1, draw = null, cloud = [];
function newDraw() {
  const r = rng(1000 + drawSeed), m = densOf();
  draw = arm.startsWith('T') ? tensorUnits(arm, m, r) : ringPoints(m, place, r);
  const r2 = rng(77); cloud = range(160).map(() => [2 * r2() - 1, 2 * r2() - 1]);
}
function prodOut(x) { return arm.startsWith('T') ? tensorOut(draw, x) : ringOut(arm, x, draw); }

// ---------- the chooser: tensorvol/choose.py's field, live
const CH = { WIDTH: 0.15, EXC: 0.15, DT: 0.1, NOISE: 0.02, WE: 2.0, WI: 2.5, STEPS: 400 };
let ch = null, tally = { right: 0, wrong: 0, several: 0, none: 0 };
const ad = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)));
const f = u => Math.tanh(Math.max(u, 0));
function chooseInit(seed, quiet) {
  const r = rng(seed), m = Math.min(densOf(), 3), n = Math.round(64 * m), K = +document.querySelector('#kopt .on').dataset.k;
  const eps = +$('gap').value, jit = place === 'even' ? 0 : place === 'jit' ? 0.02 : null, ph = r() * 2 * Math.PI;
  const th = range(n).map(i => jit === null ? r() * 2 * Math.PI : ph + 2 * Math.PI * i / n + jit * gauss(r));
  const o0 = r() * 2 * Math.PI, opt = range(K).map(k => o0 + 2 * Math.PI * k / K), hi = Math.floor(r() * K);
  const amp = opt.map((_, k) => 1 + (k === hi ? eps : 0));
  const I = th.map(t => opt.reduce((s, o, k) => s + amp[k] * Math.exp(-0.5 * (ad(t, o) / CH.WIDTH) ** 2), 0));
  const glob = document.querySelector('#inh .on').dataset.i === 'G', R = 1.0;
  const exc = th.map(t => th.map((s, j) => ad(t, s) <= CH.EXC ? j : -1).filter(j => j >= 0));
  const inh = glob ? null : th.map(t => th.map((s, j) => ad(t, s) <= R ? j : -1).filter(j => j >= 0));
  const share = glob ? 2 * CH.WIDTH / (2 * Math.PI) : Math.min(1, 2 * CH.WIDTH / (2 * R));
  return { r, n, th, opt, hi, amp, I, exc, inh, share, u: new Float64Array(n), t: 0, quiet };
}
function chooseStep(c) {
  const fu = Array.from(c.u, f), mean = fu.reduce((s, v) => s + v, 0) / c.n, nu = new Float64Array(c.n);
  for (let i = 0; i < c.n; i++) {
    let e = 0; for (const j of c.exc[i]) e += fu[j]; e /= c.exc[i].length;
    let q = mean; if (c.inh) { q = 0; for (const j of c.inh[i]) q += fu[j]; q /= c.inh[i].length; }
    nu[i] = c.u[i] + CH.DT * (-c.u[i] + c.I[i] + CH.WE * e - CH.WI / c.share * q + CH.NOISE * gauss(c.r) / Math.sqrt(CH.DT));
  }
  c.u = nu; c.t++;
}
function chooseScore(c) {
  const fu = Array.from(c.u, f);
  const peak = c.opt.map(o => Math.max(0, ...c.th.map((t, i) => ad(t, o) <= 2 * CH.WIDTH ? fu[i] : 0)));
  const mx = Math.max(...peak); if (mx < 0.2) return 'none';
  const on = peak.map(p => p > 0.5 * mx); if (on.filter(Boolean).length > 1) return 'several';
  return on[c.hi] ? 'right' : 'wrong';
}
let chSeed = 1;
function restart() { ch = chooseInit(5000 + chSeed++); }

// ---------- drawing
function drawAll() {
  P.ground(W, H, 5);
  P.label('Multiply on a ring', 24, 34, { size: 22, bold: true });
  P.label('Choose on a ring', 474, 34, { size: 22, bold: true });
  P.thread([450, 20], [450, 620], { a: .35 });
  const a = +$('a').value, b = +$('b').value, x = [a, b];
  const res = prodOut(x), cx = 225, cy = 210;
  if (arm.startsWith('T')) {
    P.label('16 units, each with its own weights; no place', cx, 70, { size: 14, align: 'center' });
    res.hs.forEach((h, k) => {
      const col = draw[k].i % 8, row = Math.floor(draw[k].i / 8), dup = draw.filter((u, j) => j < k && u.i === draw[k].i).length;
      const px = cx - 140 + col * 40 + dup * 6, py = cy - 40 + row * 70 + dup * 6;
      P.ball(px, py, 5 + 9 * Math.abs(h), { seed: k + 3, n: 5, wash: Pyro.tint(h > 0 ? 'ember' : 'sea', .25 + .45 * Math.abs(h)) });
    });
  } else {
    const S = res.hs.length;
    for (let s = 0; s < S; s++) {
      const rad = 135 - s * 24; P.circle(cx, cy, rad, { w: .8, a: .35, seed: 20 + s });
      draw.forEach((t, i) => { const h = res.hs[s][i]; P.ball(cx + rad * Math.cos(t), cy + rad * Math.sin(t), 2.5 + 6 * Math.abs(h), { seed: i + 30 * s, n: 4, wash: Pyro.tint(h > 0 ? 'ember' : 'sea', .2 + .5 * Math.abs(h)) }); });
    }
    P.arrow(cx, cy, cx + 50 * a, cy + 50 * b, { w: 2 }); P.label('(a, b)', cx + 50 * a + 6, cy + 50 * b - 6, { size: 13 });
  }
  // the plot: the volume's answer against the true product, over 160 fresh pairs
  const px0 = 70, py0 = 590, sz = 220; let se = 0, sv = 0;
  P.thread([px0, py0 - sz / 2], [px0 + sz, py0 - sz / 2], { a: .3, sag: 0 }); P.thread([px0 + sz / 2, py0], [px0 + sz / 2, py0 - sz], { a: .3, sag: 0 });
  P.seg(px0, py0, px0 + sz, py0 - sz, { w: 1, a: .45 });
  for (const q of cloud) {
    const y = prodOut(q).y, tr = q[0] * q[1]; se += (y - tr) ** 2; sv += tr ** 2;
    P.knot(px0 + sz / 2 + tr * sz / 2, py0 - sz / 2 - Math.max(-1.2, Math.min(1.2, y)) * sz / 2, 1.8, .75);
  }
  P.label('true a·b →', px0 + sz - 70, py0 + 18, { size: 12 }); P.label('its answer', px0 - 62, py0 - sz + 10, { size: 12 });
  const rel = Math.sqrt(se / cloud.length) / Math.sqrt(sv / cloud.length);
  P.label(`miss: ${rel.toFixed(2)}`, px0 + sz + 14, py0 - sz + 14, { size: 15, bold: true }); P.label(`of the product's spread`, px0 + sz + 14, py0 - sz + 32, { size: 12 });
  $('prodout').innerHTML = `a·b = <b>${(a * b).toFixed(3)}</b> · it says <b>${res.y.toFixed(3)}</b> · over 160 pairs it misses by ${rel.toFixed(2)} of the spread`;
  // chooser
  const qx = 675, qy = 300, rr = 150;
  if (ch) {
    ch.opt.forEach((o, k) => { const L = 30 + 60 * (ch.amp[k] - 1) * 5; P.seg(qx + (rr + 12) * Math.cos(o), qy + (rr + 12) * Math.sin(o), qx + (rr + 12 + L) * Math.cos(o), qy + (rr + 12 + L) * Math.sin(o), { w: 2.4, a: .8, seed: k }); });
    P.circle(qx, qy, rr, { w: .8, a: .3, seed: 9 });
    ch.th.forEach((t, i) => { const v = f(ch.u[i]); P.ball(qx + rr * Math.cos(t), qy + rr * Math.sin(t), 1.8 + 7 * v, { seed: i, n: 3, wash: v > .1 ? Pyro.tint('ember', .2 + .5 * v) : undefined }); });
    P.label(`tick ${ch.t}`, qx, qy + 4, { size: 15, align: 'center' });
    P.label('outer strokes: the options; the longest is the taller', 474, 600, { size: 12 });
    const s = ch.t >= CH.STEPS ? chooseScore(ch) : null;
    const word = { right: 'one bump on, the taller', wrong: 'one bump on, but not the taller', several: 'more than one still on', none: 'nothing on' };
    const tot = tally.right + tally.wrong + tally.several + tally.none;
    $('chooseout').innerHTML = (s ? `Settled: <b>${word[s]}</b>.` : 'Settling…') + (tot ? ` Quiet runs: right ${tally.right}, wrong ${tally.wrong}, several ${tally.several} of ${tot}.` : '');
  }
}

// ---------- controls
const seg = (id, fn) => $(id).querySelectorAll('button').forEach(bt => bt.onclick = () => { $(id).querySelectorAll('button').forEach(x => x.classList.remove('on')); bt.classList.add('on'); fn(bt); });
seg('arm', bt => { arm = bt.dataset.arm; newDraw(); drawAll(); });
seg('place', bt => { place = bt.dataset.p; newDraw(); restart(); drawAll(); });
seg('inh', () => { restart(); tally = { right: 0, wrong: 0, several: 0, none: 0 }; });
seg('kopt', () => { restart(); tally = { right: 0, wrong: 0, several: 0, none: 0 }; });
$('a').oninput = $('b').oninput = drawAll;
$('dens').oninput = () => { $('densv').textContent = ['½x', '1x', '2x', '3x', '8x'][+$('dens').value]; newDraw(); restart(); drawAll(); };
$('gap').oninput = () => { $('gapv').textContent = Math.round(100 * $('gap').value) + '%'; restart(); tally = { right: 0, wrong: 0, several: 0, none: 0 }; };
$('redraw').onclick = () => { drawSeed++; newDraw(); drawAll(); };
$('restart').onclick = restart;
$('fifty').onclick = () => { for (let k = 0; k < 50; k++) { const c = chooseInit(90000 + chSeed++); for (let t = 0; t < CH.STEPS; t++) chooseStep(c); tally[chooseScore(c)]++; } drawAll(); };
newDraw(); restart(); drawAll();
setInterval(() => { if (ch && ch.t < CH.STEPS) { for (let k = 0; k < 4; k++) if (ch.t < CH.STEPS) chooseStep(ch); drawAll(); } }, 60);
</script>
</body>
</html>
