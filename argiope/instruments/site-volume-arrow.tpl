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
    <div class="cc-stage"><canvas id="stage" width="900" height="660" aria-label="A cloud of points cut into slices, with a bright pulse travelling from the first slice to the last, and a bar chart of how far back each slice remembers"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label for="slices">@@AG:fields:label@@</label><input id="slices" type="range" min="1" max="10" step="1" value="@@AG:initial:slices@@"><span id="slicesV">4</span></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="arm"><button class="cc-btn on" type="button" data-a="arrow">@@AG:fields:button@@</button><button class="cc-btn" type="button" data-a="loop">@@AG:fields:button-2@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <span class="cc-seg" id="where"><button class="cc-btn on" type="button" data-w="first">@@AG:fields:button-3@@</button><button class="cc-btn" type="button" data-w="wide">@@AG:fields:button-4@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="drive"><button class="cc-btn on" type="button" data-d="bits">@@AG:fields:button-5@@</button><button class="cc-btn" type="button" data-d="pulse">@@AG:fields:button-6@@</button></span>
          <button class="cc-btn" type="button" id="again">@@AG:fields:button-7@@</button></div>
        <div class="cc-row"><label>@@AG:fields:label-5@@</label>
          <span class="cc-seg" id="speed"><button class="cc-btn" type="button" data-s="1">@@AG:fields:button-8@@</button><button class="cc-btn on" type="button" data-s="4">@@AG:fields:button-9@@</button></span>
          <button class="cc-btn" type="button" id="pause">@@AG:fields:button-10@@</button></div>
      </div>
      <div class="cr-stats" id="stats"></div>
      <p>@@AG:fields:p-3@@ <b>how old</b> the signal in it is right now: how many ticks ago the bit it most resembles arrived. On <b>forward only</b> with the input at the <b>first slice</b>, those bars climb from left to right. That is the past laid out in space.</p>
      <p>@@AG:fields:p-4@@ <b>one pulse, then silence</b>: a single bit arrives and the bars then show how strongly each slice is answering, so you can watch one moment travel from slice to slice until it fades (a fresh pulse follows every 45 ticks, or press <b>Pulse again</b>). Then set <b>every slice</b> for where the input arrives: the pulse appears everywhere at once, every bar drops to one, and the whole thing remembers less than a volume with no slices at all. Being fed at one end is the entire mechanism. Switching the links to <b>both ways</b> barely changes anything, which surprised us.</p>
      <div class="cc-note"><b>Honest note.</b> The browser runs the same volume as the Python study (replayed to 3e-12 by <code>volumes/check_arrow.mjs</code>). The ages in the bars are computed in the page from the volume's own state; the scores below were measured in Python with a reader fitted afterwards, which never acts on the volume.</div>
      <details class="cc-more-text" id="found"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-5@@ <a href="../journal/index.html#pulse-axis">See the early results</a>.</p>
        <p><b>Slicing the same points remembers further back.</b> 600 points, the same links and the same gain; only the layout changes. A reader fitted afterwards scored what the volume kept of its last 30 bits; reach counts the delays it recovers above a tenth. Fresh seeds, 3 per arm:</p>
        <table class="cc-claims"><tr><th>Layout</th><th>Score</th><th>Reach, in ticks</th></tr>
          <tr><td>one slice (the plain volume)</td><td>13.1</td><td>17</td></tr>
          <tr><td>4 slices, forward only</td><td class="ok">17.3</td><td class="ok">26</td></tr>
          <tr><td>8 slices, forward only</td><td>15.7</td><td>22</td></tr>
          <tr><td>16 slices, forward only</td><td class="fail">10.8</td><td class="fail">15</td></tr>
          <tr><td>4 slices, both ways</td><td>16.6</td><td>27</td></tr>
          <tr><td>4 slices, input at every slice</td><td class="fail">12.7</td><td class="fail">16</td></tr></table>
        <p><b>Each slice holds its own moment.</b> At four slices the delays the slices are best at run 1, 1, 4, 8; at eight slices 1, 1, 3, 4, 5, 8, 9, 12. The slices are not more memory, they are memory laid out.</p>
        <p><b>It is not the missing links.</b> Slicing deletes the links that would have crossed a boundary, about one in nine. A plain volume thinned at random to the same number scores 12.6, 12.9 and 12.8 against the untouched 13.0, 13.0 and 13.2, and reaches no further, in 3 of 3 seeds.</p>
        <p><b>Making the tissue slower does the opposite.</b> Giving points a longer time constant takes a signal that changes once in sixteen ticks from 0.13 to 0.54 out of 20, and costs more than half the fast signal. A slow point averages its input, and averaging cannot keep two moments apart.</p>
        <p><b>Two slicings make a grid, not a moiré.</b> Cutting along two axes at once beats one long cut with the same number of cells by a lot, but coprime pitches do nothing that non-coprime pitches do not, and closing the cuts into rings changes nothing. A cell's age is simply its distance from where the input arrives, and nothing survives a whole lap.</p>
        <p><b>What reached the last slice?</b> In a separate <a href="../journal/#curved-time">forecast test</a>, blocking the middle crossing at tick two erased the first clue at the far end. One tick later the same block came too late. The toy above shows how a pulse travels.</p>
        <p>@@AG:fields:p-6@@ <a href="../journal/#d2026-12-17-zeta">Read what happened next</a>.</p>
        <p>@@AG:fields:p-7@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/chorus-arrow/README.md">the time axis</a>, <a href="https://github.com/trbremm/creepy-crawlers/blob/main/chorus-levels/README.md">the eight-tick window</a>, <a href="https://github.com/trbremm/creepy-crawlers/blob/main/chorus-slow/README.md">slower tissue</a>, <a href="https://github.com/trbremm/creepy-crawlers/blob/main/chorus-moire/README.md">two ladders</a>. Lab notes: <a href="../journal/">journal</a>, 17 December.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script type="module">
import { volume } from './arrow.mjs';
const cv = document.getElementById('stage'), g = cv.getContext('2d'), P = Pyro.kit(g);
const board = await (await fetch('chorus-board.json')).json();
let S = 4, arm = 'arrow', where = 'first', drive = 'bits', speed = 4, paused = false;
let rand = 7;
const rnd = () => { rand = (rand * 1664525 + 1013904223) >>> 0; return rand / 4294967296; };
const gauss = () => { const u = rnd() || 1e-9, v = rnd(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); };
const $ = id => document.getElementById(id);
let vol, bits = [], ages = [], since = 0, live = [];
const MAXD = 30;
let corr = null, scale = null;
function reset() {
  vol = volume(board, S, where === 'wide' ? 'wide' : arm, 1.5);
  bits = []; ages = new Array(S).fill(0); since = 0;
  corr = Array.from({ length: S }, () => new Float64Array(MAXD + 1));
  scale = new Float64Array(S);
}
function tick() {
  let bit = 0;
  if (drive === 'bits') bit = rnd() < .5 ? -1 : 1;
  else { if (since >= 45) since = 0; bit = since === 0 ? 1 : 0; }
  bits.push(bit); if (bits.length > 40) bits.shift();
  vol.step(bit, .6, () => board.card.noise * gauss());
  since++;
  // the age of each slice: the delay whose bit its own activity has agreed with most,
  // kept as a slowly forgetting running average so it is an estimate and not one tick's luck
  const sums = new Float64Array(S), counts = new Float64Array(S);
  for (let i = 0; i < vol.n; i++) { sums[vol.slice[i]] += vol.x[i]; counts[vol.slice[i]]++; }
  live = new Array(S).fill(0);
  for (let s = 0; s < S; s++) live[s] = Math.abs(sums[s] / Math.max(counts[s], 1));
  const keep = 0.995;
  for (let s = 0; s < S; s++) {
    const m = sums[s] / Math.max(counts[s], 1);
    scale[s] = keep * scale[s] + (1 - keep) * m * m;
    let best = 1, bestv = -Infinity;
    for (let d = 1; d <= MAXD; d++) {
      const b = d <= bits.length ? bits[bits.length - d] : 0;
      corr[s][d] = keep * corr[s][d] + (1 - keep) * b * m;
      const v = Math.abs(corr[s][d]);
      if (v > bestv) { bestv = v; best = d; }
    }
    ages[s] = bestv > 0.02 * Math.sqrt(Math.max(scale[s], 1e-9)) ? best : 0;
  }
}
function draw() {
  const w = cv.width, h = cv.height, top = 430;
  P.ground(w, h);
  const pad = 60, span = w - 2 * pad;
  for (let s = 1; s < S; s++) P.thread([pad + span * s / S, 30], [pad + span * s / S, top - 20], { seed: s, sag: 0, a: .35 });
  for (let i = 0; i < vol.n; i += 1) {
    const x = pad + span * board.xyz[3 * i], y = 40 + (top - 90) * board.xyz[3 * i + 1];
    const a = Math.min(1, Math.abs(vol.x[i]));
    P.ball(x, y, 2.2 + 2 * a, { seed: i, sa: .15 + .75 * a, wash: Pyro.tint('ember', .10 + .45 * a) });
  }
  P.label('the input arrives ' + (where === 'wide' ? 'everywhere' : 'here'), pad, top - 4, { size: 14 });
  const pulse = drive === 'pulse';
  const base = h - 50, tall = 150;
  P.thread([pad, base], [w - pad, base], { seed: 3, sag: 1, a: .3 });
  const wide = span / S;
  for (let s = 0; s < S; s++) {
    const frac = pulse ? Math.min(1, live[s] / .35) : Math.min(1, ages[s] / 30);
    const x = pad + wide * s + wide * .5;
    const bar = tall * frac;
    g.save(); g.globalAlpha = .8; g.fillStyle = Pyro.tint('ember', .55);
    g.fillRect(x - wide * .3, base - bar, wide * .6, bar); g.restore();
    P.line([[x - wide * .3, base - bar], [x + wide * .3, base - bar]], { w: 1.4 });
    P.label(pulse ? '' : String(ages[s]), x - 8, base + 18, { size: 14 });
  }
  P.label(pulse ? 'how strongly each slice is answering right now' :
          'how many ticks ago the signal in each slice arrived', pad, base - tall - 14, { size: 14 });
  $('stats').innerHTML = `<b>slices</b><span>${S}</span><b>oldest slice</b><span>${Math.max(...ages)} ticks</span>` +
    (pulse ? `<b>since the pulse</b><span>${since} ticks</span>` : '') + `<b>tick</b><span>${vol.t}</span>`;
}
function frame() {
  if (!paused) for (let k = 0; k < speed; k++) tick();
  draw();
  requestAnimationFrame(frame);
}
$('slices').oninput = e => { S = +e.target.value; $('slicesV').textContent = S; reset(); };
for (const [id, set] of [['arm', v => arm = v], ['where', v => where = v], ['drive', v => drive = v], ['speed', v => speed = +v]]) {
  $(id).onclick = e => {
    const b = e.target.closest('button'); if (!b) return;
    for (const o of $(id).children) o.classList.toggle('on', o === b);
    set(b.dataset.a || b.dataset.w || b.dataset.d || b.dataset.s);
    if (id !== 'speed') reset();
  };
}
$('pause').onclick = () => { paused = !paused; $('pause').textContent = paused ? 'Run' : 'Pause'; };
$('again').onclick = () => { since = 0; };
reset();
frame();
</script>
</body>
</html>
