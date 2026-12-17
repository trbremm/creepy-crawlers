<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="A fly-style eye built from small schools. A forward cell predicts the flow the bug's own turn will cause (an efference copy), an inverse cell finds the turn that causes a wanted flow. Live replay of the Python runs in a turning drum.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-top:22px}
p{margin:.5em 0;max-width:72ch}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:72ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:start}
.fig{position:relative;aspect-ratio:1/1;max-height:82vh;background:#ead6ab;border:1px solid var(--line);border-radius:10px;overflow:hidden}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
.readout{border-top:1px solid var(--line);padding-top:8px}
.big{font-family:Alegreya,Georgia,serif;font-size:26px;line-height:1.15}
.note{font-size:14px;color:var(--dim)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.honest{margin:12px 0;padding:10px 14px;border-left:3px solid var(--dim);background:var(--panel);max-width:72ch}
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
<details class="cc-fold"><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-2@@ <b>forward</b> cell learns "if I turn like this, I will see that". An <b>inverse</b> cell learns "to see that, I should turn like this". The forward cell is the inverse cell's only teacher.</p></details>
  <div class="stage">
    <div class="fig" id="stageBox"><canvas id="cv" aria-label="A bug seen from above in the middle of a drum. The drum's twelve facets of light and dark, as the bug's eye saw them, are drawn round it. Below are three traces: the eye's flow, the copy's prediction and what is left, and the command against the bug's own turn."></canvas></div>
    <div class="side">
      <h3>@@AG:fields:h3@@</h3>
      <p class="note">@@AG:fields:p-3@@</p>
      <div class="row"><span>Bug</span><button data-a="none">@@AG:fields:button@@</button><button data-a="raw">@@AG:fields:button-2@@</button><button data-a="copy" class="on">@@AG:fields:button-3@@</button><button data-a="copy_mirror">@@AG:fields:button-4@@</button></div>
      <div class="row"><span>Drum</span><button data-b="0" class="on">@@AG:fields:button-5@@</button><button data-b="1">@@AG:fields:button-6@@</button><button data-b="2">@@AG:fields:button-7@@</button></div>
      <div class="row"><span>Speed</span><button data-v="0.5">@@AG:fields:button-8@@</button><button data-v="1" class="on">@@AG:fields:button-9@@</button><button data-v="3">@@AG:fields:button-10@@</button><button id="pause">@@AG:fields:button-11@@</button><button id="restart">@@AG:fields:button-12@@</button></div>
      <div class="readout"><div class="big" id="r1"></div><div class="note" id="r2"></div></div>
      <p class="note">@@AG:fields:p-4@@<code>vision/optomotor.py</code>, <code>EXPORT=docs/flyvision/traces.json</code>). The facets are the twelve brightnesses the eye saw on that tick. Seed 1 forward and inverse cells, eye density 2×.</p>
    </div>
  </div>
</div>
</section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2@@</h2>
  <p>@@AG:fields:p-5@@</p>
  <div class="scroll"><table>
  <tr><th>Rung</th><th>Job</th><th>Status</th></tr>
  <tr><td>1. Lamina</td><td>each column reports its change in light</td><td>✓ on the shelf (12-08, <code>glam_s*</code>)</td></tr>
  <tr><td>2. Medulla</td><td>neighbour columns compared after a delay: which way does the world slide?</td><td>✓ on the shelf (12-08, <code>gmed_port_s*</code>), about 0.9 direction right at 2×</td></tr>
  <tr><td>3. Forward cell</td><td>own command → the flow it will cause (efference copy)</td><td>✓ 12-12, 3 of 3 seeds</td></tr>
  <tr><td>4. Inverse cell</td><td>wanted flow → the command that causes it</td><td>✓ 12-12, 3 of 3 seeds</td></tr>
  <tr><td>4c. Steadying cell</td><td>a reflex schooled in a dream: the forward cell plays the world, the eye's real wander is the noise</td><td>~ 12-12 lead: quiet, not steadier</td></tr>
  <tr><td>0–2b. A quieter eye</td><td>a still scene must read zero motion: adapting lamina, medulla schooled on still scenes, adapting photoreceptor front</td><td>~ 12-12: leads; a cleaner eye did not steady the bug</td></tr>
  <tr><td>2c. Speed constancy</td><td>the same turn must read the same on any texture (today it varies by 70%)</td><td>~ 12-12: a template fit and a moire memory both measure it (moire 0.84–0.93); neither steadies better</td></tr>
  <tr><td>5. Figure from flow</td><td>local flow minus the world's own flow pops out anything moving on its own</td><td>✗ 5a: the eye’s columns cannot tell local speed from local texture (3 seeds, hand detector too). Opposite direction: also fails (12 schools). The lamina's one-tick code drops local direction; a slower code brings part of it back (0.64-0.65 vs 0.56 on matched scenes, reframed by Codex), but no medulla reads it out: 15 one-layer schools ≤ 0.63, 6 two-layer (delay+compare) ≤ 0.59. With a hand two-point detector the bug turns to it only 20-27% (perfect locator 100%). <b>Paused</b> by the owner (12-13): this eye's limit</td></tr>
  <tr><td>5½. Copy in flight</td><td>the flying fly&rsquo;s eye also sees its own pitching and rolling; a copy of its commands must take that out</td><td>~ 12-13: the shelf lag cell works as the copy once shrunk; its size is still set by hand</td></tr>
  <tr><td>6. Feature cells</td><td>looming, small moving target, dark bar, each steering a behaviour</td><td>later</td></tr>
  <tr><td>7. Consequence</td><td>plastic links that tie a seen pattern to what followed it (pain, food)</td><td>later</td></tr>
  </table></div>
  <h2 id="results">@@AG:fields:h2-2@@</h2>
  <p><b>Forward cell.</b> The cell is a shelf-format part, warm-started from the shelf relay (a delay line), and schooled by babbling in a still drum. The frozen eye's own report is the target. The first try joined the command straight in, and all 3 seeds learned only the mean, because a relay cannot flip a sign. A <b>half-turn join</b> at the input fixed it. That join is a geometric operation, and it says what the fly must know: turning left slides the world right. On fresh drums the cell matches the eye's report as well as the best hand-fitted linear filter, at every density from ½× to 3×.</p>
  <div class="scroll"><table>
  <tr><th>Fresh drums, eye s1 at 2×</th><th class="n">seed 1</th><th class="n">seed 2</th><th class="n">seed 3</th></tr>
  <tr><td>prediction vs eye, cell at ½× / 1× / 2× / 3×</td><td class="n">0.78 0.78 0.77 0.77</td><td class="n">0.78 0.77 0.77 0.77</td><td class="n">0.78 0.78 0.78 0.78</td></tr>
  <tr><td>hand linear filter (scaffold reference)</td><td class="n" colspan="3">0.78</td></tr>
  <tr><td>world's turn seen: raw eye → after removing the prediction (1×)</td><td class="n">0.45 → 0.66</td><td class="n">0.45 → 0.65</td><td class="n">0.45 → 0.66</td></tr>
  <tr><td>own turn still in the residual (raw eye 0.62), cell at ½× / 1× / 2× / 3×</td><td class="n">−0.14 0.02 0.09 0.14</td><td class="n">−0.24 0.10 0.14 0.21</td><td class="n">−0.37 −0.10 −0.10 0.00</td></tr>
  </table></div>
  <p><b>Inverse cell.</b> It is schooled only through the frozen forward cell: its command, run through the forward cell, must give the wanted flow. In the real drum with the real eye, the eye then sees the wanted flow with a correlation of 0.67 to 0.88 (3 of 3 seeds, eyes s1 at 1×–3× and s5 at 2×, cells at ½× to 3×). The eye sees it 8 to 11 ticks after it is asked for, later than the 6 ticks the school aimed at. It can also <b>mimic</b>: shown a flow pattern the eye recorded while the drum turned by itself, the bug turns so as to see the same pattern again (0.56 to 0.84).</p>
  <p><b>The drum board</b> (eye 2×, cells 2×, 48 drums per arm, 3 seeds):</p>
  <div class="scroll"><table>
  <tr><th>Bug</th><th class="n">slip while drum turns (drum 0.12)</th><th class="n">own turn achieved / wanted</th></tr>
  <tr><td>no reflex</td><td class="n">0.12</td><td class="n">1.00</td></tr>
  <tr><td>reflex, no copy</td><td class="n">0.09 – 0.10</td><td class="n">0.62 – 0.70</td></tr>
  <tr><td><b>reflex + learned copy</b></td><td class="n">0.09 – 0.11</td><td class="n"><b>0.93 – 1.05</b></td></tr>
  <tr><td>reflex + hand filter copy</td><td class="n">0.09 – 0.13</td><td class="n">1.06 – 1.17</td></tr>
  <tr><td>copy, eye upside down</td><td class="n">0.25 – 0.40</td><td class="n">3.0 – 4.6 (runaway)</td></tr>
  </table></div>
  <p>@@AG:fields:p-6@@</p>
  <div class="honest"><b>What is weak.</b> The reflex steadies the view only a little: slip drops from 0.12 to about 0.09. The loop is about 10 ticks late (eye 3–5, body 3, cells 4), and the drum changes speed every 30–60 ticks. A gain of 2 makes the plain reflex oscillate. The own turn also leaks back into the residual a little when the cells run at ½× or 3×, because the predicted size shifts with density while its shape does not. All of this is in a 1-D drum with a 12-facet eye. A robot camera would need a 2-D version and the light-adapting rung, which is still missing.</div>
  <h2 id="steady">@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-7@@</p>
  <p>@@AG:fields:p-8@@ <b>steadying cell</b> where the reflex lives: in the closed loop, tick by tick, with the copy. It practised in a <b>dream</b>. The frozen forward cell played the eye and body, and the noise was the real eye's own wander in a still drum. That is the two-way route used for practice: what the bug learned by babbling becomes the world it rehearses in. Then it was tested in the real drum on fresh textures.</p>
  <div class="scroll"><table>
  <tr><th>Eye 2×, cells 2×, 3 seeds</th><th class="n">slip (share of the drum)</th><th class="n">wobble in a still drum</th><th class="n">own turn kept</th></tr>
  <tr><td>inverse cell as the reflex (before)</td><td class="n">0.79 – 0.97</td><td class="n">0.048 – 0.082</td><td class="n">1.03 – 1.15</td></tr>
  <tr><td><b>steadying cell, schooled in the dream</b></td><td class="n">0.80 – 0.84</td><td class="n"><b>0.016 – 0.021</b></td><td class="n">0.96 – 1.06</td></tr>
  <tr><td>hand leaky integrator, tuned on the real drum (scaffold bar)</td><td class="n">0.70 – 0.75</td><td class="n">0.044 – 0.059</td><td class="n">1.03 – 1.26</td></tr>
  </table></div>
  <p>@@AG:fields:p-9@@ <b>the eye reports motion when nothing moves.</b> A still texture gives a steady false turn of up to 0.15, while a real drum turn of 0.2 gives 0.27. No reflex can tell those apart. With a light-adapting filter in front of the eye, the false motion falls from 0.051 to 0.017 (spread across 48 textures), and the real signal stays at 0.23. So the ladder goes back to its first rung: <b>light adaptation</b>, schooled next, with that hand filter as the scaffold to beat.</p>
  <div class="honest"><b>What this rests on.</b> 3 seeds per cell, fresh drums, eyes s1 (1×, 2×, 3×) and s5. The false-motion probe and the hand filter are one eye and 48 drums each. It is still a 1-D drum. The steadying cell is a lead in the verification pool, not a shelf part.</div>
  <h2 id="quiet">@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-10@@ <b>adapting lamina</b> changed nothing: its output was already near zero for a still scene. A <b>medulla schooled on still scenes</b> cut the false motion by a quarter to a third (0.049 → 0.030 at 2×, sd across 48 textures) and kept its motion skill (0.92–0.93 direction right). An <b>adapting photoreceptor ring</b> in front of the eye removed the false motion (0.006–0.015) but passed only a third of the real signal, and it did not adapt to dim light. The hand Weber filter it learned from remains the bar (false 0.014, signal kept in dim light).</p>
  <p>@@AG:fields:p-11@@ <b>Steadying did not improve</b> in any arm, in 3 of 3 seeds (hand 0.76–0.91 of the drum, steadying cell 0.84–0.88). So the reading above was wrong: the false motion is real, but it is not what limits the reflex.</p>
  <p>@@AG:fields:p-12@@ <b>the eye's report of the same turn varies by about 70% from one texture to the next</b> (64 textures at a held turn; not explained by contrast). Motion detectors built by comparing neighbours over a delay report how fast the light flickers, not how fast the world turns, so a fine texture reads faster than a coarse one at the same speed. Then the forward cell can only predict the average, which is why it is stuck near 0.75 like the hand filter, and every reflex is the wrong size for most textures. The next rung is <b>speed constancy</b>. One candidate fits the ladder's core: the bug's own turns, whose size it knows from the copy, can tell it how loud the current texture is.</p>
  <div class="honest"><b>What this rests on.</b> 3 seeds per school and per chain, 48–64 fresh drums per probe, eye s1 (and s5, s6 medullas for the still school). The texture spread is one probe on one eye (the clean eye gives 73%). It is still a 1-D drum. None of today's eye parts goes on the shelf.</div>
  <h2 id="template">@@AG:fields:h2-5@@</h2>
  <p>@@AG:fields:p-13@@</p>
  <p>@@AG:fields:p-14@@</p>
  <h2 id="moire">@@AG:fields:h2-6@@</h2>
  <p>@@AG:fields:p-15@@</p>
  <p>@@AG:fields:p-16@@ <b>speed reader</b>, something figure from flow and a robot camera will need.</p>
  <h2 id="figure">@@AG:fields:h2-7@@</h2>
  <p>@@AG:fields:p-17@@</p>
  <p>@@AG:fields:p-18@@ <i>opposite</i> way to the world.</p>
  <p><b>Opposite direction (12-13, later that night).</b> Direction does survive texture, and it fixes the false alarm: the camouflaged thing is no longer “found” (0.20–0.26, chance 0.25). But the eye does not know which way the small thing moves: the column under it has the right direction only 0.58–0.62 of the time, while a hand detector that compares just two neighbours gets 0.73–0.80. Six medullas schooled on direction alone (3 from the shelf, 3 from scratch) did no better, 0.45–0.61. I first read this as the medulla pooling two or three columns. <b>That was wrong:</b> a medulla with a shorter reach (6 schools) and a sharper lamina (3 schools) did no better, and a perfect, hand-computed version of the lamina's own code scores the same 0.57–0.59. The loss is in what the lamina reports, the change since the last tick, which keeps the image's flicker noise and throws away the steady pattern that a two-point motion detector compares. Over the whole eye the noise averages out, so turning works; under one small column it does not. Smoothing that change over three ticks brings the hand detector back to 0.67–0.71.</p>
  <p><b>Which way did it go?</b> We told a hand-built motion detector where to look. It read direction better when the first layer of the eye compared brightness with its recent average. In the first test all three seeds missed 70% at double density. One also fell just short at triple density (69.6%).</p>
  <p>@@AG:fields:p-19@@</p>
  <p><b>The medulla on top of it (12-13, early morning).</b> A medulla schooled on the slower lamina keeps the turning skill (0.84–0.96 at 1–3×, 3 seeds, better than the shelf at 1×), but its columns still lose the small thing&rsquo;s direction (0.51–0.58), even when taught each column&rsquo;s direction. Across 15 medulla schools tonight none passed 0.63. The direction reaches the medulla and is lost there, so the open question is the part itself, not what it is asked to learn.</p>
  <p><b>A two-layer medulla (12-13, morning; the owner's choice).</b> A delay layer under a compare layer, schooled together on the slower lamina (3 seeds started from the one-layer medulla, 3 from scratch, 1–3× density). It did no better on the small thing's direction (0.37–0.59, one layer 0.53–0.57) and lost some turning skill (one seed collapsed to 0.58–0.66). In one seed the delay layer held a clean copy of the lamina one tick back (correlation −0.83), and its compare layer still failed. So the missing piece is the comparison itself: multiplying a column's signal by its neighbour's delayed one. This slice part does not learn that for a thing one column wide.</p>
  <p><b>Turning toward it, with a hand-built detector (12-13, late morning; the owner's choice).</b> We gave the bug the missing comparison by hand: a two-point motion detector between neighbouring columns of the slower lamina, a small leaky map of where motion opposes the world, and a turn toward it. In a live body (3 lamina seeds, 1–3× density, 64 fresh worlds each) it kept the moving thing in front only 20–27% of the time, against 17% without steering. Told the thing's true column, the same steering held it 100% of the time, so the turning works and the finding does not. Steering toward the brightest contrast held it 44–57%, but it held a camouflaged thing just as well, so that is not motion vision. A detector right about direction two times in three cannot pick one column of twelve. The next step is to gather evidence along the thing's path over time, not a sharper detector.</p>
  <h2 id="flight">@@AG:fields:h2-8@@</h2>
  <p>@@AG:fields:p-20@@&ndash;@@AG:fields:p-21@@&nbsp;@@AG:fields:p-22@@&ndash;@@AG:fields:p-23@@&ndash;@@AG:fields:p-24@@</p>
  <p>@@AG:fields:p-25@@&nbsp;@@AG:fields:p-26@@ &ldquo;@@AG:fields:p-27@@&rdquo; @@AG:fields:p-28@@&ndash;@@AG:fields:p-29@@&ndash;@@AG:fields:p-30@@&rsquo;@@AG:fields:p-31@@&ndash;@@AG:fields:p-32@@&ndash;@@AG:fields:p-33@@&ndash;@@AG:fields:p-34@@&ndash;@@AG:fields:p-35@@&nbsp;@@AG:fields:p-36@@&rsquo;@@AG:fields:p-37@@&ndash;@@AG:fields:p-38@@ &frac12;&times; @@AG:fields:p-39@@&times; @@AG:fields:p-40@@&ndash;@@AG:fields:p-41@@&ndash;@@AG:fields:p-42@@&ndash;@@AG:fields:p-43@@</p>
  <p>@@AG:fields:p-44@@ <code>fly/fly.py</code> (<code>FLOW</code>, <code>COPY</code>, <code>CSCALE</code>), <code>fly/copy_school.py</code>; numbers in <code>fly/results/rung6/</code>; <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1112-vision-ladder-rung-6-does-the-flying-fly-need-a.md">log entry</a>.</p>
  <p>@@AG:fields:p-45@@ <code>vision/figure_probe.py</code>, <code>vision/localmed.py</code> (rung 5a), <code>vision/drum.py</code> (world and frozen eye), <code>vision/efference.py</code> (both schools), <code>vision/optomotor.py</code> (board, export), <code>vision/steady.py</code> and <code>vision/steady_diag.py</code> (steadying), <code>vision/adapt.py</code>, <code>vision/stillmed.py</code>, <code>vision/photo.py</code>, <code>vision/gain_probe.py</code> (the eye), <code>vision/constancy.py</code> (probe and template), <code>vision/band_probe.py</code> and <code>vision/moire_gain.py</code> (moire memory), plan <code>vision/PLAN_flyvision.md</code>. Log: 2026-12-12.</p>
</div></section>
<script src="../style/pyro.js"></script>
<script>
(() => {
  const cv = document.getElementById('cv'), ctx = cv.getContext('2d'); let P = null, D = null;
  let arm = 'copy', bi = 0, t = 0, speed = 1, paused = false, acc = 0, last = 0, psi = 0, drumAng = 0;
  const OMM = 2 * Math.PI / 12;
  function size() { const r = cv.getBoundingClientRect(), s = devicePixelRatio || 1; cv.width = r.width * s; cv.height = r.height * s; ctx.setTransform(s, 0, 0, s, 0, 0); P = Pyro.kit(ctx); }
  function reset() { t = 0; psi = 0; drumAng = 0; }
  function series(key) { return D.arms[arm][key].map(row => row[bi]); }
  function draw() {
    const r = cv.getBoundingClientRect(), W = r.width, H = r.height; P.ground(W, H);
    const A = D.arms[arm], cx = W / 2, cy = H * 0.30, R = Math.min(W, H) * 0.215, x = A.x[t][bi];
    // the drum: twelve facets round the bug, drawn where the eye's columns point in the world (column i at heading + i * 30 deg)
    for (let i = 0; i < 12; i++) {
      const a0 = -Math.PI / 2 - psi - (i - 0.5) * OMM, a1 = a0 - OMM, dark = 1 - x[i];
      const pts = []; for (let k = 0; k <= 6; k++) { const a = a0 + (a1 - a0) * k / 6; pts.push([cx + R * Math.cos(a), cy + R * Math.sin(a)]); }
      for (let k = 6; k >= 0; k--) { const a = a0 + (a1 - a0) * k / 6; pts.push([cx + 1.18 * R * Math.cos(a), cy + 1.18 * R * Math.sin(a)]); }
      P.wash(g => { g.moveTo(pts[0][0], pts[0][1]); pts.forEach(p => g.lineTo(p[0], p[1])); g.closePath(); }, 'clay', 0.08 + 0.75 * dark * dark);
    }
    P.circle(cx, cy, R, { w: 1.2 }); P.circle(cx, cy, 1.18 * R, { w: 1.6 });
    const dm = -Math.PI / 2 - drumAng; P.arrow(cx + 1.22 * R * Math.cos(dm), cy + 1.22 * R * Math.sin(dm), cx + 1.34 * R * Math.cos(dm), cy + 1.34 * R * Math.sin(dm));
    // the bug, seen from above, nose toward its heading
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-psi);
    const s = R / 4.2;
    for (const sd of [-1, 1]) for (const k of [-1, 0, 1]) P.leg([[sd * 0.35 * s, k * 0.5 * s], [sd * 1.1 * s, k * 0.7 * s - 0.2 * s], [sd * 1.6 * s, k * 1.0 * s + 0.3 * s]], 0.09 * s);
    for (const sd of [-1, 1]) { const wp = []; for (let k = 0; k <= 16; k++) { const a = 2 * Math.PI * k / 16; wp.push([sd * (0.45 * s + 0.4 * s * (1 + Math.cos(a))), 0.9 * s + 0.75 * s * Math.sin(a)]); } P.line(wp, { w: 0.9, a: 0.45, seed: 3 + sd }); }
    P.tube([[0, -1.3 * s], [0, -0.6 * s], [0, 0.3 * s], [0, 1.6 * s]], [0.35 * s, 0.45 * s, 0.5 * s, 0.3 * s]);
    P.ball(-0.28 * s, -1.25 * s, 0.22 * s); P.ball(0.28 * s, -1.25 * s, 0.22 * s);
    ctx.restore();
    // traces
    const T0 = Math.max(0, t - 300), plot = (y0, h, keys, title) => {
      P.thread([16, y0 + h / 2], [W - 16, y0 + h / 2]); P.label(title, 18, y0 + 4);
      keys.forEach(([arr, sc, op, tint]) => {
        const pts = []; for (let k = T0; k <= t; k++) pts.push([16 + (W - 32) * (k - T0) / 300, y0 + h / 2 - sc * arr[k] * h / 2]);
        if (pts.length > 1) P.line(pts, { w: tint ? 2.2 : 1.3, a: op, seed: 9 });
      });
    };
    const f = series('f'), pr = series('pred'), res = f.map((v, k) => v - pr[k]);
    const c = D.c[bi], w = series('w'), d = D.d[bi];
    plot(H * 0.62, H * 0.13, [[f, 1.6, 0.35], [res, 1.6, 0.95, 1]], 'eye flow (thin) and what is left after the copy (bold)');
    plot(H * 0.80, H * 0.13, [[d.map(v => v / 0.4), 1, 0.35], [w.map(v => v / 0.4), 1, 0.95, 1]], 'drum turn (thin) and own turn (bold)');
    for (let k = T0; k <= t; k++) if (c[k]) { const xx = 16 + (W - 32) * (k - T0) / 300; P.seg(xx, H * 0.97, xx + 2, H * 0.97 - 6 * Math.sign(c[k])); }
    const phase = t < 150 ? 'Drum turning; the bug wants nothing' : (c[t] ? `The bug wants to turn ${c[t] > 0 ? 'left' : 'right'}` : 'Drum still; the bug rests');
    document.getElementById('r1').textContent = phase;
    document.getElementById('r2').textContent = `tick ${t} of ${D.T}. Slip of the view ${A.v[t][bi].toFixed(2)} facets per tick. Own turn ${w[t].toFixed(2)}, drum ${d[t].toFixed(2)}.`;
  }
  function frame(ts) {
    if (!D) return; const dt = Math.min(0.1, (ts - last) / 1000); last = ts;
    if (!paused) { acc += dt * 20 * speed; while (acc >= 1) { acc -= 1; if (t < D.T - 1) { const A = D.arms[arm]; psi += A.w[t][bi] * OMM; drumAng += D.d[bi][t] * OMM; t++; } else reset(); } }
    draw(); requestAnimationFrame(frame);
  }
  const group = (sel, fn) => document.querySelectorAll(sel).forEach(b => b.onclick = () => { document.querySelectorAll(sel).forEach(x => x.classList.remove('on')); b.classList.add('on'); fn(b); });
  group('[data-a]', b => { arm = b.dataset.a; reset(); }); group('[data-b]', b => { bi = +b.dataset.b; reset(); }); group('[data-v]', b => speed = +b.dataset.v);
  document.getElementById('pause').onclick = e => { paused = !paused; e.target.classList.toggle('on', paused); };
  document.getElementById('restart').onclick = reset;
  addEventListener('resize', size); size();
  fetch('traces.json').then(r => r.json()).then(j => { D = j; requestAnimationFrame(ts => { last = ts; frame(ts); }); });
})();
</script>
<script src="../style/pin.js" data-pin="#stageBox"></script>
</body>
</html>
