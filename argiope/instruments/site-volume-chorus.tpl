<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
.cr-stats { display: grid; grid-template-columns: auto 1fr; gap: .1rem .8rem; font-size: .92rem; margin: .4rem 0; }
.cr-stats b { font-weight: 600; }
.cc-row input[type=range] { width: 11rem; }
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
    <div class="cc-stage"><canvas id="stage" width="900" height="640" aria-label="A cloud of points seen from above, with the points at the edge washed in ember, and a strip chart of how fast small differences grow"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <span class="cc-seg" id="arm">
            <button class="cc-btn" type="button" data-a="fixed">@@AG:fields:button@@</button><button class="cc-btn" type="button" data-a="homeo_slow">@@AG:fields:button-2@@</button><button class="cc-btn" type="button" data-a="time">@@AG:fields:button-3@@</button><button class="cc-btn" type="button" data-a="space">@@AG:fields:button-4@@</button><button class="cc-btn on" type="button" data-a="moving">@@AG:fields:button-5@@</button><button class="cc-btn" type="button" data-a="shuffled">@@AG:fields:button-6@@</button><button class="cc-btn" type="button" data-a="walsh">@@AG:fields:button-7@@</button></span></div>
        <div class="cc-row"><label for="centre">@@AG:fields:label-2@@</label><input id="centre" type="range" min="0.8" max="3" step="0.05" value="@@AG:initial:centre@@"><span id="centreV">1.50</span></div>
        <div class="cc-row"><label for="spread">@@AG:fields:label-3@@</label><input id="spread" type="range" min="0" max="0.8" step="0.05" value="@@AG:initial:spread@@"><span id="spreadV">0.30</span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="world"><button class="cc-btn on" type="button" data-w="switch">@@AG:fields:button-8@@</button><button class="cc-btn" type="button" data-w="quiet">@@AG:fields:button-9@@</button><button class="cc-btn" type="button" data-w="loud">@@AG:fields:button-10@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-5@@</label>
          <span class="cc-seg" id="speed"><button class="cc-btn" type="button" data-s="2">@@AG:fields:button-11@@</button><button class="cc-btn on" type="button" data-s="12">@@AG:fields:button-12@@</button><button class="cc-btn" type="button" data-s="40">@@AG:fields:button-13@@</button></span>
          <button class="cc-btn" type="button" id="pause">@@AG:fields:button-14@@</button></div>
      </div>
      <div class="cr-stats" id="stats"></div>
      <p>@@AG:fields:p-3@@ <b>ring</b> marks a point whose own gain, after saturation, is close to 1: the local edge. The chart underneath shows how fast a tiny difference grows (above the line it grows, below it fades) and what share of the points sits at the edge.</p>
      <p>@@AG:fields:p-4@@ <b>moving moiré</b> and watch the ember bands drift. Then switch to <b>fixed</b> at the same centre gain. Now try <b>adapts slowly</b> with the world switching: after every switch the chart takes a long time to settle. That lag is the inertia.</p>
      <div class="cc-note"><b>Honest note.</b> The browser runs the same board as the Python study (replayed to 1e-7 by <code>volumes/check_chorus.mjs</code>). The harmonics are supplied by the genome, not learned. The scores below were measured in Python with a reader fitted afterwards; the reader never acts on the volume.</div>
      <details class="cc-more-text" id="found"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-5@@ <a href="../journal/index.html#seam-rhythm">Read the rhythm test</a>.</p>
        <p><b>One reminder at a time.</b> In a separate study, comparing two responses side by side put them in the expected order 88% of the time. With just one reminder, even an observer comparing it to stored examples scored about 50%. <a href="../journal/index.html#paired-choice">Try asking what each reply means on its own.</a></p>
        <p><b>Three paths, one answer.</b> In a separate experiment, three regions sent pulses to a fourth. Delay just the third path by eight ticks and the receiver almost always picks the opposite answer. Delay it by sixteen and the original answer returns. Cutting any path brought accuracy down to a coin toss. <a href="../journal/index.html#river-receivers">What can a receiver tell apart?</a></p>
        <p><b>Outer seams · early lead.</b> In a separate replay, a sign arrived every tick and a stronger pulse every 16 ticks. Each inlet let less through as its own average signal grew. The busy inlet settled at half strength on either side. A fitted reader that knew when to look recovered 99% of the previous signs on the pulse stream, up from 79%. Looking two pulses back it managed only 66%. The controls here change gain inside the cloud.</p>
        <p><b>One steady gain won, at every size.</b> The world switched between quiet and loud input every 1,500 ticks. A reader fitted afterwards scored what the volume kept of its last 30 bits and of their neighbouring parities (out of 40). Fresh seeds, 3 per arm, at 1,000 / 4,000 / 16,000 points:</p>
        <table class="cc-claims"><tr><th>Gain</th><th>Score at 1k / 4k / 16k</th></tr>
          <tr><td>fixed, 1.5</td><td class="ok">16.7 / 17.1 / 17.1</td></tr>
          <tr><td>still moiré</td><td>14.9 / 14.4 / 15.4</td></tr>
          <tr><td>ladder over space, time and parity (round 2)</td><td>11.5 / 12.1 / 12.2</td></tr>
          <tr><td>shuffled moiré</td><td>10.5 / 11.5 / 11.7</td></tr>
          <tr><td>moving moiré</td><td class="fail">9.5 / 9.9 / 10.2</td></tr>
          <tr><td>adapts slowly (holds the edge)</td><td class="fail">6.9 / 8.9 / 9.5</td></tr></table>
        <p>@@AG:fields:p-6@@</p>
        <p><b>The moving moiré does kill the inertia.</b> It shows no dip at all after a switch, while the volume that adapts drops after every switch into loud. It pays with its level: every band that sweeps past rewrites what it crosses. Coherent bands hurt more than the same signals shuffled among the points.</p>
        <p><b>The edge is not the productive place here.</b> A steady gain of 1.5 sits at the quiet edge by itself, because saturation holds it there. The volume that holds every point at the edge in both worlds is the worst. Across 867 runs, the volume's Jacobian radius ranks the scores (−0.71). Its zeta at 1 does not (−0.11).</p>
        <p><b>No fundamental ratio among the golden ratio, 2, e and 3.</b> Ladders at those ratios differ by 0.5 or less, and the best ratio changes with size. What stays the same at every size is the volume's own horizon: it keeps the last 4 bits almost perfectly and loses half of each bit at about 9 bits back.</p>
        <p><b>Zeta says "separate" too easily (round 3).</b> A volume's zeta function is a product over its loops. Cut every link that carries the right half of the cloud back into the left, and the zeta factors exactly: by that measure the two halves are separate systems, in 3 of 3 seeds. The right half still reads the left half's bits as well as it did before the cut, because paths that never come back carry everything. Two parts whose zetas factor cannot talk <i>back</i> to each other; that is not the same as being independent.</p>
        <p>@@AG:fields:p-7@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/chorus-criticality/README.md">round 1</a>, <a href="https://github.com/trbremm/creepy-crawlers/blob/main/chorus-ladder/README.md">round 2</a>, <a href="https://github.com/trbremm/creepy-crawlers/blob/main/chorus-zeta/README.md">round 3</a>. Lab notes: <a href="../journal/">journal</a>, 16 December.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script type="module">
import { volume, fieldAt, QUIET, LOUD, SWITCH } from './chorus.mjs';
const cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g);
const board = await (await fetch('chorus-board.json')).json();
let arm = 'moving', world = 'switch', speed = 12, paused = false;
let rand = 1;
const rnd = () => { rand = (rand * 1664525 + 1013904223) >>> 0; return rand / 4294967296; };
const gauss = () => { const u = rnd() || 1e-9, v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
let vol, hist = [], wt = 0;
const $ = id => document.getElementById(id);
function reset() {
  const rate = arm === 'homeo_slow' ? board.homeo_rates.homeo_slow : 0;
  vol = volume(board, arm, +$('centre').value, +$('spread').value, rate);
  hist = [];
}
function loudness() { return world === 'quiet' ? QUIET : world === 'loud' ? LOUD : (Math.floor(wt / SWITCH) % 2 ? LOUD : QUIET); }
const noise = () => board.card.noise * gauss();
function tick() {
  const loud = loudness();
  vol.step(rnd() < .5 ? -1 : 1, loud, noise, gauss);
  hist.push([vol.lyap, vol.edge, loud]); if (hist.length > 3000) hist.shift();
  wt++;
}
const W = cv.width, H = cv.height, top = 470;
function draw() {
  P.ground(W, H);
  const pad = 30, s = (top - 2 * pad), ox = (W - s) / 2;
  // the gain field on the middle slice of the cube (z = 0.5): ember where gain is high, ash where low
  const G = 48, c = s / G;
  for (let a = 0; a < G; a++) for (let b = 0; b < G; b++) {
    const f = fieldAt(board, arm, vol.t, vol.hist, (a + .5) / G, (b + .5) / G, .5);
    if (f === null) continue;
    const v = Math.max(-1, Math.min(1, f / 1.5));
    g.fillStyle = Pyro.tint(v > 0 ? 'ember' : 'ash', .32 * Math.abs(v));
    g.fillRect(ox + a * c, pad + b * c, c + .6, c + .6);
  }
  for (let i = 0; i < board.n; i++) {
    const z = board.xyz[3 * i + 2], near = Math.abs(z - .5) < .17;
    const x = ox + board.xyz[3 * i] * s, y = pad + board.xyz[3 * i + 1] * s;
    if (near && Math.abs(vol.eff[i] - 1) < .1) { g.strokeStyle = Pyro.tint('ember', .95); g.lineWidth = 2; g.beginPath(); g.arc(x, y, 6.5, 0, 7); g.stroke(); }
    g.fillStyle = Pyro.ink(near ? .2 + .75 * Math.min(1, Math.abs(vol.x[i])) : .07); g.beginPath(); g.arc(x, y, near ? 3.2 : 1.6, 0, 7); g.fill();
  }
  P.line([[ox, pad], [ox + s, pad], [ox + s, pad + s], [ox, pad + s], [ox, pad]], { w: 1, a: .5, seed: 9 });
  // strip chart
  const y0 = top + 20, h = H - y0 - 20, x0 = 40, w = W - 80;
  P.thread([x0, y0 + h / 2], [x0 + w, y0 + h / 2]);
  const n = hist.length, step = w / 3000;
  for (let i = 0; i < n; i++) if (hist[i][2] === LOUD) { g.fillStyle = Pyro.tint('ash', .035); g.fillRect(x0 + i * step, y0, step + .5, h); }
  const sm = []; let acc = 0;
  for (let i = 0; i < n; i++) { acc = acc * .97 + hist[i][0] * .03; sm.push(acc); }
  const ly = sm.map((v, i) => [x0 + i * step, y0 + h / 2 - Math.max(-1, Math.min(1, v * 2)) * h / 2]).filter((_, i) => i % 6 === 0);
  if (ly.length > 1) P.line(ly, { w: 1.6, a: .85, seed: 4 });
  const ed = hist.map((v, i) => [x0 + i * step, y0 + h - v[1] * h]).filter((_, i) => i % 6 === 0);
  if (ed.length > 1) { g.save(); g.globalAlpha = .9; g.strokeStyle = Pyro.tint('ember', .9); g.lineWidth = 1.4; g.beginPath(); ed.forEach(([x, y], k) => k ? g.lineTo(x, y) : g.moveTo(x, y)); g.stroke(); g.restore(); }
  P.label('grows', x0 - 4, y0 + 10, { size: 13 }); P.label('fades', x0 - 4, y0 + h - 2, { size: 13 });
  P.label('loud stretches shaded · ember line: share at the edge', x0 + w, y0 - 4, { size: 13, align: 'right' });
  const last = hist.slice(-300), avg = k => last.reduce((a, v) => a + v[k], 0) / Math.max(1, last.length);
  $('stats').innerHTML = `<b>Tick</b><span>${vol.t}</span><b>World</b><span>${loudness() === LOUD ? 'loud' : 'quiet'}</span>` +
    `<b>Growth of a difference</b><span>${avg(0).toFixed(3)} per tick (0 = edge)</span><b>Points at the edge</b><span>${(100 * avg(1)).toFixed(0)}%</span>`;
}
function frame() { if (!paused) for (let i = 0; i < speed; i++) tick(); draw(); requestAnimationFrame(frame); }
for (const b of document.querySelectorAll('#arm button')) b.onclick = () => { document.querySelectorAll('#arm button').forEach(c => c.classList.toggle('on', c === b)); arm = b.dataset.a; reset(); };
for (const b of document.querySelectorAll('#world button')) b.onclick = () => { document.querySelectorAll('#world button').forEach(c => c.classList.toggle('on', c === b)); world = b.dataset.w; };
for (const b of document.querySelectorAll('#speed button')) b.onclick = () => { document.querySelectorAll('#speed button').forEach(c => c.classList.toggle('on', c === b)); speed = +b.dataset.s; };
$('pause').onclick = () => { paused = !paused; $('pause').textContent = paused ? 'Run' : 'Pause'; };
for (const id of ['centre', 'spread']) $(id).oninput = () => { $(id + 'V').textContent = (+$(id).value).toFixed(2); reset(); };
reset(); frame();
</script>
</body>
</html>
