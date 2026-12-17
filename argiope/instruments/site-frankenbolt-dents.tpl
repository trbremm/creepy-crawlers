<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#stage canvas{display:block;width:100%;height:auto;cursor:crosshair;touch-action:none}
.dent-read{font:14px/1.5 ui-monospace,monospace;white-space:pre-wrap;margin:8px 0 0}
.dent-log{font:13px/1.5 ui-monospace,monospace;max-height:9.5em;overflow:auto;white-space:pre-wrap;margin:6px 0 0}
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
    <div class="cc-stage" id="stage"><canvas id="cv" width="900" height="900" aria-label="Top view of the 107 seams. Flipped seams are washed ember. The big arrow is where the ball wants to roll. Click to aim a push."></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <button class="cc-btn on" id="push" type="button">@@AG:fields:button@@</button>
          <button class="cc-btn" id="quiet" type="button">@@AG:fields:button-2@@</button></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg"><button class="cc-btn on" id="s1" type="button">@@AG:fields:button-3@@</button><button class="cc-btn" id="s10" type="button">@@AG:fields:button-4@@</button></span>
          <button class="cc-btn" id="pause" type="button">@@AG:fields:button-5@@</button>
          <button class="cc-btn" id="born" type="button">@@AG:fields:button-6@@</button></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <span class="cc-seg"><button class="cc-btn on" id="plain" type="button">@@AG:fields:button-7@@</button><button class="cc-btn" id="cloudy" type="button">@@AG:fields:button-8@@</button></span></div>
        <div class="cc-row" id="cloudrow" hidden><label for="restoring">@@AG:fields:label-4@@</label>
          <input id="restoring" type="range" min="0.2" max="3" step="0.1" value="@@AG:initial:restoring@@"> <span id="rv">2.4</span></div>
        <div class="cc-row"><label><input id="guess" type="checkbox" checked> Show the theory's guess for this push</label></div>
      </div>
      <p>@@AG:fields:p-3@@</p>
      <div class="dent-read" id="read"></div>
      <div class="dent-log" id="log" aria-live="polite"></div>
      <div class="cc-note"><b>Honest note.</b> This runs the shipped seam worker itself (copied from <code>volumes/seams.mjs</code>, replayed exactly against it); "Aster's tissue" runs the shipped cloud layer and everything under it (<code>volumes/hypercloud.mjs</code>, also replayed exactly), without Aster's own strain, which turned out not to matter in silence. Pushes are imposed velocity, not rolling: the ball does not move here. Every birth differs only by millionths, and the same history gives the same seams in all three births, so the numbers below count histories, not animals. Nothing here has run on the real ball.</div>
      <details class="cc-more-text" open><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-4@@<i>L</i> = <i>d</i>(<i>f</i> − <i>f̄</i>), with <i>d</i> between 0.30 and 0.47). It flips when the load reaches +0.10 and can only flip back at −0.10. That makes every seam a little latch.</p>
        <p><b>Silence never erases a dent.</b> In silence every familiarity fades at the same rate (3 s), so the contrast shrinks without changing sign. What the rings and the presence signal add is at most 0.047, half the threshold. Checked: 24 dents, 10 minutes each, 0 flips.</p>
        <p><b>Only crossing experience erases one.</b> To flip back, a seam must be less familiar than its neighbours. A push along the same line keeps it familiar. A push across it makes the neighbours familiar and leaves it out. The theory called "some erased or none" right in 279 of 288 second pushes.</p>
        <p><b>It holds one direction, finely.</b> 360 single pushes wrote 171 different seam maps and 158 different headings, each pointing back against its push (on average 179.5° away), never stepping backwards round the circle. But later crossing pushes erase earlier ones: one push later, an earlier push is barely above chance.</p>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Runs</th></tr>
          <tr><td>No flip in 10 minutes of silence</td><td class="ok">0 flips</td><td>8 push directions × 3 births × 2 genomes</td></tr>
          <tr><td>The same-direction push never erases</td><td class="ok">0 seams</td><td>4 axes × 3 births</td></tr>
          <tr><td>The straight-back push never erases (my prediction)</td><td class="fail">wrong: 1, 2 and 4 seams on 3 of 4 axes; the theory foresaw which axes</td><td>4 axes × 3 births</td></tr>
          <tr><td>A push across (90° either side) erases some</td><td class="ok">2 to 12 seams, every time</td><td>4 axes × 2 sides × 3 births</td></tr>
          <tr><td>The same genome with its floor set by the formula (0.0535)</td><td class="ok">0 flips, lowest bar 0.0591: a 26% margin; reverse pushes still erase in 24 of 24</td><td>8 directions × 3 births</td></tr>
          <tr><td>Resistance genome: silence is safe, barely</td><td class="ok">largest load 0.0467, lowest bar 0.0472 (theory: 0.0466 vs 0.0474)</td><td>8 directions × 3 births</td></tr>
        </table>
        <p>@@AG:fields:p-5@@ <a href="https://github.com/trbremm/creepy-crawlers/tree/main/frankenbolt-dents">model, tests and numbers</a>.</p>
      </details>
      <details class="cc-more-text"><summary>@@AG:fields:summary-2@@</summary>
        <p>@@AG:fields:p-6@@ <b>Aster's tissue</b>. Under Aster sits a cloud layer that pushes every bend back toward rest, but late: it answers what the bend did 0.3 to 0.8 s ago. When that late push is strong, it overshoots, and rest becomes a rhythm of about one second. Watch the arrows wobble and the heading wander with nobody pushing.</p>
        <p><b>Two edges.</b> A delay equation (<i>x</i>′ = −<i>a x</i> − <i>k x</i>(<i>t</i> − lag)) says the rhythm starts when the push back is near 1.0. It starts live between 1.0 and 1.3. But a rhythm that moves every bend together loads no seam, because a seam only reads the difference from its neighbours. Only the uneven part of the swing writes. Dents survive the clock up to 1.9 and are erased from 2.1. Aster ships at 2.4.</p>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Runs</th></tr>
          <tr><td>The law gives the heading of any seam map in Aster</td><td class="ok">within 0.12°</td><td>38 maps</td></tr>
          <tr><td>Aster keeps its dents in silence (my prediction)</td><td class="fail">wrong: 6,530 to 11,760 flips in 10 minutes</td><td>8 pushes</td></tr>
          <tr><td>Without the cloud's push back, no flips</td><td class="ok">0, newborn and after a push</td><td>1 genome, cut and sweep</td></tr>
          <tr><td>Push back ≤ 0.8: still, dents kept</td><td class="ok">0 late flips, swing 3e-8</td><td>5 values × (newborn + 2 pushes)</td></tr>
          <tr><td>1.3 to 1.9: a clock, dents kept</td><td class="ok">swing up to 0.6, peak load 0.039 under the bar 0.041</td><td>3 values × 3 histories</td></tr>
          <tr><td>2.1 and up: the clock erases</td><td class="fail">29 to 331 flips in 20 s; 7,396 in 5 minutes at 2.4</td><td>3 values, newborn</td></tr>
          <tr><td>Aster at 0.8 keeps dents after an unanswered push</td><td class="ok">0 flips 15 to 60 s later</td><td>8 directions</td></tr>
          <tr><td>Springs the law calls locked never turn</td><td class="fail">wrong: 12 to 18 of 46 to 61 turned; neighbours push them too</td><td>8 directions</td></tr>
        </table>
        <p>@@AG:fields:p-7@@ <a href="https://github.com/trbremm/creepy-crawlers/tree/main/frankenbolt-material">law, runs and numbers</a>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../memory/engine.js"></script>
<script src="../style/pyro.js"></script>
<script type="module">
import {develop as plainSeams} from './dents/seams.mjs';
import {develop as cloudTissue} from './dents/hypercloud.mjs';
import {grow} from './dents/brain.mjs';
const [plainBoard, T, cloudBoard] = await Promise.all(['./dents/board.json', './dents/theory.json', './dents/board_cloud.json'].map(u => fetch(u).then(r => r.json())));
let board = plainBoard, develop = plainSeams, cloudy = false, bends = [];
const cv = document.getElementById('cv'), g = cv.getContext('2d'), P = Pyro.kit(g);
const $ = id => document.getElementById(id);
const xyz = plainBoard.geometry.xyz, bonds = plainBoard.bonds, N = bonds.length;
let brain, t, mode = 'quiet', left = 0, aim = 90, speed = 1, paused = false, before = null, lastPush = null;
const V = d => [.05 * Math.cos(d * Math.PI / 180), -.05 * Math.sin(d * Math.PI / 180)];
const heading = r => ((-r.heading * 180 / Math.PI) % 360 + 360) % 360;
let row = null;

function born() {
  if (cloudy) { board = structuredClone(cloudBoard); board.cloud.restoring = +$('restoring').value; develop = cloudTissue; }
  else { board = plainBoard; develop = plainSeams; }
  brain = grow(develop, window.MEMBRAIN, board, cloudy ? undefined : {time: null, light: null,
    bend: bonds.map(() => (Math.random() * 2 - 1) * 1e-6), activity: Array(board.part.weights.n).fill(0), familiar: bonds.map(() => 0)});
  t = 0; bends = []; mode = 'quiet'; left = 20; lastPush = null; $('log').textContent = 'Born. Two seconds of rest first.';
  for (let i = 0; i < 20; i++) step([0, 0]);
}
function step(v) {
  row = brain.sense({t: t / 10, light: 0, velocity: v, ports: {}}); t++;
  bends.push(brain.save().bend); if (bends.length > 20) bends.shift();
}
// how far each bend swings over the last two seconds (the cloud loop's clock)
const swing = () => bends.length < 2 ? 0 :
  bonds.reduce((a, _, k) => { let lo = Infinity, hi = -Infinity; for (const b of bends) { lo = Math.min(lo, b[k]); hi = Math.max(hi, b[k]); } return a + hi - lo; }, 0) / N;
const state = () => brain.save().seams;
const flipped = s => s.sign.filter(x => x < 0).length;

// theory: Schmitt latches at the steady loads under a push (frankenbolt-dents/theory.py write_map)
function guess(sign, d) {
  const v = V(d), s = sign.slice();
  for (let round = 0; round < 200; round++) {
    const f = T.axis.map(([ax, ay], k) => { const m = Math.max(0, Math.tanh(s[k] * (ax * v[0] + ay * v[1]) / T.drive)); const x = T.c * m * T.R; return x / (1 + x); });
    let any = false;
    const L = T.M.map(r => r.reduce((a, w, j) => a + w * f[j], 0));
    for (let k = 0; k < N; k++) if (s[k] * L[k] >= T.theta) { s[k] *= -1; any = true; }
    if (!any) break;
  }
  return s;
}

function report() {
  const s = state(), was = before.sign;
  const set = s.sign.filter((x, k) => x < 0 && was[k] > 0).length, back = s.sign.filter((x, k) => x > 0 && was[k] < 0).length;
  $('log').textContent = `push ${Math.round(lastPush)}°: ${set} seams flipped, ${back} dents erased\n` + $('log').textContent;
}

function draw() {
  const w = cv.width, h = cv.height, cx = w / 2, cy = h / 2, k = w * .52;
  P.ground(w, h);
  P.circle(cx, cy, k * .95, {a: .35});
  const s = state(), pred = $('guess').checked && mode === 'quiet' && !cloudy ? guess(s.sign, aim) : null;
  const bend = bends[bends.length - 1];
  bonds.forEach(([a, b, len], i) => {
    const sg = s.sign[i], mx = (xyz[a][0] + xyz[b][0]) / 2, my = (xyz[a][1] + xyz[b][1]) / 2;
    const ux = (xyz[b][0] - xyz[a][0]) / len * sg, uy = (xyz[b][1] - xyz[a][1]) / len * sg;
    const wob = cloudy && bend ? Math.max(-1, Math.min(1, bend[i] - 1)) * 7 : 0;
    const x = cx + mx * k * .85 + wob * uy, y = cy + my * k * .85 - wob * ux, r = 20;
    const press = Math.max(0, Math.min(1, sg * s.load[i] / board.polarity.threshold));
    if (press > .15) P.smudge(x, y, 18, 18, {col: Pyro.tint('ochre', .35 * press)});
    if (sg < 0) P.wash(c => c.arc(x, y, 15, 0, 7), 'ember', .35);
    P.arrow(x - ux * r, y - uy * r, x + ux * r, y + uy * r, {w: 1.4, a: sg < 0 ? .95 : .55});
    if (pred && pred[i] !== sg) P.circle(x, y, 19, {a: .9, w: 2, col: pred[i] > 0 ? Pyro.tint('sea', .95) : Pyro.tint('rust', .9)});
  });
  // where the ball would roll, and the aim of the next push
  const hd = heading(row) * Math.PI / 180;
  if (row.speed > 0) P.arrow(cx, cy, cx + Math.cos(hd) * k * .8, cy - Math.sin(hd) * k * .8, {w: 4, a: .95});
  const am = aim * Math.PI / 180;
  P.arrow(cx + Math.cos(am) * k * .6, cy - Math.sin(am) * k * .6, cx + Math.cos(am) * k * .92, cy - Math.sin(am) * k * .92,
    {w: 3, col: Pyro.tint(mode === 'push' ? 'rust' : 'sea', .9)});
  P.label(mode === 'push' ? 'pushing' : 'aim', cx + Math.cos(am) * k * .74, cy - Math.sin(am) * k * .74 - 14, {size: 18, align: 'center'});
  const changed = pred ? pred.filter((x, i) => x !== s.sign[i]) : [];
  $('read').textContent = `time ${(t / 10).toFixed(1)} s   ${mode}${mode === 'push' ? ` ${left / 10 | 0} s left` : ''}\n` +
    `flipped seams ${flipped(s)} of ${N}   flips so far ${s.count}\n` +
    `wants to roll toward ${row.speed > 0 ? Math.round(heading(row)) + '°' : '(brake)'}` +
    (cloudy ? `\nbends swing ${swing().toFixed(3)} (cloud push back ${board.cloud.restoring})` : '') +
    (pred ? `\ntheory for a push at ${Math.round(aim)}°: ${pred.filter((x, i) => x > 0 && s.sign[i] < 0).length} dents erased (blue rings), ${pred.filter((x, i) => x < 0 && s.sign[i] > 0).length} new (red rings)` : '');
}

let acc = 0, last = performance.now();
function frame(now) {
  acc += Math.min(.5, (now - last) / 1000) * 10 * speed; last = now;
  while (!paused && acc >= 1) {
    acc -= 1;
    if (mode === 'push') { step(V(lastPush)); if (--left <= 0) { mode = 'quiet'; report(); } }
    else step([0, 0]);
  }
  if (paused) acc = 0;
  draw(); requestAnimationFrame(frame);
}
cv.addEventListener('pointerdown', e => {
  const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
  aim = ((Math.atan2(-y, x) * 180 / Math.PI) + 360) % 360;
});
$('push').onclick = () => { if (mode === 'push') return; before = state(); lastPush = aim; mode = 'push'; left = 40; };
$('quiet').onclick = () => { const s0 = state().sign; for (let i = 0; i < 6000; i++) step([0, 0]);
  const n = state().sign.filter((x, k) => x !== s0[k]).length; mode = 'quiet';
  $('log').textContent = `10 minutes of silence: ${n} seams changed\n` + $('log').textContent; };
$('s1').onclick = () => { speed = 1; $('s1').classList.add('on'); $('s10').classList.remove('on'); };
$('s10').onclick = () => { speed = 10; $('s10').classList.add('on'); $('s1').classList.remove('on'); };
$('pause').onclick = () => { paused = !paused; $('pause').textContent = paused ? 'Run' : 'Pause'; };
$('born').onclick = born;
const tissue = on => { cloudy = on; $('cloudy').classList.toggle('on', on); $('plain').classList.toggle('on', !on); $('cloudrow').hidden = !on; born(); };
$('plain').onclick = () => tissue(false);
$('cloudy').onclick = () => tissue(true);
$('restoring').oninput = () => { $('rv').textContent = $('restoring').value; };
$('restoring').onchange = () => born();
born(); requestAnimationFrame(frame);
</script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
