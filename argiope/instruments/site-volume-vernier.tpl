<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.vn-read{font-variant-numeric:tabular-nums;color:var(--mute);font-size:15px;min-height:3em}
.vn-read b{color:var(--ink)}
#beat{width:4.5em}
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
    <div class="cc-stage"><canvas id="stage" width="900" height="600" aria-label="Left: two rings of points, sparks travelling round them, and a thread where two points line up. Right: the same world drawn with time running down: sparks, the door and each meeting."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label><span class="cc-seg" id="pairs"></span></div>
        <div class="cc-row"><label for="beat">@@AG:fields:label-2@@</label><input id="beat" type="number" min="1" value="@@AG:initial:beat@@"> <span id="beatmax"></span></div>
        <div class="cc-row"><label for="kick">@@AG:fields:label-3@@</label><input id="kick" type="range" min="0" max="29" step="1" value="@@AG:initial:kick@@"><span id="kickv"></span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label><span class="cc-seg" id="mover">
          <button class="cc-btn on" type="button" data-v="events">@@AG:fields:button@@</button><button class="cc-btn" type="button" data-v="clock">@@AG:fields:button-2@@</button><button class="cc-btn" type="button" data-v="still">@@AG:fields:button-3@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-5@@</label><span class="cc-seg" id="world">
          <button class="cc-btn on" type="button" data-v="1">@@AG:fields:button-4@@</button><button class="cc-btn" type="button" data-v="2">@@AG:fields:button-5@@</button></span></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="ride">@@AG:fields:button-6@@</button>
          <button class="cc-btn" type="button" id="scr" aria-pressed="false">@@AG:fields:button-7@@</button></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="pause">@@AG:fields:button-8@@</button><button class="cc-btn" type="button" id="stepb">@@AG:fields:button-9@@</button>
          <button class="cc-btn" type="button" id="reset">@@AG:fields:button-10@@</button>
          <span class="cc-seg" id="speed"><button class="cc-btn" type="button" data-v="520">@@AG:fields:button-11@@</button><button class="cc-btn on" type="button" data-v="230">@@AG:fields:button-12@@</button><button class="cc-btn" type="button" data-v="70">@@AG:fields:button-13@@</button></span></div>
      </div>
      <p class="vn-read" id="read"></p>
      <p>@@AG:fields:p-3@@ <b>Ride the door</b>: the door now travels with the sparks. Then let a clock slip the rings instead, or scramble which slip opens which door, and watch the beat fall apart. Click any point to add or remove a spark.</p>
      <div class="cc-note"><b>Honest note.</b> The rings, the one-step travel, the door rule and the slip per meeting are all supplied by hand. What follows from them was checked on every start of 45 ring pairs. A plain counter that restarts when it fires makes the same flashes, so the beat alone proves nothing about geometry. <span id="replay"></span></div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-4@@</p>
        <p>@@AG:fields:p-5@@</p>
        <p>@@AG:fields:p-6@@ <a href="genome.html">pulse genome</a> could ask for a beat: not as a count of cells but as two ring sizes and where a spark comes back in.</p>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Rests on</th></tr>
          <tr><td>One door at every slip</td><td class="ok">always</td><td>45 ring pairs, every slip</td></tr>
          <tr><td>Beat = slip ÷ (q − p), counted round p×q</td><td class="ok">2,648 of 2,648 slips</td><td>every start of 45 pairs up to 12 and 13 points</td></tr>
          <tr><td>The sparks find the door from any start</td><td class="ok">every start</td><td>same census; a clock-driven slip fires from 61% of starts on average and keeps the asked beat for 1 slip per pair</td></tr>
          <tr><td>Scrambled door map keeps one steady beat</td><td class="fail">only with no slip at all</td><td>one shuffle per slip, 45 pairs</td></tr>
          <tr><td>Built in the compiler's own engine</td><td class="ok">420 of 420 beats</td><td>9 ring pairs, 4 periods each, exact replay</td></tr>
          <tr><td>Changing the beat while running keeps one spark per ring</td><td class="ok">82,272 of 82,272</td><td>every old beat, new beat and moment, 4 pairs (model, not engine)</td></tr>
          <tr><td>Finding the beat costs memory</td><td>log2(p×q ÷ beat) bits forgotten</td><td>counted exactly, 45 pairs</td></tr>
          <tr><td>Jittered points (5 and 6)</td><td class="fail">ride lost in 3 of 5 placements at a jitter of 0.2 fine steps</td><td>5 placements; a lead</td></tr>
        </table>
        <p>@@AG:fields:p-7@@</p>
        <p>@@AG:fields:p-8@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/vernier/README.md">vernier/README.md</a>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="vernier.js"></script>
<script src="vernier_data.js"></script>
<script>
const cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g), W = 900, H = 600;
const PAIRS = [[3, 4], [4, 5], [5, 6], [5, 7], [7, 8]];
let p = 5, q = 6, world = 1, mover = 'events', scramble = null, w, hist = [], gaps = [], lastEv = null, paused = false, period = 230, shown = 0, events = 0;
const $ = id => document.getElementById(id);

function fresh(keep) {
  const n = p * q, k = +$('kick').value % n;
  const A = keep ? w.A : Array.from({ length: p }, (_, i) => +(i === p - 1)), B = keep ? w.B : Array.from({ length: q }, (_, j) => +(world === 1 && j === q - 1));
  const s = keep ? w.s % n : 0, t = keep ? w.t : 0;
  w = Vernier.make(p, q, k, { A, B, s, world, mover, scramble }); w.t = t;
  if (!keep) { hist = []; gaps = []; lastEv = null; events = 0; shown = w.s; }
}
function setPair(a, b) {
  p = a; q = b; const n = p * q;
  $('kick').max = n - 1; $('beat').max = n; $('beatmax').textContent = `ticks (1 to ${n})`;
  if (+$('beat').value > n) $('beat').value = n;
  scramble = $('scr').getAttribute('aria-pressed') === 'true' ? shuffle(n) : null;
  $('kick').value = Vernier.kickFor(p, q, +$('beat').value); fresh(false); label();
}
function clearGaps() { gaps = []; lastEv = null; }
function shuffle(n) { const a = Array.from({ length: n }, (_, i) => i); let x = 7; for (let i = n - 1; i > 0; i--) { x = (x * 1103515245 + 12345) % 2147483648; const j = x % (i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; }
function label() {
  const k = +$('kick').value, n = p * q;
  $('kickv').textContent = ` ${k} of ${n} fine steps` + (world === 1 ? ` → beat ${Vernier.beatOf(p, q, k)}` : '');
}
function tick() {
  const r = Vernier.step(w);
  hist.push({ A: w.A.slice(), B: w.B.slice(), s: r.at.s, i: r.at.i, j: r.at.j, ev: r.ev }); if (hist.length > 44) hist.shift();
  if (r.ev) { events++; if (lastEv !== null) { gaps.push(w.t - lastEv); if (gaps.length > 8) gaps.shift(); } lastEv = w.t; }
  const n = p * q, d = Vernier.beatOf(p, q, w.k);
  $('read').innerHTML = `tick <b>${w.t}</b> · meetings <b>${events}</b> · last gaps <b>${gaps.join(' ') || '–'}</b>` +
    (world === 1 && mover === 'events' && !scramble ? `<br>asked beat <b>${d}</b> · of ${(2 * Math.log2(n)).toFixed(1)} bits of start, <b>${Math.log2(n / d).toFixed(1)}</b> are forgotten once the beat is found` : '');
}
// geometry on the board
const C = [232, 300], RA = 128, RB = 176;
const angA = i => (i * q / (p * q)) * 2 * Math.PI - Math.PI / 2, angB = (j, s) => ((j * p + s) / (p * q)) * 2 * Math.PI - Math.PI / 2;
const at = (r, a) => [C[0] + r * Math.cos(a), C[1] + r * Math.sin(a)];
function draw() {
  const n = p * q;
  let d = ((w.s - shown) % n + n) % n; if (d > n / 2) d -= n; shown += d * 0.25; if (Math.abs(d) < 0.02) shown = w.s;
  P.ground(W, H, 3);
  P.circle(C[0], C[1], RA, { a: 0.35, w: 1 }); P.circle(C[0], C[1], RB, { a: 0.35, w: 1 });
  const last = hist[hist.length - 1];
  // the door: the pair of points that line up now
  const ci = w.cm.ia[w.s], cj = w.cm.jb[w.s], pa = at(RA, angA(ci)), pb = at(RB, angB(cj, shown));
  P.smudge((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2, 26, 26, { col: Pyro.tint('ember', last && last.ev ? 0.5 : 0.18) });
  P.thread(pa, pb, { a: 0.9, w: 1.6, sag: 0 });
  for (let i = 0; i < p; i++) { const [x, y] = at(RA, angA(i)); P.ball(x, y, w.A[i] ? 10 : 6, { wash: w.A[i] ? Pyro.tint('moss', 0.75) : null }); }
  for (let j = 0; j < q; j++) { const [x, y] = at(RB, angB(j, shown)); P.ball(x, y, w.B[j] ? 10 : 6, { wash: w.B[j] ? Pyro.tint('sea', 0.75) : null }); }
  P.label(`inner ring · ${p} points`, C[0], C[1] - 8, { size: 15, align: 'center' });
  P.label(`outer ring · ${q} points`, C[0], C[1] + 14, { size: 15, align: 'center' });
  P.label('the door: the one pair that lines up', C[0], 566, { size: 14, align: 'center', a: 0.7 });
  // space and time: the circle unrolled, time running down
  const X0 = 480, X1 = 872, Y0 = 62, ROW = 11.6;
  P.plate(X0 - 14, 30, X1 - X0 + 28, 548);
  P.label('once round the circle →', (X0 + X1) / 2, 50, { size: 14, align: 'center', a: 0.75 });
  P.label('time ↓', X0 - 2, 572, { size: 13, a: 0.7 });
  const xs = u => X0 + ((u % n + n) % n) / n * (X1 - X0);
  hist.forEach((h, r) => {
    const y = Y0 + r * ROW, fade = 0.25 + 0.75 * (r + 1) / hist.length;
    for (let i = 0; i < p; i++) if (h.A[i]) { g.fillStyle = Pyro.tint('moss', fade); g.beginPath(); g.arc(xs(i * q), y, 3.6, 0, 7); g.fill(); }
    for (let j = 0; j < q; j++) if (h.B[j]) { g.fillStyle = Pyro.tint('sea', fade); g.beginPath(); g.arc(xs(j * p + h.s), y, 3.6, 0, 7); g.fill(); }
    g.strokeStyle = Pyro.ink(0.55 * fade); g.lineWidth = 1.1; g.beginPath(); g.arc(xs(h.i * q), y, 5.6, 0, 7); g.stroke();
    if (h.ev) { P.knot(xs(h.i * q), y, 3.2, 0.95); P.seg(X0 - 8, y, X0 - 2, y, { a: 0.8, w: 1.4 }); }
  });
  requestAnimationFrame(draw);
}
// controls
PAIRS.forEach(([a, b]) => { const bt = document.createElement('button'); bt.className = 'cc-btn' + (a === 5 && b === 6 ? ' on' : ''); bt.type = 'button'; bt.textContent = `${a} and ${b}`;
  bt.onclick = () => { [...$('pairs').children].forEach(x => x.classList.remove('on')); bt.classList.add('on'); setPair(a, b); }; $('pairs').appendChild(bt); });
function seg(id, fn) { $(id).querySelectorAll('button').forEach(bt => bt.onclick = () => { $(id).querySelectorAll('button').forEach(x => x.classList.remove('on')); bt.classList.add('on'); fn(bt.dataset.v); }); }
seg('mover', v => { mover = v; fresh(true); clearGaps(); });
seg('world', v => { world = +v; fresh(false); label(); });
seg('speed', v => { period = +v; });
$('kick').oninput = () => { w.k = +$('kick').value; if (world === 1) $('beat').value = Vernier.beatOf(p, q, w.k); clearGaps(); label(); };
$('beat').onchange = () => { const n = p * q, d = Math.max(1, Math.min(n, Math.round(+$('beat').value) || 1)); $('beat').value = d; $('kick').value = Vernier.kickFor(p, q, d); w.k = +$('kick').value; clearGaps(); label(); };
$('ride').onclick = () => { $('kick').value = Vernier.rideKick(p, q, world); w.k = +$('kick').value; if (world === 1) $('beat').value = 1; clearGaps(); label(); };
$('scr').onclick = () => { const on = $('scr').getAttribute('aria-pressed') !== 'true'; $('scr').setAttribute('aria-pressed', on); scramble = on ? shuffle(p * q) : null; fresh(true); clearGaps(); };
$('pause').onclick = () => { paused = !paused; $('pause').textContent = paused ? 'Run' : 'Pause'; };
$('stepb').onclick = () => { if (!paused) $('pause').onclick(); tick(); };
$('reset').onclick = () => fresh(false);
cv.onclick = e => { const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) * W / r.width, y = (e.clientY - r.top) * H / r.height;
  for (let i = 0; i < p; i++) { const [a, b] = at(RA, angA(i)); if (Math.hypot(x - a, y - b) < 16) { w.A[i] ^= 1; return; } }
  for (let j = 0; j < q; j++) { const [a, b] = at(RB, angB(j, shown)); if (Math.hypot(x - a, y - b) < 16) { w.B[j] ^= 1; return; } } };
// the page's stepper against the Python traces
(function () { let ok = 0; for (const c of VERNIER_CASES) { const v = Vernier.make(c.p, c.q, c.k, { s: c.s, A: c.A, B: c.B, world: c.world, mover: c.mover, scramble: c.scramble }); let ev = '';
  for (let t = 0; t < c.ev.length; t++) ev += Vernier.step(v).ev; if (ev === c.ev && v.s === c.s2 && v.A.join('') === c.A2.join('') && v.B.join('') === c.B2.join('')) ok++; }
  $('replay').textContent = `This page replays ${ok} of ${VERNIER_CASES.length} Python traces.`; })();
setPair(5, 6);
let acc = 0, prev = performance.now();
(function loop(now) { acc += now - prev; prev = now; if (acc > 2000) acc = period; while (acc >= period) { acc -= period; if (!paused) tick(); } setTimeout(() => loop(performance.now()), 30); })(performance.now());
window.__vn = { tick, get w() { return w; }, get gaps() { return gaps; } };
requestAnimationFrame(draw);
</script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
