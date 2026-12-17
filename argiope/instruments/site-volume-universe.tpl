<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.uv-read{font-variant-numeric:tabular-nums}
.uv-read b{font-size:1.15em}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="700" aria-label="Rows of events growing downward from a ring; each row is one generation"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label for="n">@@AG:fields:label@@</label><input id="n" type="range" min="3" max="16" step="1" value="@@AG:initial:n@@"> <b id="nv">8</b></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="law">
            <button class="cc-btn on" type="button" data-law="none">@@AG:fields:button@@</button>
            <button class="cc-btn" type="button" data-law="differ">@@AG:fields:button-2@@</button>
            <button class="cc-btn" type="button" data-law="novel">@@AG:fields:button-3@@</button></span></div>
        <div class="cc-row" id="hrow"><label for="h">@@AG:fields:label-3@@</label><input id="h" type="range" min="1" max="40" step="1" value="@@AG:initial:h@@"> <b id="hv">all its past</b></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="play">@@AG:fields:button-4@@</button><button class="cc-btn" type="button" id="rand">@@AG:fields:button-5@@</button></div>
      </div>
      <p class="uv-read" id="read"></p>
      <p>@@AG:fields:p-3@@ <i>must be new</i> and slide the memory down.</p>
      <div class="cc-note"><b>Honest note.</b> Every number here is exact: we try all 2<sup>N</sup> first rows, so there are no seeds.
        Locality, the meeting rule and the XOR are supplied by us; what is recovered is how much history survives.
        The page replays <code>volumes/distinction_universe.py</code> (88 of 88 cases agree, <code>volumes/check_distinction_universe.py</code>).</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-4@@<sup>v</sup> events keeps 2<sup>N − 2<sup>v</sup></sup>
          distinguishable histories for ever. Only rings of 4, 8 and 16 forget everything. This part is a rediscovery: Martin, Odlyzko and Wolfram worked it out for such rules in 1984. Every ring forgets one thing at once:
          the absolute values. It keeps the differences.</p>
        <p><i>Must make a difference</i>: an event is born only if its value could differ between histories. Nothing changes while there is
          history left; when the last bit goes, the universe stops. It lives exactly as long as it remembers.</p>
        <p><i>Must be new</i>: an event is born only if no event in its own past, within its memory, already carried the same distinction.
          With a perfect memory every closed ring dies, because there are only so many distinctions. With a short memory, odd rings live
          for ever, repeating a pattern they cannot see whole: ring 7 lives for any memory under 7 generations, ring 13 under 63.
          A persistent pattern here needs forgetting. That horizon is supplied by us, not grown.</p>
        <p><i>Every first row at once</i> (owner&rsquo;s question): run all 2<sup>N</sup> first rows as parallel branches. Where branches reach the same row they merge, which is the forgetting. If a branch with an odd number of 1s counts minus, the merges add up while they pair even with even, and the whole multiverse cancels to nothing at the very step the ring would have reached its permanent memory: the first exchange for odd rings (12 of 12 rings, 3 to 14). One sign convention; with all plus, nothing cancels.</p>
        <p><i>Patterns between worlds</i> (reversible ring, all 16 rules of two bits): in the 8 affine rules every pair of worlds differs by one fixed pattern, which travels at one cell per step and echoes. Under AND and its two cousins a change stays where it was made (mean reach under one cell for 64 steps): lone excitations are small clocks. Under OR and the other four, changes spread at about half the speed of light until every world tells its own story. Rings 4 to 9 and 16, every world.</p>
        <p><i>Does staying local need quiet?</i> Yes, and the quiet must hold in the past as well as the present. AND keeps a change within a cell only if the previous row is empty; start it from a full previous row and it becomes its own mirror image (NOR) and spreads over the whole ring. The same test on real shelf boards: near rest every context shares one difference (relay 0.05), a busy background makes each context its own (0.55), and no board ever flips the sign of a difference, which is why the shelf has no product.</p>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Cases</th></tr>
          <tr><td>History kept for ever = 2<sup>N − 2<sup>v</sup></sup></td><td class="ok">14 of 14 rings</td><td>N = 3 to 16, all starts</td></tr>
          <tr><td>Eight events, two contacts each: dies when history dies</td><td class="ok">60 of 60 worlds</td><td>depth 8 (one ring) or 4 (two rings)</td></tr>
          <tr><td>Eight events, three contacts each: loses only the absolute values</td><td class="ok">768 of 843</td><td>72 two-coloured worlds and 3 split worlds lose one bit more; depth 4 to 5</td></tr>
          <tr><td>Must be new, perfect memory: a closed ring survives</td><td class="fail">0 of 11 rings</td><td>N = 3 to 13</td></tr>
          <tr><td>Signed parallel branches cancel at depth 2<sup>v</sup></td><td class="ok">12 of 12 rings</td><td>N = 3 to 14, one sign convention</td></tr>
          <tr><td>Between worlds: 8 affine rules share one difference</td><td class="ok">8 of 8</td><td>rings 4 to 9</td></tr>
          <tr><td>AND stays local only with a quiet past (full past: spreads like NOR)</td><td class="ok">ring 32</td><td>4,000 sampled worlds per case</td></tr>
          <tr><td>Shelf boards: no sign-flipping meeting</td><td class="ok">4 of 4 boards</td><td>120 contexts, align ≥ 0.92</td></tr>
          <tr><td>Must be new, three contacts: dies</td><td>unresolved</td><td>840 of 843 still growing at 100,000 events</td></tr></table>
        <p>@@AG:fields:p-5@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1601-distinction-gated-universe-forgetting-is.md">results</a>,
          <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1545-prediction-for-the-distinction-gated-causal.md">predictions</a>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="universe-core.js"></script>
<script>
(function () {
  'use strict';
  const cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g);
  const W = cv.width, Hh = cv.height, LEFT = 40, RIGHT = 160, TOP = 46, ROWS = 26;
  const $ = id => document.getElementById(id);
  let n = 8, law = 'none', horizon = null, start = 0b10110010, shown = 1, playing = true, last = 0, uni = null;

  function rebuild() { uni = Universe.grow(n, law, horizon, ROWS - 1); shown = Math.min(shown, uni.layers.length); }
  const parity = m => { let p = 0; while (m) { p ^= m & 1; m >>= 1; } return p; };
  const colX = (i, d) => LEFT + (((i + d / 2) % n) + 0.5) * (W - LEFT - RIGHT) / n;
  const rowY = d => TOP + d * (Hh - TOP - 20) / ROWS;

  function draw() {
    P.ground(W, Hh);
    const cw = (W - LEFT - RIGHT) / n, r = Math.max(4, Math.min(11, cw * 0.28));
    P.label('first row (click to flip)', LEFT, 24, { size: 14 });
    P.label('history kept', W - RIGHT + 18, 24, { size: 14 });
    const L = uni.layers;
    for (let d = 1; d < shown; d++) {            // threads to the two parents
      for (let i = 0; i < n; i++) {
        if (L[d][i] === null) continue;
        const x = colX(i, d), y = rowY(d);
        for (const j of [i, (i + 1) % n]) {
          let px = colX(j, d - 1);
          if (Math.abs(px - x) > cw) px = x + (px < x ? cw / 2 : -cw / 2);   // wrap round the ring: half thread
          P.seg(x, y, px, rowY(d - 1), { w: 0.7, a: 0.35, seed: d * 31 + i * 7 + j });
        }
      }
    }
    for (let d = 0; d < shown; d++) {
      for (let i = 0; i < n; i++) {
        const m = L[d][i]; if (m === null) continue;
        const x = colX(i, d), y = rowY(d), v = parity(m & start);
        if (v) P.ball(x, y, r, { seed: d * 17 + i, wash: Pyro.tint('ember', 0.45) }); else P.circle(x, y, r * 0.8, { seed: d * 17 + i, a: 0.7 });
      }
      // history bits as burnt ticks out of n
      const k = uni.bits[d], bx = W - RIGHT + 18, y = rowY(d), tw = Math.min(7, (RIGHT - 40) / n);
      for (let t = 0; t < n; t++) {
        if (t < k) P.seg(bx + t * tw, y - 6, bx + t * tw, y + 6, { w: 1.6, a: 0.9, seed: t + d * 3 });
        else P.knot(bx + t * tw, y, 0.9, 0.35);
      }
      P.label(String(k), bx + n * tw + 6, y + 5, { size: 13 });
    }
    if (shown >= uni.layers.length && !uni.alive) {
      const y = rowY(shown) ;
      if (y < Hh - 10) P.label('the universe stops here', W / 2 - 80, y, { size: 16 });
    }
    const kept = uni.bits[Math.min(shown, uni.bits.length) - 1];
    const lawWord = { none: 'every meeting makes an event', differ: 'an event must be able to differ', novel: 'an event must be new to its past' }[law];
    $('read').innerHTML = `Ring of <b>${n}</b>, ${lawWord}. Row ${shown - 1}: the universe can tell apart <b>${2 ** kept}</b> of the ${2 ** n} first rows (${kept} bits).` +
      (shown >= uni.layers.length ? (uni.alive ? ' It is still going.' : ` It stopped after ${uni.layers.length - 1} generations.`) : '');
  }

  function tick(t) {
    if (playing && t - last > 380 && shown < uni.layers.length) { shown++; last = t; draw(); }
    requestAnimationFrame(tick);
  }
  function restart() { rebuild(); shown = 1; draw(); }

  $('n').addEventListener('input', e => { n = +e.target.value; $('nv').textContent = n; start &= (1 << n) - 1; if (!start) start = 1; restart(); });
  $('law').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    law = b.dataset.law; for (const x of $('law').children) x.classList.toggle('on', x === b);
    $('hrow').style.opacity = law === 'novel' ? 1 : 0.45; restart();
  });
  $('h').addEventListener('input', e => { const v = +e.target.value; horizon = v >= 40 ? null : v; $('hv').textContent = horizon == null ? 'all its past' : v + ' generations'; restart(); });
  $('play').addEventListener('click', () => { playing = !playing; $('play').textContent = playing ? 'Pause' : 'Play'; });
  $('rand').addEventListener('click', () => { start = 1 + Math.floor(Math.random() * ((1 << n) - 1)); draw(); });
  cv.addEventListener('click', e => {
    const b = cv.getBoundingClientRect(), x = (e.clientX - b.left) * W / b.width, y = (e.clientY - b.top) * Hh / b.height;
    if (Math.abs(y - rowY(0)) > 18) return;
    const i = Math.floor((x - LEFT) / ((W - LEFT - RIGHT) / n)); if (i < 0 || i >= n) return;
    start ^= 1 << i; draw();
  });
  $('hrow').style.opacity = 0.45;
  restart(); requestAnimationFrame(tick);
})();
</script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
