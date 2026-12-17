<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Feelers swept by the bug's own walking clock, a stack of small trained parts that commit to one turn, and what it does in a wood-pile arena.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
/* Same look as docs/tm/: pale wood ground, sepia ink, ember for the touch. The picture shows the real fields of trained skin 1. */
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c);--ash:light-dark(#2f5f8a,#86b6e3);--ok:light-dark(#4d6b1f,#a9cf6a)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px)}
p{margin:.5em 0}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:70ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:stretch}
.fig{position:relative;min-height:440px;background:var(--panel);border:1px solid var(--line);border-radius:10px}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}
button,select{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
input[type=range]{accent-color:var(--ember);width:180px}
.readout{border-top:1px solid var(--line);padding-top:8px;font-size:16px}
.big{font-family:Alegreya,Georgia,serif;font-size:30px;line-height:1.1}
.verdict{font-family:Alegreya,Georgia,serif;font-size:21px}
.note{font-size:14px;color:var(--dim)}
.legend{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:14px;color:var(--dim);margin-top:8px}
.sw{display:inline-block;width:12px;height:12px;border-radius:50%;vertical-align:-1px;margin-right:5px}
.lamp{display:inline-block;width:22px;height:22px;border-radius:50%;border:2px solid var(--ink);vertical-align:-4px;margin-left:8px;background:transparent}
.lamp.on{background:var(--ember);box-shadow:0 0 14px var(--ember)}
[hidden]{display:none!important}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
li.fail::marker{content:'✗  '}li.mix::marker{content:'~  '}
.rules{font:14px/1.5 ui-monospace,Menlo,Consolas,monospace;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:8px 10px;white-space:pre;overflow-x:auto}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}.fig{min-height:360px}}
@media(min-width:861px){.stage .fig{position:sticky;top:10px;align-self:start}}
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
    <div class="fig"><canvas id="cv" aria-label="Top view of the wood-pile arena: the bug, its feelers, the wood and the food"></canvas></div>
    <div class="side">
<div data-material="Two feelers">Try loading twice, waiting and reversing.</div><div data-receiver="Peak left and right touch and steering over the last 120 frames."></div>
      <div class="row" id="arms"></div>
      <div class="row" id="worlds"><span>World</span></div>
      <div class="row"><button id="play" class="on">@@AG:fields:button@@</button><button id="view">@@AG:fields:button-2@@</button><label for="spd">@@AG:fields:label@@</label><input type="range" id="spd" min="1" max="8" value="@@AG:initial:spd@@"><input type="range" id="tt" min="0" max="749" value="@@AG:initial:tt@@" aria-label="Time in the day"></div>
      <div class="readout"><div class="big" id="r1"></div><div class="note" id="r2"></div><div class="verdict" id="r3"></div></div>
      <div class="legend"><span><i class="sw" style="background:var(--ember)"></i>feeler touching (thicker = nearer the base)</span><span><i class="sw" style="background:var(--ash)"></i>committed turn (arc at the head)</span><span><i class="sw" style="background:var(--ok)"></i>food</span></div>
      <p class="note">@@AG:fields:p-3@@</p>
    </div>
  </div>
</div>
</section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2@@</h2>
  <svg viewBox="0 0 860 170" role="img" aria-label="Board: feelers swept by the clock, touch arrows, mean and mirror join, hold, commit, override, cord" style="width:100%;height:auto;margin:12px 0">
    <g font-family="Alegreya Sans, sans-serif" font-size="15" fill="currentColor">
      <g fill="none" stroke="currentColor" stroke-width="1.6">
        <rect x="10" y="20" width="120" height="56" rx="8"/><rect x="10" y="100" width="120" height="56" rx="8" stroke-dasharray="4 3"/>
        <rect x="170" y="56" width="120" height="56" rx="8" stroke-dasharray="4 3"/>
        <rect x="330" y="56" width="110" height="56" rx="8"/><rect x="480" y="56" width="110" height="56" rx="8" stroke-dasharray="1 4" stroke-width="2.4"/><rect x="630" y="56" width="110" height="56" rx="8"/>
        <path d="M130,48 L170,74 M130,128 L170,94 M290,84 H330 M440,84 H480 M590,84 H630 M740,84 H790 M685,20 V56"/>
      </g>
      <text x="70" y="44" text-anchor="middle">clock ring</text><text x="70" y="64" text-anchor="middle" font-size="13">(shelf, the gait's own)</text>
      <text x="70" y="124" text-anchor="middle">two feelers</text><text x="70" y="144" text-anchor="middle" font-size="13">sweep +-0.8 rad</text>
      <text x="230" y="80" text-anchor="middle">touch arrows</text><text x="230" y="100" text-anchor="middle" font-size="13">mean + mirror join</text>
      <text x="385" y="80" text-anchor="middle">HOLD</text><text x="385" y="100" text-anchor="middle" font-size="13">trained, new</text>
      <text x="535" y="80" text-anchor="middle">commit</text><text x="535" y="100" text-anchor="middle" font-size="13">hand rule (yet)</text>
      <text x="685" y="80" text-anchor="middle">OVERRIDE</text><text x="685" y="100" text-anchor="middle" font-size="13">trained, new</text>
      <text x="685" y="14" text-anchor="middle" font-size="13">seek steer (eyes)</text><text x="820" y="88" text-anchor="middle">cord</text>
    </g></svg>
  <p>@@AG:fields:p-4@@</p>
  <ul>
    <li><b>Scan.</b> Each feeler's angle is &plusmn;0.5 rad + 0.8 &times; the clock. Both feelers swing left together, then right, about 3 times a second. The clock is the ring that already drives the gait, so the scan needs no new part.</li>
    <li><b>Where along, at which angle.</b> A feeler reports 1 &minus; (distance to the first contact) / (its length): 1 at the base, 0 at the tip. That fraction is written as an arrow pointing the way the feeler points now. The part therefore hears where round the head the touch is, and the same reading works for a 1 m or a 2 m feeler.</li>
    <li><b>Hold</b> (new school): keeps a fading memory of the touch (each tick the held value is the larger of the new touch and 0.97 &times; the old one). Trained alone on made-up touch signals.</li>
    <li><b>Commit</b>: at the first touch, pick the turn away from the side of the touch, then keep that turn while the hold lasts. This is the step that matters, and the one no school has learned yet (see below).</li>
    <li><b>Override</b> (new school): steer = clip(seek steer + 2 &times; held turn). A strong held turn wins whatever the eyes say, and steering goes back to the eyes when it fades. Trained alone on made-up signals.</li>
    <li>Hold and override are <b>mirror pairs</b> (the part and its mirror image, as in the bearing eye), so they have no left or right bias by construction. They were trained with averaged links at a mix of point densities (&frac12;&times; to 3&times;).</li>
  </ul>
</div></section>
<section class="band" id="results"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2-2@@</h2>
  <div id="restable"><p>@@AG:fields:p-5@@ <b>fresh worlds</b> that were not used while the parts were designed: 8 seed mixes of the bug &times; 8 wood-pile worlds = 64 days of 60 s per row, the same 64 days for every row. "Stuck" is the share of 5 s windows in which the head moved less than 0.3 m. "Better than none" is the share of the 64 days in which the row ate more than the same bug with no antenna on the same day.</p>
  <div class="scroll"><table>
    <tr><th>Antenna</th><th>Food in 60 s (95% interval)</th><th>Stuck</th><th>Better than none / worse</th></tr>
    <tr><td>None</td><td class="n">4.0 (3.3–4.7)</td><td class="n">61%</td><td class="n">–</td></tr>
    <tr><td>Shelf antenna v3, fixed feelers (seeds 1 / 2 / 3)</td><td class="n">5.6 / 7.3 / 6.6</td><td class="n">47 / 28 / 34%</td><td class="n">34–62% / 11–12%</td></tr>
    <tr><td>Hand rule of v3's teacher (weak turn, no commit)</td><td class="n">7.6 (6.7–8.5)</td><td class="n">24%</td><td class="n">70% / 12%</td></tr>
    <tr><td>Scanning feelers, no commit (turn read afresh each tick)</td><td class="n">5.7 (4.9–6.6)</td><td class="n">48%</td><td class="n">23% / 5%</td></tr>
    <tr><td><b>Scanning board</b>, trained hold + override, hand commit (parts sets 1 / 2 / 3)</td><td class="n"><b>11.8 / 12.6 / 10.8</b></td><td class="n"><b>2 / 5 / 2%</b></td><td class="n">95–100% / 0–2%</td></tr>
    <tr><td>The same board with fixed feelers (set 1)</td><td class="n">11.9 (11.1–12.7)</td><td class="n">4%</td><td class="n">100% / 0%</td></tr>
    <tr><td>The board with every part a hand rule, scanning / fixed</td><td class="n">10.2 / 10.0</td><td class="n">10 / 10%</td><td class="n">88–89% / 0–9%</td></tr>
    <tr><td>Board set 1, feelers swinging in mirror (open and close)</td><td class="n">10.8</td><td class="n">5%</td><td class="n">95% / 3%</td></tr>
    <tr><td>Board set 1, feelers 1 m / 2 m (trained reading at 1.5 m)</td><td class="n">9.7 / 11.3</td><td class="n">17 / 7%</td><td class="n">81–100% / 0–8%</td></tr>
    <tr><td>Board set 1, parts at ½× / 2× point density</td><td class="n">9.3 / 11.3</td><td class="n">12 / 6%</td><td class="n">81–98% / 0–16%</td></tr>
  </table></div>
  <p><b>What this says.</b> Committing to one turn is what gets the bug out of the wood: the board triples the food of a bug with no antenna and nearly never stalls. The scan itself adds nothing in this arena. With the commit, scanning and fixed feelers tie (11.8 against 11.9). Without the commit, scanning is worse than useless: the turn flips with every sweep and the bug stalls about half the time. The pivot is cheap, since it rides on the gait clock, and it is in place for the next step: reading a bearing of obstacles round the head. The trained board beats the all-hand board (11.8 against 10.2), probably because the trained hold and override are a little softer and slower than their rules. That is one comparison, not a finding.</p>
  <p class="note">@@AG:fields:p-6@@ &times; @@AG:fields:p-7@@&plusmn;@@AG:fields:p-8@@ <a href="../catalog/">parts shelves</a>.</p></div>
</div></section>
<section class="band" id="fails"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2-3@@</h2>
  <ul>
    <li class="fail"><b>The commit part did not learn.</b> Its job is to pick a side at the first touch, keep turning that way while the touch lasts, ignore the side flipping as the feelers sweep, and let go when the touch is gone. 11 designs failed: plain, side only, short or long holds, a gentler learning rate, the held strength given as an input, two input slices, a bigger cell, easy episodes first, and 8,000 steps on 3 seeds. The best plateau is RMSE 0.30–0.34, against a bar of 0.10. On the board, the best trained commit (one seed, development worlds) leaves the bug as stuck as no antenna: 48% against 44%. A trace shows what the parts can do: they hold a side forever, and switch when a new strong touch comes. They cannot do both, holding through a flip and then letting go. A latch needs a memory with a reset. The next shape to try is the ring memory bit from <code>ribbon/PLAN_basic_volumes.md</code>.</li>
    <li class="fail"><b>One antenna cell trained end to end on arena recordings</b> (feeler arrows and seek steer in, the board's steer out) failed in 2 of 2 seeds (RMSE 0.62–0.68). Splitting the job into small schools got 2 of 3 skills trained. One big school got none.</li>
    <li class="fail"><b>Override as a product</b>, steer &times; (1 &minus; |turn|) + turn, missed its bar (0.17). As a saturating sum it met it in 3 of 3. Volumes add well and multiply badly, as the flat multiplier showed.</li>
    <li class="mix"><b>Targets one tick late.</b> Every port join costs a tick. Scored against the rule one tick late, the override's error falls from 0.17 to 0.07. The schools now use that target, as the v3 parts did.</li>
  </ul>
</div></section>
<section class="band" id="ring-handoff"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-9@@</p>
  <p>@@AG:fields:p-10@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-12/0036-antenna-close-read-still-misses-opposite.md">Replay measurements</a></p>
</div></section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2-5@@</h2>
  <div class="rules">ARM=none DECAY=0.97 W0=900000 MIXES=8 WORLDS=8 python library/antscan.py arena
ARM=board:hand:override_avg_s1:hold=hold_d97_avg_s1 DECAY=0.97 W0=900000 MIXES=8 WORLDS=8 python library/antscan.py arena
JOB=hold SEED=1 DECAY=0.97 LR=0.003 VTAG=_d97 python library/commit.py
JOB=override SEED=1 python library/commit.py
DECAY=0.97 python library/antscan_export.py    # this page's days</div>
  <p class="note">@@AG:fields:p-11@@ <a href="../critters/">critters toy</a>: choose the Library bug, then Scan s1, s2 or s3. There the board runs in JavaScript and matches Python to within 4e-6 over 3,000 ticks of recorded inputs (3 of 3; <code>walk/web/scan_test.js</code>). In the toy the committed turn is drawn as a blue arc at the head. It has not been scored in the toy yet.</p>
</div></section>
<section class="band" id="ring-commit"><div class="wrap">
  <h2>@@AG:fields:h2-6@@</h2>
  <p>@@AG:fields:p-12@@</p>
  <table>
    <caption>Nine matched 60-second wood-pile trials per arm</caption>
    <tr><th scope="col">Turn memory</th><th scope="col">Food per day</th><th scope="col">Stuck time</th></tr>
    <tr><th scope="row">Handwritten</th><td>9.89</td><td>2.0%</td></tr>
    <tr><th scope="row">Exact memory with a five-tick pause</th><td>9.00</td><td>1.0%</td></tr>
    <tr><th scope="row">Shelf ring with the same pause</th><td>8.11</td><td>1.0%</td></tr>
    <tr><th scope="row">Direction read afresh</th><td>5.67</td><td>36.4%</td></tr>
  </table>
  <p>@@AG:fields:p-13@@</p>
</div></section>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script>
const $ = id => document.getElementById(id), cv = $('cv'), ctx = cv.getContext('2d');
const probe = document.createElement('i'); probe.style.display = 'none'; document.body.appendChild(probe);
const css = v => { probe.style.color = `var(${v})`; return getComputedStyle(probe).color; };   // resolves light-dark() for the canvas
let D = null, wi = 0, ai = 2, t = 0, playing = true, acc = 0, whole = false;
fetch('days.json').then(r => r.json()).then(d => { D = d; setup(); requestAnimationFrame(loop); });
function setup() {
  $('arms').innerHTML = ''; D.worlds[0].arms.forEach((a, i) => { const b = document.createElement('button'); b.textContent = a.label; b.className = i === ai ? 'on' : ''; b.onclick = () => { ai = i; t = 0; mark(); }; $('arms').appendChild(b); });
  D.worlds.forEach((w, i) => { const b = document.createElement('button'); b.textContent = i + 1; b.dataset.w = i; b.className = i === wi ? 'on' : ''; b.onclick = () => { wi = i; t = 0; mark(); }; $('worlds').appendChild(b); });
  $('play').onclick = () => { playing = !playing; $('play').textContent = playing ? 'Pause' : 'Play'; $('play').className = playing ? 'on' : ''; };
  $('tt').oninput = () => { t = +$('tt').value; };
  $('view').onclick = () => { whole = !whole; $('view').textContent = whole ? 'Follow the bug' : 'Whole arena'; };
}
function mark() { [...$('arms').children].forEach((b, i) => b.className = i === ai ? 'on' : ''); [...$('worlds').querySelectorAll('button')].forEach((b, i) => b.className = i === wi ? 'on' : ''); }
function loop() {
  const A = D.worlds[wi].arms[ai], n = A.f.length;
  if (playing) { acc += +$('spd').value / 2; while (acc >= 1) { acc -= 1; t = (t + 1) % n; } }
  $('tt').max = n - 1; $('tt').value = t; draw(); requestAnimationFrame(loop);
}
function draw() {
  const W = D.worlds[wi], A = W.arms[ai], fr = A.f[t], dpr = window.devicePixelRatio || 1, w = cv.clientWidth, h = cv.clientHeight;
  if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
  const cx = whole ? 0 : fr[0], cy = whole ? 0 : fr[1], s = Math.min(w, h) / (whole ? 44 : 14), X = x => w / 2 + (x - cx) * s, Y = y => h / 2 - (y - cy) * s, ink = css('--ink'), dim = css('--dim'), ember = css('--ember'), ash = css('--ash'), ok = css('--ok'), line = css('--line');
  ctx.strokeStyle = line; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(X(0), Y(0), 20 * s, 0, 2 * Math.PI); ctx.stroke();
  ctx.fillStyle = dim; ctx.globalAlpha = 0.55; for (const [x, y, r] of W.posts) { ctx.beginPath(); ctx.arc(X(x), Y(y), r * s, 0, 2 * Math.PI); ctx.fill(); } ctx.globalAlpha = 1;
  let food = A.food0; for (const [i, f] of A.food_events) if (i <= t) food = f;
  ctx.fillStyle = ok; for (const [x, y] of food) { ctx.beginPath(); ctx.arc(X(x), Y(y), 0.35 * s, 0, 2 * Math.PI); ctx.fill(); }
  ctx.strokeStyle = ink; for (let k = Math.max(1, t - 120); k <= t; k++) { ctx.globalAlpha = 0.5 * (1 - (t - k) / 120); ctx.beginPath(); ctx.moveTo(X(A.f[k - 1][0]), Y(A.f[k - 1][1])); ctx.lineTo(X(A.f[k][0]), Y(A.f[k][1])); ctx.stroke(); } ctx.globalAlpha = 1;
  const [hx, hy, th, ph, tc, st, cs, dd, hp] = fr;
  HyperReceiver.sample(()=>{const rows=A.f.slice(Math.max(0,t-119),t+1);return [0,1,2].map(i=>HyperReceiver.peak(rows.map(q=>i===2?q[5]:q[4][i])));});
  ctx.fillStyle = ink; for (const [x, y] of cs) { ctx.beginPath(); ctx.ellipse(X(x), Y(y), 0.42 * s, 0.42 * s, 0, 0, 2 * Math.PI); ctx.fill(); }
  const fixed = A.arm === 'v3s1', L = D.flen;
  if (A.arm !== 'none') for (let k = 0; k < 2; k++) { const a = th + ph[k], v = tc[k]; ctx.strokeStyle = v > 0 ? ember : ink; ctx.lineWidth = 1.2 + 4 * v;
    ctx.beginPath(); ctx.moveTo(X(hx), Y(hy)); ctx.lineTo(X(hx + L * Math.cos(a)), Y(hy + L * Math.sin(a))); ctx.stroke(); }
  if (dd) { ctx.strokeStyle = ash; ctx.lineWidth = 3; ctx.beginPath(); const r = 1.1 * s, a0 = -th; ctx.arc(X(hx), Y(hy), r, dd > 0 ? a0 - 1.2 : a0, dd > 0 ? a0 : a0 + 1.2); ctx.stroke(); }
  ctx.lineWidth = 1;
  const eaten = A.food_events.filter(([i]) => i <= t).length;
  $('r1').textContent = `${(t * D.dt).toFixed(1)} s · ${eaten} eaten`;
  $('r2').textContent = `whole day: ${A.eaten} eaten, stuck ${Math.round(100 * A.stuck)}% of 5 s windows · steer ${st >= 0 ? '+' : ''}${st.toFixed(2)}` + (A.arm.startsWith('board') ? ` · held touch ${hp.toFixed(2)}` : '');
  $('r3').textContent = dd ? `committed: turning ${dd > 0 ? 'left' : 'right'}` : (Math.max(...tc) > 0 ? 'touching' : '');
}
</script>
<script src="../style/pin.js" data-pin=".stage .fig"></script>
</body>
</html>
