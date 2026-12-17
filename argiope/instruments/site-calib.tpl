<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Frozen trained parts recalibrated for new bodies and point densities with no retraining: what failed (eigen and geometry), what worked (a self-probe), and the fruit fly it lifts.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
/* Same look as docs/antennae/ (from docs/tm/): pale wood ground, sepia ink, ember for the touch. The picture shows the real fields of trained skin 1. */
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
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-places.js"></script>
<script src="../style/hyper-bench.js"></script>
</head>
<body>
<section class="band">
<div class="wrap">
  <h1>@@AG:fields:h1@@</h1>
  <p class="lede">@@AG:fields:p@@</p>
<details class="cc-fold"><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-2@@</p></details>
  <div class="stage">
    <div class="fig"><canvas id="eyecv" aria-label="The fruit fly's trained bearing eye: twelve columns lit by a fruit, the eye's raw arrow and its calibrated arrow against the unit circle"></canvas></div>
    <div class="side">
      <div data-material="Bearing eye">Stop the fruit and let the eye settle.</div>
      <div class="row"><span>Eye seed</span><button data-eseed="1" class="on">@@AG:fields:button@@</button><button data-eseed="2">@@AG:fields:button-2@@</button><button data-eseed="3">@@AG:fields:button-3@@</button></div>
      <div class="row"><button id="espin" class="on">@@AG:fields:button-4@@</button><label for="edist">@@AG:fields:label@@</label><input type="range" id="edist" min="3" max="40" value="@@AG:initial:edist@@"><span id="edistv">15 cm</span></div>
      <div class="readout"><div class="big" id="er1"></div><div class="note" id="er2"></div></div>
      <p class="note">@@AG:fields:p-3@@</p>
      <p class="note">@@AG:fields:p-4@@ <a href="../fly/">fruit fly toy</a> (switch "Sleep probe").</p>
    </div>
  </div>
</div>
</section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2 id="fly">@@AG:fields:h2@@</h2>
  <p>@@AG:fields:p-5@@<a href="../fly/">Fruit fly</a>). Its wiring expects a unit arrow from the eye; it got about 0.8, so it flew a fifth slower. Fruit eaten per 20 s world, mean of 10 worlds (the same worlds for every arm), 3 seeds. "Adders" = each adder copy probed against its own 1× response; "eye" = eye scaled to the unit arrow; nothing retrained.</p>
  <div class="scroll"><table>
    <tr><th>density</th><th>seed</th><th class="n">as shelved</th><th class="n">adders</th><th class="n">eye</th><th class="n">both</th></tr>
    <tr><td>1×</td><td>1</td><td class="n">18.7</td><td class="n">18.9</td><td class="n">23.0</td><td class="n"><b>23.0</b></td></tr>
    <tr><td></td><td>2</td><td class="n">21.2</td><td class="n">21.3</td><td class="n">25.4</td><td class="n"><b>25.4</b></td></tr>
    <tr><td></td><td>3</td><td class="n">21.2</td><td class="n">21.2</td><td class="n">25.4</td><td class="n"><b>25.5</b></td></tr>
    <tr><td>2×</td><td>1</td><td class="n">18.8</td><td class="n">19.5</td><td class="n">24.2</td><td class="n"><b>24.7</b></td></tr>
    <tr><td></td><td>2</td><td class="n">18.3</td><td class="n">18.5</td><td class="n">22.8</td><td class="n"><b>23.5</b></td></tr>
    <tr><td></td><td>3</td><td class="n">18.4</td><td class="n">18.5</td><td class="n">25.3</td><td class="n"><b>25.7</b></td></tr>
    <tr><td>3×</td><td>1</td><td class="n">19.1</td><td class="n">19.6</td><td class="n">23.9</td><td class="n"><b>24.7</b></td></tr>
    <tr><td></td><td>2</td><td class="n">19.6</td><td class="n">20.1</td><td class="n">22.8</td><td class="n"><b>23.7</b></td></tr>
    <tr><td></td><td>3</td><td class="n">17.3</td><td class="n">17.6</td><td class="n">24.5</td><td class="n"><b>25.0</b></td></tr>
    <tr><td>½×</td><td>1</td><td class="n">12.2</td><td class="n">11.3</td><td class="n">13.3</td><td class="n">12.4</td></tr>
    <tr><td></td><td>2</td><td class="n">6.0</td><td class="n">5.7</td><td class="n">13.1</td><td class="n">12.7</td></tr>
    <tr><td></td><td>3</td><td class="n">8.8</td><td class="n">6.2</td><td class="n">8.8</td><td class="n">7.1</td></tr>
  </table></div>
  <p>@@AG:fields:p-6@@&ndash;@@AG:fields:p-7@@&times;&ndash;@@AG:fields:p-8@@&times; @@AG:fields:p-9@@ &times; @@AG:fields:p-10@@&times;@@AG:fields:p-11@@ &rarr; @@AG:fields:p-12@@ &rarr; @@AG:fields:p-13@@ &rarr; @@AG:fields:p-14@@ &rarr; @@AG:fields:p-15@@ <b>seed 2 loses its soft landings</b> (9.8 &rarr; 0, contact 9.4 cm/s): the longer eye arrow leaves a residual speed its loom cell does not brake away. So the probe is not free: the brake was tuned around the short arrow.</p>
  <div class="honest"><b>Where it does not help.</b> At &frac12;&times; density no calibration saves the fly: seed 3 crashes 25&ndash;48 times in 10 worlds with the eye scaled (20 as shelved); seed 2 doubles its fruit (6.0 &rarr; 12.7&ndash;13.1). The adder probe alone changes little at 1&times; (it should not: the part is exact there) and adds 0.1 to 0.7 fruit at 2&times;&ndash;3&times;.</div>
</div></section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2 id="normalizer">@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-16@@ <b>normalizer cell</b> (<code>fly/normcell.py</code>), one small school on the field port. An arrow goes in; the same direction at unit length comes out, one tick later. Averaged links, &frac12;&times;&ndash;3&times; density, 3,000 steps, about a minute and a half per seed. In the fly, each eye ring's arrow passes through its own copy before the board.</p>
  <div class="scroll"><table>
    <tr><th>density</th><th>seed</th><th class="n">as shelved</th><th class="n">eye sleep probe</th><th class="n">normalizer v2</th><th class="n">normalizer v1</th></tr>
    <tr><td>1&times;</td><td>1 / 2 / 3</td><td class="n">18.7 / 21.2 / 21.2</td><td class="n">23.0 / 25.4 / 25.4</td><td class="n">23.0 / 27.7 / 27.2</td><td class="n"><b>24.8 / 28.3 / 27.3</b></td></tr>
    <tr><td>2&times;</td><td>1 / 2 / 3</td><td class="n">18.8 / 18.3 / 18.4</td><td class="n">24.2 / 22.8 / 25.3</td><td class="n">24.5 / 25.8 / 25.6</td><td class="n"><b>25.7 / 26.8 / 26.0</b></td></tr>
    <tr><td>3&times;</td><td>1 / 2 / 3</td><td class="n">19.1 / 19.6 / 17.3</td><td class="n">23.9 / 22.8 / 24.5</td><td class="n">24.1 / 25.0 / 25.4</td><td class="n"><b>25.4 / 26.0 / 25.8</b></td></tr>
  </table></div>
  <p>@@AG:fields:p-17@@&times;@@AG:fields:p-18@@</p>
  <div class="honest"><b>It misses its own bar.</b> The school's error is 0.18&ndash;0.29 against a bar of 0.08, in 6 of 6 starts (two versions &times; 3 seeds). The direction is right to 2&ndash;4&deg; and the length is about 1, but the cell cannot flip a unit arrow in one tick (the leak lets a point move only half way) and it cannot follow the sharp knee at zero. The more precise version (v2, softer knee) flies worse. The bar tested jumps that a real eye never makes. At &frac12;&times; it fails, like everything else.</div>
  <p>@@AG:fields:p-19@@&times;@@AG:fields:p-20@@</p>
</div></section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2 id="hopper">@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-21@@<a href="../hopper/">Grasshopper</a>) judges its jumps through a relay delay line, an adder and a range cell, and loses most of its leaves at 2&times;&ndash;3&times;. With every one of those parts sleep-probed (2 range seeds &times; 10 ponds per density): 1&times; unchanged (9.6 / 10.5 leaves per 90 s), 2&times; 6.4 &rarr; 6.6 and 5.4 &rarr; 5.8, 3&times; 6.6 &rarr; 5.4 and 8.5 &rarr; 7.8. No real change, slightly worse at 3&times;. Its loss is not in the parts' gains; the eye feeding the chain is not probed there (its wiring gain of 8 was set by hand at 1&times;), so that is the next place to look.</p>
</div></section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2 id="parts">@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-22@@ &frac12;&times;@@AG:fields:p-23@@ &frac34;&times;@@AG:fields:p-24@@&times; @@AG:fields:p-25@@&times; @@AG:fields:p-26@@</p>
  <div class="scroll"><table>
    <tr><th>part</th><th>method</th><th class="n">&frac12;&times;</th><th class="n">&frac34;&times;</th><th class="n">2&times;</th><th class="n">3&times;</th></tr>
    <tr><td>arrow adder (error, lower is better)</td><td>as shelved (averaged links)</td><td class="n">.159</td><td class="n">.128</td><td class="n">.054</td><td class="n">.057</td></tr>
    <tr><td></td><td><b>sleep probe</b></td><td class="n">.152</td><td class="n">.125</td><td class="n"><b>.042</b></td><td class="n"><b>.042</b></td></tr>
    <tr><td>relay cord (followed)</td><td>as shelved</td><td class="n">.43</td><td class="n">.60</td><td class="n">.75</td><td class="n">.68</td></tr>
    <tr><td></td><td>sleep probe</td><td class="n">.38</td><td class="n">.61</td><td class="n">.82</td><td class="n">.83</td></tr>
    <tr><td>body wave (followed)</td><td>as shelved</td><td class="n">.46</td><td class="n">.59</td><td class="n">.98</td><td class="n">1.00</td></tr>
    <tr><td></td><td>sleep probe on the links</td><td class="n">.47</td><td class="n">.75</td><td class="n">.99</td><td class="n">1.00</td></tr>
  </table></div>
  <p>@@AG:fields:p-27@@&times; @@AG:fields:p-28@@&times;@@AG:fields:p-29@@&times;@@AG:fields:p-30@@&times;@@AG:fields:p-31@@ &frac12;&times;&ndash;&frac34;&times;@@AG:fields:p-32@@&times;&ndash;@@AG:fields:p-33@@&times;@@AG:fields:p-34@@</p>
  <h3>@@AG:fields:h3@@</h3>
  <ul>
    <li class="fail"><b>Spectral gain</b>: one scale on all links so the link matrix keeps its 1&times; leading eigenvalue. Worse everywhere, and for the adder it even turned the gain the wrong way (down, where the part needs more).</li>
    <li class="fail"><b>Degree normalization</b>: every point hears exactly as much as it did in school (each listener's links divided by its own neighbour mass, not the average). Worse at every density (relay &frac12;&times; .43 &rarr; .29).</li>
    <li class="fail"><b>Ring-mode read-out</b>: read the arrow by fitting the ring's low Fourier modes to the points that exist. Worse (adder &frac12;&times; .159 &rarr; .213).</li>
  </ul>
  <p>@@AG:fields:p-35@@&times; @@AG:fields:p-36@@ <b>&frac12;&times; is not a gain problem</b>: 8 points per ring lose information that no single scale puts back.</p>
  <h3>@@AG:fields:h3-2@@</h3>
  <p>@@AG:fields:p-37@@ <code>library/calib.py</code> (<code>probe</code>); in any creature, <code>CALIB=probe</code> applies it to every frozen part built with averaged links; the fly also takes <code>EYECAL=1</code>.</p>
  <h3 id="missing">@@AG:fields:h3-3@@</h3>
  <p>@@AG:fields:p-38@@</p>
  <ul>
    <li><b>A normalizer</b> (<a href="#normalizer">now built</a>, 12-09: misses its bar, best in flight): an arrow in, the same direction at unit length out. The eye's short arrow cost the fly a fifth of its speed, and the probe had to repair it from outside. A part (or a ring with self-excitation and side inhibition, which holds a bump of fixed size: a ring attractor) would make "unit arrow" a promise the port keeps by itself.</li>
    <li><b>A dense enough ring</b>: &frac12;&times; fails everywhere, and no gain fixes it. Before more parts, a rule: a slice needs at least about 12 points, or parts must learn on a ring that keeps its angles evenly covered when thinned.</li>
    <li><b>An integrator</b>: a value that adds up its input over time (odometry, a home vector, how long since food). The shelf holds (max-hold) and delays (relay), but nothing accumulates.</li>
    <li><b>A switch that lets go</b>: commit-with-release, a bistable memory bit (planned in <code>ribbon/PLAN_basic_volumes.md</code>). The commit school failed 11 designs because it can hold but not release.</li>
    <li><b>A clock whose speed is set from outside</b>: the ring clock has a fixed period; gaits and wingbeats need to speed up and slow down.</li>
    <li><b>A rate part</b> (the change of any arrow, not only the eye's brightness): the fly's halteres are hand physics.</li>
  </ul>
  <p>@@AG:fields:p-39@@&times; @@AG:fields:p-40@@</p>
  <div class="rules">python library/calib.py relay|wave|sum                       # geometric modes vs averaging
MS=0.5,0.75,2,3 TAG=_probe MODES=avg,probe,probeg python library/calib.py sum
CALIB=avg+probe EYECAL=1 ADDERS=part MS=1,2,3,0.5 python fly/fly.py eval
CALIB=probe ARMS=parts KS=1 MS=1,2,3 python hopper/hopper.py eval
python fly/export_calib.py                                  # gains for the toys</div>
  <p class="note">@@AG:fields:p-41@@ <code>log/2026-12-09/0759</code> (design and predictions), <code>0823</code> (parts), and the creature entry. Raw: <code>library/results/calib/</code>, <code>fly/results/fly_eval_calib_*.json</code>, <code>hopper/results/pond_eval_calib_*.json</code>.</p>
</div></section>
<script src="../style/pyro.js"></script>
<script src="../fly/fly_parts.js"></script>
<script src="../fly/fly_calib.js"></script>
<script src="eye.js"></script>
<script src="../style/pin.js" data-pin=".stage .fig"></script>
</body>
</html>
