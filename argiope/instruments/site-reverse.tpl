<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="A long bug that turns by bending learns when to walk backwards, taught only by trying both ways from copies of itself.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<link rel="stylesheet" href="../style/pyro.css">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-top:28px}
p{margin:.5em 0}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:72ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:start}
.fig{position:relative;aspect-ratio:2/1.15;min-height:300px;border-radius:10px;overflow:hidden;border:1px solid var(--line)}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
[hidden]{display:none!important}
.readout{border-top:1px solid var(--line);padding-top:8px}
.note{font-size:14px;color:var(--dim)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.text{max-width:78ch}
li{margin:.3em 0}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}}
@media(min-width:861px){.stage .fig{position:sticky;top:10px}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<section class="band">
<div class="wrap">
  <h1>@@AG:fields:h1@@</h1>
  <p class="lede">@@AG:fields:p@@</p>
<details class="cc-fold"><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-2@@</p></details>
  <div class="stage">
    <div class="fig" id="figbox"><canvas id="cv" aria-label="Side-by-side crawler recordings on matched starts"></canvas></div>
    <div class="side">
<div data-material="Two trails">Try loading twice, waiting and reversing.</div><div data-receiver="Forward and geared runs. Head displacement on each axis over 60 frames."></div>
      <div class="row" role="group" aria-label="Recording set">
        <button id="shelf-mode" aria-pressed="true">@@AG:fields:button@@</button>
        <button id="motor-mode" aria-pressed="false">@@AG:fields:button-2@@</button>
      </div>
      <div class="row" role="group" aria-label="Short-pulse controller" id="arms" hidden></div>
      <div class="row" role="group" aria-label="Scene" id="scenes"></div>
      <div class="row"><button id="play" class="on">@@AG:fields:button-3@@</button><button id="restart">@@AG:fields:button-4@@</button><button id="fast">@@AG:fields:button-5@@</button></div>
      <div class="readout" id="ro"></div>
      <p class="note">@@AG:fields:p-3@@ <span id="recording-note"></span></p>
    </div>
  </div>
</div>
</section>
<section class="band" style="padding-top:0">
<div class="wrap text">
<h2>@@AG:fields:h2@@</h2>
<ul>
<li><b>Walking backwards is an operation, not a part.</b> Each leg is mirrored front to back (the same trained legs walk tail first). The gear only flips that mirror. The bending board already follows the tail when it walks backwards, and with the same steer the head swings the same way in both gears. So backing up while still steering gives a three-point turn for free.</li>
<li><b>The trial school.</b> While a bug drives through a scene, every second it's copied. One copy goes on, and six copies back up for 2, 4 or 6 s, straight or still steering, then walk forward. Horizon 14 s. Whichever copy reaches the food sooner by more than 1 s gives the label. No hand rule says when to back up.</li>
<li><b>The gear cell</b> (<code>gear_avg_s1_r</code>, 6 slices: 4 field, 2 part) hears only its own body's senses: its two eyes, how hard it wants to turn, its feelers, its turn rate and its speed. It's run as a mirror pair, so left and right corners are one skill. Averaged links, schooled at 1×–3× density.</li>
<li><b>The ruler: an integrator made by shape.</b> The first cells could not let go. Once they backed up, they kept backing up forever (the same failure as the antenna commit). The fix was a ruler. It's the shelf relay chain (48 slices), ticked once per 16 cm of the bug's own walking and fed its speed sense. A change of direction travels down the chain as the bug walks, so the chain's mean arrow says how far, and which way, it has walked lately. It's the biped's relay timer clocked by distance instead of time. No new part is trained for it.</li>
<li><b>DAgger.</b> Rounds 1–3 let the cells drive (including the ones that latched), and the trials labelled the states the cells really reach. That's 2,828 labels in all, from 182 episodes.</li>
</ul>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-4@@</p>
<div class="scroll"><table>
<tr><th>bug</th><th class="n">crevice</th><th class="n">wedge</th><th class="n">log wall</th><th class="n">open tight turn</th><th class="n">wood arena: food / min, time stuck</th></tr>
<tr><td>forward only (the board today)</td><td class="n">0/24</td><td class="n">0/24</td><td class="n">24/24, 6.9 s</td><td class="n">24/24, 3.6 s</td><td class="n">4.3, 48%</td></tr>
<tr><td>hand back-up rule, 5 s straight (scaffold for comparison, never shipped)</td><td class="n">14/24</td><td class="n">12/24</td><td class="n">24/24, 9.9 s</td><td class="n">24/24, 7.4 s</td><td class="n">5.7, 0.5%</td></tr>
<tr><td><b>gear cell + ruler, seed 1</b> (on the shelf)</td><td class="n"><b>21/24</b></td><td class="n"><b>18/24</b></td><td class="n">24/24, 10.4 s</td><td class="n">24/24, 3.5 s</td><td class="n">5.4, 13%</td></tr>
<tr><td>gear cell + ruler, seed 7</td><td class="n">16/24</td><td class="n">14/24</td><td class="n">24/24, 8.7 s</td><td class="n">24/24, 10.2 s</td><td class="n">5.3, 27%</td></tr>
<tr><td>seed 1 on the newer FOLLOW bend board (the critters toy's; forward only there: 1/24, 0/24)</td><td class="n">15/24</td><td class="n">15/24</td><td class="n">23/24, 9.9 s</td><td class="n">24/24, 1.9 s</td><td class="n">not run</td></tr>
<tr><td>seed 1 fine-tuned on FOLLOW-board labels (held; best of 12 new cells there)</td><td class="n">15/24</td><td class="n">16/24</td><td class="n">24/24, 10.5 s</td><td class="n">24/24, 2.0 s</td><td class="n">5.1, 33% (FOLLOW board; seed 1: 4.9, 26%; forward only 5.0, 48%)</td></tr>
<tr><td>seed 1 at 2× / 3× point density</td><td class="n">15 / 15</td><td class="n">12 / 14</td><td class="n">24 / 23</td><td class="n">24 / 13</td><td class="n">not run</td></tr>
</table></div>
<p><b>Rate over seeds (ruler cells, 8 seeds):</b> 2 of 8 beat the hand rule in both the crevice and the wedge (seeds 1 and 7). 6 of 8 beat forward only there. 2 of 8 still latch into reverse (seeds 2 and 4: 0/24). Held-out label accuracy is 66–79%; a small plain neural net reaches 79–82% on the same labels, so the labels themselves are noisy.</p>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-5@@ <b>tiredness</b> that rises while it doesn't pay off and recovers while the bug does the other one; the bug switches when the current action is clearly more tired. Nothing about crevices anywhere. Fresh starts on the FOLLOW board (the toy's), 24 per scene, wood arena 36 days:</p>
<div class="scroll"><table>
<tr><th>bug</th><th class="n">crevice</th><th class="n">wedge</th><th class="n">log wall</th><th class="n">wood: food / min, stuck</th></tr>
<tr><td>forward only</td><td class="n">1</td><td class="n">0</td><td class="n">3.7 s</td><td class="n">6.5, 39%</td></tr>
<tr><td>hand rule, 5 s straight back-up (yardstick)</td><td class="n"><b>16</b></td><td class="n">15</td><td class="n">7.3 s</td><td class="n"><b>8.3</b>, 9%</td></tr>
<tr><td>trained gear cell (in the toy)</td><td class="n">15</td><td class="n">15</td><td class="n">9.9 s</td><td class="n">6.1, 24%</td></tr>
<tr><td>tired of not seeing the food brighter than lately</td><td class="n">4</td><td class="n">17</td><td class="n">6.6 s</td><td class="n">4.9, 8% (18 days)</td></tr>
<tr><td>the same, tiredness held in shelf up/down counters</td><td class="n">3</td><td class="n"><b>21</b></td><td class="n">6.2 s</td><td class="n">6.3, 23% (18 days)</td></tr>
<tr><td>tired of pushing without moving (backing costs a little)</td><td class="n">2</td><td class="n">16</td><td class="n"><b>4.0 s</b></td><td class="n">7.6, 10%</td></tr>
<tr><td>the same + place habituation (shelf habit part: failing again at the same heading stretches the next back-up)</td><td class="n">6</td><td class="n">15</td><td class="n"><b>4.0 s</b></td><td class="n">7.6, 9%</td></tr>
<tr><td><b>committed back-up from shelf parts</b>: the choice dial is the gear, the effort cell winds it, 6 m of backing carries it home</td><td class="n">9 (+7 of 16 more)</td><td class="n">13 (+11 of 16)</td><td class="n"><b>3.8 s</b></td><td class="n">7.9, 6%</td></tr>
</table></div>
<p><b>Reading:</b> tiredness makes the bug alternate short bouts (2&ndash;3 s) of going on and backing up. That is enough at walls, in wedges and in the wood piles' jams, but a deep crevice needs one long, committed back-up: backing out first makes the food look <i>worse</i>, so the bug tires of backing and walks back in. Two things were needed even to get this far: the pay-off itself must habituate (seeing the same view again doesn't count), and frustration must stretch the next round. The 5 s hand rule wins because it commits. <b>Place habituation</b> (the shelf habit part, links that tire of a repeated place) stretches back-ups where the bug failed before (3.4, 4.1, 8.2 s in one crevice) and triples the crevice escapes (2 &rarr; 6 of 24), but builds too slowly for a 30 s scene. A <b>committed back-up</b> built from shelf parts does better: the decision thread's choice dial is the gear (a hand that holds between ticks), the effort cell (pushing without moving) winds it toward &ldquo;back up&rdquo;, and only backward travel carries it home, so each back-up is a set distance. It is as fast as forward-only at walls, close to the hand rule in the wood piles, and gets out of 16 of 40 crevices (trained gear 27, hand rule 29): it only hears pushing, while the hand rule also backs up when a turn won't come round. Next: a back-up as one committed unit, lengthened by failing again at the same place, or a hold part (the memory bit) set by the switch and released by the counter.</p>
<h2 id="motor-probe">@@AG:fields:h2-4@@</h2>
<p>@@AG:fields:p-6@@</p>
<table>
<tr><th>Controller</th><th class="n">Push recovery</th><th class="n">Turn recovery</th><th class="n">Mean recovery time</th><th class="n">Mean reverse time</th><th class="n">Mean wasted time</th><th class="n">Food reached</th></tr>
<tr><td>Shelf gear</td><td>4/4</td><td>0/32</td><td>9.38 s</td><td>8.29 s</td><td>unscored</td><td>60/72</td></tr>
<tr><td>Fixed pulse</td><td>3/4</td><td>24/32</td><td>3.17 s</td><td>5.79 s</td><td>7.67 s</td><td>36/72</td></tr>
<tr><td>Fading</td><td>3/4</td><td>24/32</td><td>3.83 s</td><td>5.07 s</td><td>7.97 s</td><td>37/72</td></tr>
<tr><td>Dopamine</td><td>3/4</td><td>26/32</td><td>4.00 s</td><td>5.42 s</td><td>7.79 s</td><td>36/72</td></tr>
<tr><td>Both</td><td>3/4</td><td>24/32</td><td>3.69 s</td><td>5.06 s</td><td>8.06 s</td><td>37/72</td></tr>
</table>
<p>@@AG:fields:p-7@@</p>
<p>@@AG:fields:p-8@@ <b>Short-pulse probe</b> above to replay both controllers on the same recorded start.</p>
<h2 id="passive-shortfall">@@AG:fields:h2-5@@</h2>
<p>@@AG:fields:p-9@@</p>
<p>@@AG:fields:p-10@@</p>
<h2 id="reflex-seam">@@AG:fields:h2-6@@</h2>
<p>@@AG:fields:p-11@@</p>
<p>@@AG:fields:p-12@@</p>
<p>@@AG:fields:p-13@@</p>
<h2>@@AG:fields:h2-7@@</h2>
<ul>
<li>Squared-error school: 47–73% label accuracy; one seed always said "back". A loss on the sign only (logistic) plus a density-1 start fixed the learning (79–85%), but 3 of 4 seeds latched in the body.</li>
<li>Longer training windows (6 s, every label in them) did not stop the latching (2 of 4 seeds still latched).</li>
<li>The first cells read "standing still" as "stuck" and backed up for 5 s from every start. The DAgger rounds fixed that.</li>
<li>Retraining on the FOLLOW board (the toy's) did not beat seed 1 there. New labels: on that board backing up never wins in the open and only in 3% of log-wall moments (38% on the old board), so it turns well enough by itself. 8 new seeds and 4 fine-tunes of seed 1: the best ties it (crevice 15, wedge 16 vs 15, 15); one almost never gets stuck in the wood arena (5% vs 26%) but loses half the wedges. A look inside shows why: every scene starts cold, nose to the wall, and the cells learn "touching at a standstill: back up about 6 s", a start-up program rather than a reading of the situation.</li>
<li>Learned how to screen: 12 short runs (20 s of computing) rank the seeds as the 192-run fresh test does and catch latching by step 1,000 of 4,000. Snapshots of one seed swing in and out of latching, so the school now keeps the best screened snapshot.</li>
<li>Open: in the wood arena on the FOLLOW board the gear is stuck 26% of the time instead of 48%, but eats no more than forward only. Next: label moments from walking starts and more wood days; try the two-way counter chain as the ruler; a version for the eye-ring bug.</li>
</ul>
<p class="note">@@AG:fields:p-14@@ <code>library/reverse.py</code> (scenes, trial school, cell, ruler, tests). Log 2026-12-09 08:44 (design) and the results entry. In the <a href="../critters/">critters toy</a>, choose the library bug and set Walk to <b>auto</b>.</p>
</div>
</section>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#figbox"></script>
<script>
(async function () {
const read = async url => {
  const response = await fetch(url);
  if (!response.ok) throw new Error('Could not load ' + url);
  return response.json();
};
const D = await read('days.json');
const cv = document.getElementById('cv'), g = cv.getContext('2d'); let P = Pyro.kit(g);
const NAMES = { pocket: 'crevice', wedge: 'wedge', wall: 'log wall', tight: 'open tight turn' };
const TITLES = { fwd: 'forward only', gear: 'trained gear', shelf: 'shelf gear',
                 fixed: 'fixed pulse', fading: 'fading only', dopamine: 'dopamine only', both: 'both' };
let sc = 0, f = 0, playing = true, speed = 1, last = 0, acc = 0, motor = false, arm = 'fixed';
let probe;
const box = document.getElementById('scenes'), arms = document.getElementById('arms');
const shelfMode = document.getElementById('shelf-mode'), motorMode = document.getElementById('motor-mode');
const readout = document.getElementById('ro');
const activeScene = () => (motor ? probe : D).scenes[sc];
const activeArms = () => motor ? ['shelf', arm] : ['fwd', 'gear'];
const reset = () => { f = 0; acc = 0; };
function pressed(button, selected) {
  button.classList.toggle('on', selected);
  button.setAttribute('aria-pressed', selected);
}
function mark(group, selected) {
  [...group.children].forEach((button, i) => pressed(button, selected === i));
}
function addButton(group, label, action) {
  const button = document.createElement('button');
  button.textContent = label;
  button.onclick = action;
  group.appendChild(button);
}
function showMode(isMotor) {
  motor = isMotor; sc = 0; reset();
  pressed(shelfMode, !motor);
  pressed(motorMode, motor);
  arms.hidden = !motor;
  document.getElementById('recording-note').textContent = motor
    ? 'Python recordings. Both crawlers start forward, then the controllers take over.'
    : 'Bug A, 12 segments, 30 s at most.';
  box.replaceChildren();
  (motor ? probe : D).scenes.forEach((s, i) => {
    const label = motor ? NAMES[s.kind] + (s.stall ? ' · ' + s.stall + ' stall' : '')
      : NAMES[s.kind] + ' ' + (s.seed % 10);
    addButton(box, label, () => { sc = i; reset(); mark(box, i); });
  });
  mark(box, 0);
}
['fixed', 'fading', 'dopamine', 'both'].forEach((key, i) => {
  addButton(arms, TITLES[key], () => { arm = key; reset(); mark(arms, i); });
});
mark(arms, 0);
showMode(false);
shelfMode.onclick = () => showMode(false);
motorMode.disabled = true;
try {
  probe = await read('motor.json');
  motorMode.onclick = () => showMode(true);
  motorMode.disabled = false;
} catch (error) {
  motorMode.textContent = 'Probe recordings unavailable';
  console.error(error);
}
document.getElementById('play').onclick = e => { playing = !playing; e.target.textContent = playing ? 'pause' : 'play'; e.target.classList.toggle('on', playing); };
document.getElementById('restart').onclick = reset;
document.getElementById('fast').onclick = e => { speed = speed === 1 ? 2 : speed === 2 ? 4 : 1; e.target.textContent = 'speed ' + speed + '×'; };
const sceneBounds = new WeakMap();
function bounds(s) {
  if (sceneBounds.has(s)) return sceneBounds.get(s);
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; const add = (x, y) => { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); };
  s.posts.forEach(p => add(p[0], p[1])); add(s.tgt[0], s.tgt[1]);
  for (const r of Object.values(s.runs)) for (const q of r.path) for (let k = 0; k < q.length - 1; k += 2) add(q[k], q[k + 1]);
  const m = 1.5, result = [x0 - m, x1 + m, y0 - m, y1 + m];
  sceneBounds.set(s, result); return result;
}
function lane(s, run, ox, w, h, title) {
  const [x0, x1, y0, y1] = bounds(s), k = Math.min(w / (x1 - x0), (h - 30) / (y1 - y0)), cx = ox + w / 2, cy = 30 + (h - 30) / 2, mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
  const T = (x, y) => [cx + (x - mx) * k, cy - (y - my) * k];
  for (const p of s.posts) { const [a, b] = T(p[0], p[1]); P.ball(a, b, p[2] * k, { wash: 'clay' }); }
  const [tx, ty] = T(s.tgt[0], s.tgt[1]); P.circle(tx, ty, 1.5 * k, { a: 0.35, w: 1 }); P.ball(tx, ty, Math.max(4, 0.35 * k), { wash: 'moss' });
  const i = Math.min(f, run.path.length - 1), q = run.path[i], pts = []; for (let j = 0; j < q.length - 1; j += 2) pts.push(T(q[j], q[j + 1]));
  const trail = []; for (let j = Math.max(0, i - 60); j <= i; j += 3) trail.push(T(run.path[j][0], run.path[j][1])); if (trail.length > 1) P.trail(trail);
  if (q[q.length - 1]) { const t = pts[pts.length - 1]; g.save(); g.fillStyle = Pyro.tint('ember', 0.25); g.beginPath(); g.arc(t[0], t[1], 0.9 * k, 0, 7); g.fill(); g.restore(); }
  P.tube(pts, Math.max(2.5, 0.3 * k)); P.ball(pts[0][0], pts[0][1], Math.max(3, 0.32 * k));
  const done = i >= run.path.length - 1; P.label(title + (done ? (run.eaten ? '  · reached in ' + run.time.toFixed(1) + ' s' : '  · time ended') : (q[q.length - 1] ? '  · backing' : '')), ox + 12, 22);
}
function draw() {
  const r = cv.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1), W = Math.round(r.width * dpr), H = Math.round(r.height * dpr);
  if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; P = Pyro.kit(g); }
  g.setTransform(dpr, 0, 0, dpr, 0, 0); const w = r.width, h = r.height; P.ground(w, h);
  const s = activeScene(), keys = activeArms();
  P.thread([w / 2, 8], [w / 2, h - 8]);
  keys.forEach((key, i) => lane(s, s.runs[key], i * w / 2, w / 2, h, TITLES[key]));
  const t = Math.min(f * 0.1, Math.max(...keys.map(key => s.runs[key].time)));
  const heading = motor ? `<b>${NAMES[s.kind]}</b> · bug ${s.bug} · seed ${s.seed} · ${t.toFixed(1)} s`
    + (s.release === null ? '' : `<br>Controller release at ${s.release.toFixed(1)} s`)
    : `<b>${NAMES[s.kind]}</b> · ${t.toFixed(1)} s`;
  const lines = keys.map(key => {
    const run = s.runs[key];
    const food = run.eaten ? 'food reached in ' + run.time.toFixed(2) + ' s' : 'food not reached';
    if (!motor) return `${TITLES[key]} · ${food} · ${(100 * run.rev).toFixed(0)}% in reverse`;
    const recovery = s.stall ? (run.recovery === null ? 'stall recovery not recorded'
      : `motor recovery ${run.recovery.toFixed(1)} s after release`) : 'no initial stall';
    return `${TITLES[key]} · ${recovery} · ${run.reverse.toFixed(2)} s in reverse across ${run.bouts} bouts · ${food}`;
  });
  const result = [heading, ...lines].join('<br>');
  if (result !== displayed) { readout.innerHTML = result; displayed = result; }
}
let displayed = '';
function frame(ts) {
  const s = activeScene(), n = Math.max(...activeArms().map(key => s.runs[key].path.length));
  if (playing) { acc += Math.min(100, ts - (last || ts)) * speed; while (acc >= 100) { acc -= 100; f++; } if (f > n + 15) f = 0; }
  last = ts; draw(); requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
})().catch(error => {
  document.getElementById('ro').textContent = 'Recordings unavailable';
  console.error(error);
});
</script>
</body>
</html>
