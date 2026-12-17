<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.tv-out{font:600 15px/1.5 system-ui,sans-serif;margin:.4em 0}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="560" aria-label="A strip of 32 small rings, newest top left, oldest bottom right. Each ring carries one past token as an arrow; the ring that matches the current token is washed dark, and the answer is drawn in the large ring."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label for="dens">@@AG:fields:label@@</label><input id="dens" type="range" min="0" max="3" step="1" value="@@AG:initial:dens@@"><span id="densv">½x</span></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="place"><button class="cc-btn on" type="button" data-p="even">@@AG:fields:button@@</button><button class="cc-btn" type="button" data-p="jit">@@AG:fields:button-2@@</button><button class="cc-btn" type="button" data-p="random">@@AG:fields:button-3@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <span class="cc-seg" id="width"><button class="cc-btn on" type="button" data-w="0.3">@@AG:fields:button-4@@</button><button class="cc-btn" type="button" data-w="0.6">@@AG:fields:button-5@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="alpha"><button class="cc-btn" type="button" data-a="4">@@AG:fields:button-6@@</button><button class="cc-btn" type="button" data-a="8">@@AG:fields:button-7@@</button><button class="cc-btn on" type="button" data-a="16">@@AG:fields:button-8@@</button></span></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="play">@@AG:fields:button-9@@</button><button class="cc-btn" type="button" id="many">@@AG:fields:button-10@@</button><button class="cc-btn" type="button" id="redraw">@@AG:fields:button-11@@</button></div>
        <p class="tv-out" id="out"></p>
        <p id="replay"></p>
      </div>
      <p><b>Try first:</b> leave it at ½x, even points, narrow links, 16 tokens and run 200. It mostly fails. Switch to <i>wide</i> links: it recalls them all. At half density the narrow link is finer than the gaps between points, so each hop turns the arrows a little, and 16 tokens sit only 22° apart.</p>
      <p>@@AG:fields:p-3@@ <i>scattered</i>. Wide links don't save scattered points: the blur averages over clumps and turns into a bias. At 3x even narrow links are fine.</p>
      <div class="cc-note"><b>Honest note.</b> A hand-built strip (no school): local, density-averaged links move each token one slice per tick, and the last step, a strip-wide mean weighted by how well each slice matches the current token, is attention written as a mean. The matching is a product of two arrows, which by the tensor study needs a twist, so it is given here, not learned. 500 sequences, 3 strip draws per setting (<code>tensorvol/induction.py</code>).</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p><b>Attention is already a mean.</b> Each token takes the average of all tokens' values, weighted by how well they match. Copy every token three times and nothing changes (measured: 1.00 recall either way). A volume's link is the same kind of mean, weighted by distance instead of by content.</p>
        <p><b>So a volume is a transformer with a distance mask</b>, and a transformer becomes a volume with three extras: a summary that reaches everything (a ring-wide mean), a product at each point (a twist; rotary position codes in transformers are exactly such twists), and a normaliser.</p>
        <p><b>Position:</b> a transformer has none until it is given a code. A volume's position is its place, and a travelling signal turns time into place. Its memory is as long as the strip, and grows by growing the strip.</p>
        <table class="cc-claims"><tr><th>Setting</th><th>Recall, 16 tokens</th><th>Runs</th></tr>
          <tr><td>Transformer on exact tokens (and every token copied 3×)</td><td class="ok">1.00 (1.00)</td><td>500 sequences</td></tr>
          <tr><td>Strip, even points, 1x to 3x</td><td class="ok">1.00</td><td>3 draws × 500</td></tr>
          <tr><td>Strip, even points, ½x, narrow links</td><td class="fail">0.12 (0.08-0.53)</td><td>3 draws × 500</td></tr>
          <tr><td>Same, wide links</td><td class="ok">1.00</td><td>3 draws × 500</td></tr>
          <tr><td>Strip, shaken points, ½x (narrow / wide)</td><td>0.38 / 0.77</td><td>3 draws × 500</td></tr>
          <tr><td>Strip, scattered points, 3x (narrow / wide)</td><td class="fail">0.46 / 0.19</td><td>3 draws × 500</td></tr>
          <tr><td>4 tokens, narrow links, every setting except scattered ½x</td><td class="ok">0.78-1.00</td><td>3 draws × 500</td></tr>
        </table>
        <p>@@AG:fields:p-4@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/tensorvol/README.md#transformers">tensorvol/README.md</a>. Companion page: <a href="tensors.html">Can a volume do what a tensor does?</a></p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="transformers_data.js"></script>
<script>
'use strict';
const $ = id => document.getElementById(id), D = window.INDUCTION_DATA, S = D.S, BETA = D.beta;
const cv = $('stage'), ctx = cv.getContext('2d'), P = Pyro.kit(ctx), W = 900, H = 560;
cv.width = 2 * W; cv.height = 2 * H; ctx.scale(2, 2);
function rng(seed) { let s = seed >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const gauss = r => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());
const wrap = d => Math.atan2(Math.sin(d), Math.cos(d));

// the same strip as tensorvol/induction.py: maps M_s (2x2) from a token arrow at slice 0 to the arrow read at slice s
function ringDraw(n, how, r) {
  const ph = r() * 2 * Math.PI;
  return Array.from({ length: n }, (_, i) => how === 'random' ? r() * 2 * Math.PI : ph + 2 * Math.PI * i / n + (how === 'jit' ? 0.08 * gauss(r) : 0));
}
function maps(rings, width) {
  const cut = 4 * width, n = rings[0].length, Ms = [];
  let Hm = rings[0].map(p => [Math.cos(p), Math.sin(p)]);
  rings.forEach((rs, s) => {
    if (s > 0) {
      const prev = rings[s - 1];
      Hm = rs.map(pi => {
        let a = 0, b = 0, den = 0;
        prev.forEach((pj, j) => { const d = wrap(pi - pj); if (Math.abs(d) <= cut) { const k = Math.exp(-0.5 * (d / width) ** 2); a += k * Hm[j][0]; b += k * Hm[j][1]; den += k; } });
        return den ? [a / den, b / den] : [a, b];
      });
    }
    const M = [[0, 0], [0, 0]];
    rs.forEach((p, j) => { const c = Math.cos(p) * 2 / n, si = Math.sin(p) * 2 / n; M[0][0] += c * Hm[j][0]; M[0][1] += c * Hm[j][1]; M[1][0] += si * Hm[j][0]; M[1][1] += si * Hm[j][1]; });
    Ms.push(M);
  });
  return Ms;
}
function readAll(Ms, toks, A) {
  return toks.map((t, s) => { const u = [Math.cos(2 * Math.PI * t / A), Math.sin(2 * Math.PI * t / A)], M = Ms[s];
    const v = [M[0][0] * u[0] + M[0][1] * u[1], M[1][0] * u[0] + M[1][1] * u[1]], l = Math.hypot(v[0], v[1]) + 1e-12; return [v[0] / l, v[1] / l]; });
}
function recall(Ms, toks, A) {
  const R = readAll(Ms, toks, A), q = R[0]; let ox = 0, oy = 0, sw = 0; const w = [];
  for (let s = 1; s < S; s++) { const ws = Math.exp(BETA * (q[0] * R[s][0] + q[1] * R[s][1] - 1)); w.push(ws); ox += ws * R[s - 1][0]; oy += ws * R[s - 1][1]; sw += ws; }
  const ang = Math.atan2(oy / sw, ox / sw); return { answer: ((Math.round(ang / (2 * Math.PI / A)) % A) + A) % A, R, w: w.map(x => x / sw), out: [ox / sw, oy / sw] };
}
function trial(A, r) {
  const toks = Array.from({ length: S }, () => Math.floor(r() * A)), lag = 2 + Math.floor(r() * (S - 2)), x = toks[lag]; toks[0] = x;
  for (let s = 1; s < S; s++) if (s !== lag && toks[s] === x) toks[s] = (x + 1 + Math.floor(r() * (A - 1))) % A;
  return { toks, lag, target: toks[lag - 1] };
}

// replay against Python (three exported strips at ½x, 16 tokens, 20 sequences each)
(function () {
  let agree = 0, total = 0;
  for (const c of D.cases) { const Ms = maps(c.rings, c.width); c.toks.forEach((t, i) => { total++; if (recall(Ms, t, 16).answer === c.answer[i]) agree++; }); }
  $('replay').textContent = `Replay against Python: ${agree} of ${total} answers agree.`;
})();

const st = { m: 0.5, how: 'even', width: 0.3, A: 16, strip: 1, seq: 1, Ms: null, rings: null, cur: null, tick: S, tally: [0, 0] };
function newStrip() { const r = rng(900 + st.strip), n = Math.max(2, Math.round(16 * st.m)); st.rings = Array.from({ length: S }, () => ringDraw(n, st.how, r)); st.Ms = maps(st.rings, st.width); }
function play() { st.cur = trial(st.A, rng(31 + st.seq++)); st.tick = 0; }
function many() { const r = rng(5000 + st.seq++); let ok = 0; for (let k = 0; k < 200; k++) { const t = trial(st.A, r); if (recall(st.Ms, t.toks, st.A).answer === t.target) ok++; } st.tally = [ok, 200]; draw(); }

function draw() {
  P.ground(W, H, 11);
  P.label('the strip: newest top left, older to the right and down', 24, 30, { size: 15, bold: true });
  const c = st.cur, shown = c ? Math.min(st.tick, S) : 0;
  const res = c ? recall(st.Ms, c.toks, st.A) : null;
  for (let s = 0; s < S; s++) {
    const col = s % 8, row = Math.floor(s / 8), x = 60 + col * 82, y = 85 + row * 118, rr = 28;
    // the strip's thread
    if (s < S - 1) { const nc = (s + 1) % 8, nr = Math.floor((s + 1) / 8); P.thread([x + rr, y], nc ? [60 + nc * 82 - rr, 85 + nr * 118] : [60 - rr, 85 + nr * 118], { a: .25 }); }
    const w = res && s >= 1 && st.tick >= S ? res.w[s - 1] : 0;
    if (w > 0.02) P.wash(g => g.arc(x, y, rr + 6, 0, 7), 'ember', Math.min(.6, .15 + w));
    P.circle(x, y, rr, { w: .8, a: .35, seed: s });
    st.rings[s].forEach((p, j) => P.knot(x + rr * Math.cos(p), y + rr * Math.sin(p), 1.8, .7));
    // while tokens enter, slice s holds the token that will end at slice s + (S - tick): the wave moves one slice per tick
    const src = s + S - shown;
    if (c && src < S) {
      const v = readAll([st.Ms[s]], [c.toks[src]], st.A)[0]; P.arrow(x, y, x + (rr - 6) * v[0], y + (rr - 6) * v[1], { w: 1.6 });
      if (s === 0) P.label('now', x, y + rr + 16, { size: 12, align: 'center' });
    }
    P.label(String(s), x + rr - 2, y - rr + 2, { size: 10 });
  }
  // the answer
  const ax = 790, ay = 300, ar = 70;
  P.circle(ax, ay, ar, { w: 1.2, a: .6, seed: 77 });
  for (let a = 0; a < st.A; a++) { const t = 2 * Math.PI * a / st.A; P.seg(ax + (ar - 5) * Math.cos(t), ay + (ar - 5) * Math.sin(t), ax + (ar + 5) * Math.cos(t), ay + (ar + 5) * Math.sin(t), { w: 1, a: .6 }); }
  P.label('answer', ax, ay - ar - 14, { size: 15, bold: true, align: 'center' });
  if (c && st.tick >= S) {
    const t = 2 * Math.PI * c.target / st.A; P.seg(ax, ay, ax + (ar + 14) * Math.cos(t), ay + (ar + 14) * Math.sin(t), { w: 1, a: .35 });
    const o = res.out, l = Math.hypot(o[0], o[1]) || 1; P.arrow(ax, ay, ax + (ar - 8) * o[0] / l, ay + (ar - 8) * o[1] / l, { w: 2.6 });
    P.label(res.answer === c.target ? 'right' : 'wrong', ax, ay + ar + 26, { size: 16, bold: true, align: 'center' });
    P.label(`the token came back from ${c.lag} ticks ago`, ax, ay + ar + 46, { size: 12, align: 'center' });
  }
  P.label('faint line: the true next token', 700, 520, { size: 12 });
  $('out').textContent = (st.tally[1] ? `Last 200 sequences: ${st.tally[0]} recalled.` : '') + (c && st.tick < S ? ' Tokens entering…' : '');
}

const seg = (id, fn) => $(id).querySelectorAll('button').forEach(bt => bt.onclick = () => { $(id).querySelectorAll('button').forEach(x => x.classList.remove('on')); bt.classList.add('on'); fn(bt); });
seg('place', bt => { st.how = bt.dataset.p; newStrip(); st.tally = [0, 0]; draw(); });
seg('width', bt => { st.width = +bt.dataset.w; newStrip(); st.tally = [0, 0]; draw(); });
seg('alpha', bt => { st.A = +bt.dataset.a; st.cur = null; st.tally = [0, 0]; draw(); });
$('dens').oninput = () => { st.m = [0.5, 1, 2, 3][+$('dens').value]; $('densv').textContent = ['½x', '1x', '2x', '3x'][+$('dens').value]; newStrip(); st.tally = [0, 0]; draw(); };
$('play').onclick = () => { play(); draw(); };
$('many').onclick = many;
$('redraw').onclick = () => { st.strip++; newStrip(); st.tally = [0, 0]; draw(); };
newStrip(); play(); st.tick = S; draw();
setInterval(() => { if (st.cur && st.tick < S) { st.tick++; draw(); } }, 90);
</script>
</body>
</html>
