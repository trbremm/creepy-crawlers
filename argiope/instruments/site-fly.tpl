<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="A flying fruit fly whose brain is five copies of one trained part, the arrow adder, joined at the field port, with compound eyes and halteres. It runs live in the page.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c);--ash:light-dark(#2f5f8a,#86b6e3);--ok:light-dark(#4d6b1f,#a9cf6a)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-top:8px}
p{margin:.5em 0;max-width:72ch}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:72ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:start}
.fig{position:relative;min-height:480px;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block;cursor:crosshair}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,input:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
input[type=range]{accent-color:var(--ember);width:160px}
.readout{border-top:1px solid var(--line);padding-top:8px}
.big{font-family:Alegreya,Georgia,serif;font-size:30px;line-height:1.1}
.note{font-size:14px;color:var(--dim)}
#board{width:100%;height:auto;display:block;background:var(--panel);border:1px solid var(--line);border-radius:10px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.honest{margin:12px 0;padding:10px 14px;border-left:3px solid var(--dim);background:var(--panel);max-width:72ch}
.pair-stage{margin-top:12px}
.pair-stage canvas{display:block;width:100%;height:auto}
@media(min-width:861px){.pair-stage canvas{position:sticky;top:10px}}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}.fig{min-height:380px}}
@media(min-width:861px){.stage .fig{position:sticky;top:10px}}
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
  <p class="lede">@@AG:fields:p@@ <b>five copies of one trained part</b>, the arrow adder, joined at the field port; a second small school, the loom cell, lets it brake and land softly. Where the fly needs a difference, the join has a half-turn seam. Everything below runs live in your browser from the trained numbers: one brain tick per millisecond.</p>
  <div class="stage">
    <div class="fig"><canvas id="cv" aria-label="Isometric room with the flying fly, its path, its shadow and the fruit. Click the floor to drop a fruit."></canvas></div>
    <div class="side">
      <div data-material="Flight eyes">Move the fruit and watch both pairs of eyes.</div>
      <div class="row"><span>Adders</span><button data-a="field" class="on">@@AG:fields:button@@</button><button data-a="part">@@AG:fields:button-2@@</button><button data-a="exact">@@AG:fields:button-3@@</button></div>
      <div class="row"><span>Landing brake</span><button data-b="on" class="on">@@AG:fields:button-4@@</button><button data-b="off">@@AG:fields:button-5@@</button></div>
      <div class="row"><span>Seed</span><button data-s="1" class="on">@@AG:fields:button-6@@</button><button data-s="2">@@AG:fields:button-7@@</button><button data-s="3">@@AG:fields:button-8@@</button></div>
      <div class="row"><span>Eye arrow</span><button data-c="norm" class="on">@@AG:fields:button-9@@</button><button data-c="on">@@AG:fields:button-10@@</button><button data-c="off">@@AG:fields:button-11@@</button></div>
      <div class="row"><span>Point density</span><button data-m="1" class="on">@@AG:fields:button-12@@</button><button data-m="2">@@AG:fields:button-13@@</button></div>
      <div class="row"><span>Speed</span><button data-v="1" class="on">@@AG:fields:button-14@@</button><button data-v="0.2">@@AG:fields:button-15@@</button></div>
      <div class="row"><button id="puff">@@AG:fields:button-16@@</button><label for="hz">@@AG:fields:label@@</label><input type="range" id="hz" min="8" max="40" value="@@AG:initial:hz@@"><span id="hzv"></span></div>
      <div class="readout"><div class="big" id="r1"></div><div class="note" id="r2"></div></div>
      <canvas id="board" width="520" height="330" aria-label="The board: eye rings and the five adders with their live arrows"></canvas>
      <p class="note">@@AG:fields:p-2@@</p>
    </div>
  </div>
</div>
</section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2@@</h2>
  <p>@@AG:fields:p-3@@</p>
  <ul>
    <li><b>lean</b> = adder(eye arrow, seam(flow)) : the wanted tilt</li>
    <li><b>level</b> = adder(lean, seam(tilt from the ocelli))</li>
    <li><b>steady</b> = adder(level, seam(halteres)) → wing hinge (pitch: where the stroke sits; roll: left/right stroke amplitude)</li>
    <li><b>climb</b> = adder(up/down of the second eye ring, seam(climb rate)) → stroke amplitude</li>
    <li><b>turn</b> = adder(left/right of the eye, seam(yaw rate)) → yaw</li>
  </ul>
  <p>@@AG:fields:p-4@@</p>
  <h2>@@AG:fields:h2-2@@</h2>
  <p><b>School 1, the arrow adder</b> (<code>fly/sumcell.py</code>): a cell of three slices, inputs in the two end slices, output the arrow of the middle slice, a + b one tick late. Links averaged over neighbours and the point density changed every batch (½× to 3×), as every new part must be. Nothing about flight is in it. 3 seeds, 3,000 steps, 2 minutes each.</p>
  <div class="scroll"><table>
    <tr><th>Seed</th><th>½×</th><th>1×</th><th>2×</th><th>3×</th><th>Ready (≤ 0.06 at 1×–3×)</th></tr>
    <tr><td>1</td><td class="n">0.16</td><td class="n">0.03</td><td class="n">0.05–0.06</td><td class="n">0.05</td><td>yes</td></tr>
    <tr><td>2</td><td class="n">0.09–0.16</td><td class="n">0.03</td><td class="n">0.04–0.05</td><td class="n">0.04–0.05</td><td>yes</td></tr>
    <tr><td>3</td><td class="n">0.16–0.19</td><td class="n">0.04</td><td class="n">0.06</td><td class="n">0.06–0.07</td><td>just misses at 3×</td></tr>
  </table></div>
  <p class="note">@@AG:fields:p-5@@</p>
  <h2>@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-6@@</p>
  <div class="scroll"><table>
    <tr><th>Brain</th><th>1×</th><th>2×</th><th>3×</th><th>½×</th></tr>
    <tr><td>Hand controller, perfect senses</td><td class="n">23.7</td><td></td><td></td><td></td></tr>
    <tr><td>The board with exact adders and a perfect eye</td><td class="n">25.1</td><td></td><td></td><td></td></tr>
    <tr><td>Exact adders, trained eye (3 seeds)</td><td class="n">19.6–20.4</td><td></td><td></td><td></td></tr>
    <tr><td><b>Trained adders and trained eye</b>, seeds 1 / 2 / 3</td><td class="n"><b>18.7 / 21.2 / 21.2</b></td><td class="n">18.8 / 18.3 / 18.4</td><td class="n">19.1 / 19.6 / 17.3</td><td class="n">12.2 / 6.0 / 8.8</td></tr>
  </table></div>
  <p>@@AG:fields:p-7@@</p>
  <h2 id="social-probe">@@AG:fields:h2-4@@</h2>
  <section id="pair-assembly" data-pair-replay="pair_assembly_20261211.json">
    <h3>@@AG:fields:h3@@</h3>
    <p>@@AG:fields:p-8@@</p>
    <label>@@AG:fields:label-2@@ <select data-replay-arm><option value="method">@@AG:fields:option@@</option><option value="api">@@AG:fields:option-2@@</option><option value="baseline">@@AG:fields:option-3@@</option></select></label>
    <label>@@AG:fields:label-3@@ <select data-replay-case></select></label>
    <label>@@AG:fields:label-4@@ <input type="range" min="0" max="49" value="@@AG:initial:range@@" data-replay-time></label>
    <canvas data-replay-plot width="520" height="250" style="display:block;width:min(100%,520px);height:auto" aria-label="Top-down recorded paths of both simulated flyers"></canvas>
    <output data-replay-readout></output>
  </section>
  <section id="lantern-handoff">
    <h3>@@AG:fields:h3-2@@</h3>
    <p>@@AG:fields:p-9@@</p>
    <p>@@AG:fields:p-10@@</p>
    <p><a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-12/1133-blind-lantern-fly-handoff-comparison.md">Protocol and recorded scores</a></p>
  </section>
  <section id="rhythm-handoff">
    <h3>@@AG:fields:h3-3@@</h3>
    <p><a href="rhythm.html">Fly between two lamps.</a> Pass the beat across the room while the fly is chasing it, or <a href="rhythm-lab.html">try a single flash in the lab</a>.</p>
    <p>@@AG:fields:p-11@@</p>
    <p>@@AG:fields:p-12@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-12/1147-blind-rhythm-fly-shelf-gap-comparison.md">Protocol and recorded scores</a></p>
  </section>
  <section id="rejoin" data-pair-replay="rejoin_replay_20261211.json">
    <h3>@@AG:fields:h3-4@@</h3>
    <div class="stage pair-stage">
      <canvas id="rejoin-plot" data-replay-plot width="520" height="250" aria-label="Top-down flight paths for the matched rejoin trials"></canvas>
      <div class="side">
        <p>@@AG:fields:p-13@@</p>
        <p>@@AG:fields:p-14@@</p>
        <p>@@AG:fields:p-15@@</p>
        <label>@@AG:fields:label-5@@ <select data-replay-arm><option value="method">@@AG:fields:option-4@@</option><option value="neutral">@@AG:fields:option-5@@</option><option value="1" selected>@@AG:fields:option-6@@</option><option value="2">@@AG:fields:option-7@@</option><option value="3">@@AG:fields:option-8@@</option></select></label>
        <label>@@AG:fields:label-6@@ <select data-replay-case></select></label>
        <label>@@AG:fields:label-7@@ <input type="range" min="0" max="49" value="@@AG:initial:range-2@@" data-replay-time></label>
        <output data-replay-readout aria-live="polite"></output>
      </div>
    </div>
  </section>
  <section id="rejoin-bearing" data-pair-replay="rejoin_bearing_20261212.json">
    <h3>@@AG:fields:h3-5@@</h3>
    <div class="stage pair-stage">
      <canvas id="rejoin-bearing-plot" data-replay-plot width="520" height="250" aria-label="Top-down flight paths for the bearing anticipation trial"></canvas>
      <div class="side">
        <p>@@AG:fields:p-16@@</p>
        <p>@@AG:fields:p-17@@</p>
        <label>@@AG:fields:label-8@@ <select data-replay-arm><option value="method">@@AG:fields:option-9@@</option><option value="anticipated">@@AG:fields:option-10@@</option></select></label>
        <label>@@AG:fields:label-9@@ <select data-replay-case></select></label>
        <label>@@AG:fields:label-10@@ <input type="range" min="0" max="49" value="@@AG:initial:range-3@@" data-replay-time></label>
        <output data-replay-readout aria-live="polite"></output>
      </div>
    </div>
  </section>
  <section id="rejoin-disturbance">
    <h3>@@AG:fields:h3-6@@</h3>
    <p>@@AG:fields:p-18@@</p>
    <div class="scroll"><table>
      <caption>Recovery after an actual exit, with present bearing and the 40 ms lead</caption>
      <tr><th scope="col">Disturbance</th><th scope="col">Recoveries in each arm</th><th scope="col">Median recovery time, present / lead</th></tr>
      <tr><th scope="row">Outward and sideways</th><td>18/18</td><td>116.00 / 115.75 ms</td></tr>
      <tr><th scope="row">Outward only</th><td>18/18</td><td>66.50 / 66.50 ms</td></tr>
    </table></div>
    <p>@@AG:fields:p-19@@</p>
  </section>
  <section id="social-range">
    <h3>@@AG:fields:h3-7@@</h3>
    <p>@@AG:fields:p-20@@</p>
    <div class="scroll"><table>
      <caption>90th-percentile range error at a 2 cm translation, 36 fixed scenes per contrast</caption>
      <tr><th scope="col">Bearing</th><th scope="col">Nominal contrast</th><th scope="col">Half contrast</th></tr>
      <tr><th scope="row">Frozen eye 1</th><td>0.26 cm</td><td>2.24 cm</td></tr>
      <tr><th scope="row">Frozen eye 2</th><td>0.31 cm</td><td>1.55 cm</td></tr>
      <tr><th scope="row">Frozen eye 3</th><td>1.69 cm</td><td>1.77 cm</td></tr>
    </table></div>
    <p>@@AG:fields:p-21@@</p>
  </section>
  <p>@@AG:fields:p-22@@</p>
  <label>@@AG:fields:label-11@@ <select id="social-seed"><option>@@AG:fields:option-11@@</option><option>@@AG:fields:option-12@@</option><option>@@AG:fields:option-13@@</option></select></label>
  <label>@@AG:fields:label-12@@ <select id="social-side"><option value="-1">@@AG:fields:option-14@@</option><option value="1">@@AG:fields:option-15@@</option></select></label>
  <label>@@AG:fields:label-13@@ <input id="social-time" type="range" min="0" max="19" value="@@AG:initial:social-time@@"></label>
  <p><output id="social-reading">Loading recorded distances…</output></p>
  <script>
  (() => {
    const seed = document.querySelector('#social-seed'), side = document.querySelector('#social-side');
    const time = document.querySelector('#social-time'), reading = document.querySelector('#social-reading');
    fetch('social_probe_20261211.json').then(response => response.json()).then(rows => {
      function show() {
        const pair = rows.filter(row => row.seed === Number(seed.value) && row.side === Number(side.value));
        function gap(enabled) {
          const sample = pair.find(row => row.enabled === enabled).samples[Number(time.value)];
          return (100 * Math.hypot(...sample.follower.map((x, i) => x - sample.leader[i]))).toFixed(2);
        }
        reading.textContent = ((Number(time.value) + 1) * 0.02).toFixed(2) + ' s · Distance with cue ' + gap(true) + ' cm · Neutral ' + gap(false) + ' cm';
      }
      for (const control of [seed, side, time]) control.addEventListener('input', show);
      show();
    }).catch(() => { reading.textContent = 'Recorded distances unavailable.'; });
  })();
  </script>
  <h2 id="landing">@@AG:fields:h2-5@@</h2>
  <p>@@AG:fields:p-23@@ <b>loom cell</b> (<code>fly/loomcell.py</code>) is the only new school: it reads how bright each eye ring is on average (a near fruit is wide, so the whole ring brightens) and writes g, the share of the cruise speed to keep: 1 beyond 10 cm, 0 at 1 cm. Everything else is from the shelf. The number-to-angle cell turns g into a twist control at angle arccos g. Two twist joins turn the eye's arrow by +φ and −φ into one more adder, and R(+φ)v + R(−φ)v = 2 cos φ · v: the eye's arrow scaled by g. Climbing gets one twist.</p>
  <div class="scroll"><table>
    <tr><th>Brain (10 worlds each)</th><th>Fruit</th><th>Soft landings (&lt; 5 cm/s)</th><th>Contact speed</th></tr>
    <tr><td>Trained parts, no brake (3 seeds)</td><td class="n">18.7–21.2</td><td class="n">0</td><td class="n">25–29 cm/s</td></tr>
    <tr><td>Exact brake (true distance)</td><td class="n">15.7–16.4</td><td class="n">9.9–10.1</td><td class="n">6.0–6.5 cm/s</td></tr>
    <tr><td><b>Trained brake</b>, seeds 1 / 2 / 3, 1×</td><td class="n">10.4 / 14.9 / 11.6</td><td class="n"><b>8.2 / 9.8 / 9.7</b></td><td class="n">3.6–8.0 cm/s</td></tr>
    <tr><td>Trained brake, 2× density</td><td class="n">10.7 / 11.6 / 7.5</td><td class="n">7.1 / 8.5 / 5.1</td><td class="n">4.5–5.7 cm/s</td></tr>
  </table></div>
  <div class="honest">The first loom school failed (0 of 3): the raw ring brightness changes by only a quarter between 40 cm and 6 cm, too little for the cell to read. A sense that adapts to the far background and amplifies the rest fixed it. The trained loom cell still misses its own precision bar (0.075–0.10 against 0.08), but it does its job in flight in 3 of 3 seeds. It reads the fruit as a little closer than it is, so it lands softer than the exact brake and eats less. At 2× density, one world in each of two seeds ate nothing: the fly stopped short of the fruit and hovered there.</div>
  <h2>@@AG:fields:h2-6@@</h2>
  <p><b>Take the halteres off</b> (the fast rate path into the last adder) and the fly tumbles: 121–150 crashes in 5 worlds with trained parts (3 seeds), 68 even with exact adders. Real flies cannot fly without them either.</p>
  <p><b>Gusts</b> of 0.3 × body weight, a new one every 0.3 s on average, are hard for every brain: the hand controller eats 5.4 and crashes 8 times in 5 worlds; the trained fly eats 6.4 / 12.0 / 10.2 with 11 / 1 / 6 crashes. Use the Knock button to spin the fly and watch the halteres catch it.</p>
  <p id="gusts"><b>School 3, wiring for gusts: nothing to find.</b> Every part stays frozen; only the gains on the joins move. A first try by evolution strategy did worse on new worlds (fewer fruit in 3 of 3 seeds, and half the fruit in calm air): the scores were so noisy that the steps were noise. A grid over the two gains that matter (halteres and optic flow, each ½× to 2×, 25 cells on the same 16 gusty worlds) found the hand-set gains already best. The limit in gusts is the body, not the wiring.</p>
  <p id="calib"><b>The sleep probe: the same parts, recalibrated, no retraining</b> (<a href="../calib/">The sleep probe</a>). The trained eye points the right way but its arrow is only 0.66&ndash;0.85 long, while the wiring expects a unit arrow. Showing the eye 72 still scenes offline and keeping one gain (1.17&ndash;1.52 at 1&times;&ndash;3&times;), and probing each adder copy against its own 1&times; answers, lifts the fly from 17.3&ndash;21.2 to <b>23.0&ndash;25.7 fruit per 20 s at 1&times;&ndash;3&times;</b>, in 9 of 9 seed &times; density cells (3 seeds &times; 10 worlds each), with no crashes: level with exact adders and a perfect eye (25.1), above the hand controller (23.7). The eye gain does almost all of it; the adder probe adds 0.1&ndash;0.7 at 2&times;&ndash;3&times;. At &frac12;&times; it does not help (seed 3 crashes more). With the landing brake, seeds 1 and 3 eat more and land softly more often, but seed 2 loses its soft landings (9.8 &rarr; 0 per 20 s): the brake was tuned around the short arrow. The switch "Eye arrow" above runs the probed parts (eye and adders; the loom and number-to-angle cells as shelved).</p>
  <p>@@AG:fields:p-24@@ <a href="../energy/#creature-cuts">Read the creature cut trials</a>.</p>
  <p id="field"><b>Field adders</b> (9 December, <a href="../density/">Density</a>). The arrow adder as a field part (its points a smooth field, resampled at any density) in all five board places, with the normalizer on the eye: 26.8 / 26.2 / 26.3 fruit per 20 s at 1&times; / 2&times; / 3&times;, the same as the 16-point adder (26.8 / 26.2 / 25.7; 3 seeds &times; 10 worlds each, the same worlds), and more at &frac12;&times; (16.6 against 13.8, 4 crashes against 6). At &frac12;&times; the eye is now the limit: with a perfect eye, field adders eat 21.5&ndash;24.0. The toy's default; the brake keeps the 16-point adder.</p>
  <p id="compiled"><b>Compiled from the shelf</b> (12 December). The five field adders on the board are no longer copied in by hand: the volume compiler builds the board from its wiring file (<code>volumes/boards/fly_toy.json</code>, which since the evening also holds the seven wiring gains, the half-turns and the brake's twist) and the shelf field parts, checks it, and writes <code>compiled/flight.js</code>, which this page runs with the shared runtime <code>style/volumes.js</code>. CI fails until it is rebuilt whenever the shelf parts change, so the toy flies on the current research. Against the old page, all 18 test flights (3 seeds &times; 1&times;/2&times; &times; 3 worlds, 20 s each) matched tick for tick, with the same fruit and landings. <span class="note" id="compiled-src"></span> <a href="../toys/">How toys are fed</a>.</p>
  <p id="normalizer"><b>A normalizer cell instead of the probe</b> (<code>fly/normcell.py</code>, <a href="../calib/#normalizer">details</a>): one more small school that turns any arrow into a unit arrow. Between the eye and the board, it lifts the fly to <b>24.8&ndash;28.3 fruit at 1&times;</b> and 25.4&ndash;26.8 at 2&times;&ndash;3&times;, above the probe in 9 of 9 cells. It has 6 crashes in 90 worlds (seed 2, 1&times;) and misses its own precision bar. It is the default in the toy. With the landing brake, seeds 1 and 3 eat more and land softly more often (9.5 and 10.8 soft landings per 20 s), but seed 2 lands softly only 0.7 times (9.8 as shelved): its loom cell was fitted around the short arrow.</p>
  <h2>@@AG:fields:h2-7@@</h2>
  <div class="honest">The senses (what each eye column sees, the tilt, the haltere rates, the optic flow) and the wing hinge (arrow → stroke settings) are written by hand, as the bug's eyes and joints are. So are the eight wiring gains between parts. They were taken from the hand controller, with one change the fly forced: the wings have enormous authority over a 1 mg body, so the old hand controller's gains made the attitude chatter at any 1 ms delay. The hinge gains are about 30 times smaller now. The flight physics averages over each wingbeat; the wings on screen are drawn from the current stroke settings, not simulated.</div>
  <p id="godot-compiler"><b>Godot compiler.</b> The five frozen field adders also run as a generated Godot 4 script. All 3,200 output components matched two browser traces at startup and after reset. A planar Godot body using the compiled outputs came within 4 px of both targets. <a href="../godot-fly/">Play the Godot export</a> or build it from the checkout with <code>python -m volumes build volumes/boards/fly.json --target godot --out volumes/godot/demo/flight_board.gd</code>, then open <code>volumes/godot/demo/project.godot</code>.</p>
</div></section>
<script src="../style/pyro.js"></script>
<script src="pair_replay.js"></script>
<script src="../style/pin.js" data-pin="#rejoin-plot, #rejoin-bearing-plot"></script>
<script src="fly_parts.js"></script>
<script src="fly_calib.js"></script>
<script src="fly_norm.js"></script>
<script src="adder.js"></script>
<script src="../style/volumes.js"></script>
<script src="compiled/flight.js"></script>
<script>
'use strict';
const P = window.FLY_PARTS, C = P.consts, W = P.W;
const NOM = C.NOM, ROOM = C.ROOM, DT = C.DT, AL = C.ALPHA;
// ---------------------------------------------------------------- physics (walk/flight.py)
const deg = Math.PI / 180, CLa = 0.225 + 1.58 * Math.sin((2.13 * C.AOA / deg - 7.2) * deg);
const lift = phi => 0.5 * C.RHO * C.S * CLa * Math.pow(C.R2 * C.R * Math.PI * C.F * phi, 2) / 2;
const CROT = C.I.map(v => v / 0.05);
const mv = (R, v) => [R[0][0]*v[0]+R[0][1]*v[1]+R[0][2]*v[2], R[1][0]*v[0]+R[1][1]*v[1]+R[1][2]*v[2], R[2][0]*v[0]+R[2][1]*v[1]+R[2][2]*v[2]];
const mtv = (R, v) => [R[0][0]*v[0]+R[1][0]*v[1]+R[2][0]*v[2], R[0][1]*v[0]+R[1][1]*v[1]+R[2][1]*v[2], R[0][2]*v[0]+R[1][2]*v[1]+R[2][2]*v[2]];
function rot(a) {
  const th = Math.hypot(a[0], a[1], a[2]); if (th < 1e-12) return [[1,0,0],[0,1,0],[0,0,1]];
  const k = a.map(x => x / th), s = Math.sin(th), c = 1 - Math.cos(th);
  const K = [[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]], R = [[1,0,0],[0,1,0],[0,0,1]];
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) { let kk = 0; for (let l = 0; l < 3; l++) kk += K[i][l] * K[l][j]; R[i][j] += s * K[i][j] + c * kk; }
  return R;
}
const mm = (A, B) => A.map((r, i) => [0,1,2].map(j => A[i][0]*B[0][j] + A[i][1]*B[1][j] + A[i][2]*B[2][j]));
function ortho(R) {  // Gram-Schmidt on the columns
  let x = [R[0][0],R[1][0],R[2][0]], y = [R[0][1],R[1][1],R[2][1]];
  const n = v => { const l = Math.hypot(...v); return v.map(a => a / l); }; x = n(x);
  const d = x[0]*y[0]+x[1]*y[1]+x[2]*y[2]; y = n(y.map((a, i) => a - d * x[i]));
  const z = [x[1]*y[2]-x[2]*y[1], x[2]*y[0]-x[0]*y[2], x[0]*y[1]-x[1]*y[0]];
  return [[x[0],y[0],z[0]],[x[1],y[1],z[1]],[x[2],y[2],z[2]]];
}
class Fly {
  constructor(p, yaw) { this.p = p.slice(); this.v = [0,0,0]; this.R = rot([0,0,yaw]); this.w = [0,0,0]; this.t = 0; this.k = 0;
    this.u = {phiL: C.PHI_HOVER, phiR: C.PHI_HOVER, phi0: 0, yaw: 0}; }
  step(u) {
    this.u = u; const LL = lift(u.phiL), LR = lift(u.phiR), M = C.M;
    const tau = [(LR - LL) * 0.6 * C.R, -(LL + LR) * C.R2 * C.R * Math.sin(u.phi0), 0.1 * u.yaw * (LL + LR) * C.R];
    const Fb = mv(this.R, [0, 0, LL + LR]);
    for (let i = 0; i < 3; i++) { const F = Fb[i] - (i === 2 ? M * C.G : 0) - C.BTR * this.v[i]; this.v[i] += F / M * DT; this.p[i] += this.v[i] * DT; }
    const w = this.w, Iw = [C.I[0]*w[0], C.I[1]*w[1], C.I[2]*w[2]], cr = [w[1]*Iw[2]-w[2]*Iw[1], w[2]*Iw[0]-w[0]*Iw[2], w[0]*Iw[1]-w[1]*Iw[0]];
    for (let i = 0; i < 3; i++) w[i] += (tau[i] - CROT[i] * w[i] - cr[i]) / C.I[i] * DT;
    this.R = mm(this.R, rot(w.map(x => x * DT)));
    if (this.k % 200 === 0) this.R = ortho(this.R);
    this.t += DT; this.k++;
    if (this.p[2] < 0) { this.p[2] = 0; this.v = [0,0,0]; }
  }
}
// ---------------------------------------------------------------- senses (fly/fly.py)
function heading(R) { const yaw = Math.atan2(R[1][0], R[0][0]), c = Math.cos(yaw), s = Math.sin(yaw); return [[[c,s,0],[-s,c,0],[0,0,1]], yaw]; }
function ommatidia(fly, fruit, plane) {
  const d = [0,1,2].map(i => fruit[i] - fly.p[i]), dist = Math.hypot(...d) + 1e-9, u = mtv(fly.R, d.map(x => x / dist));
  const [a, c, off] = plane === 'h' ? [u[0], u[1], u[2]] : [u[0], u[2], u[1]];
  const az = Math.atan2(c, a), out = Math.asin(Math.max(-1, Math.min(1, off))), acc = 0.5 * 2 * Math.PI / NOM, size = Math.atan(C.FR / dist);
  const vis = Math.abs(out) < 75 * deg ? 1 : 0, b = new Float64Array(NOM);
  for (let i = 0; i < NOM; i++) { let dd = 2 * Math.PI * i / NOM - az; dd = ((dd + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI;
    b[i] = 0.05 + 0.6 * vis * Math.exp(-dd * dd / (2 * (acc * acc + size * size))); }
  return b;
}
function senses(fly, fruit) {
  const [H] = heading(fly.R), up = mv(H, [fly.R[0][2], fly.R[1][2], fly.R[2][2]]), v = mv(H, fly.v), w = fly.w;
  return {tilt: [up[0], up[1]], halt: [w[1], -w[0]], r: w[2], flow: [v[0], v[1]], vz: v[2], bh: ommatidia(fly, fruit, 'h'), bv: ommatidia(fly, fruit, 'v')};
}
// ---------------------------------------------------------------- parts
class Eye {   // vision/stack.Stack at density 1, run as a mirror pair
  constructor(e, gain = 1) { this.e = e; this.gain = gain; this.W = new Sparse(e.n, e.W); this.h = [new Float64Array(e.n), new Float64Array(e.n)]; this.tmp = new Float64Array(e.n);
    this.mi = [...Array(NOM).keys()].map(i => (NOM - i) % NOM); this.o = new Float64Array(NOM); }
  step(b) {
    const e = this.e, o2 = [new Float64Array(NOM), new Float64Array(NOM)];
    for (let r = 0; r < 2; r++) {
      const x = r === 0 ? b : this.mi.map(i => b[i]), h = this.h[r]; this.W.mul(h, this.tmp);
        globalThis.HyperBench?.eye(h,this.tmp,e);
      for (let k = 0; k < e.n; k++) { const dr = x[e.col[k]] * e.gin[k] + e.bias[k]; h[k] = (1 - AL) * h[k] + AL * Math.tanh(e.A[k] * h[k] + this.tmp[k] + dr); }
      for (let k = 0; k < NOM; k++) o2[r][k] = e.c;
      for (let k = 0; k < e.n; k++) o2[r][e.col[k]] += h[k] * e.ro[k];
    }
    let ax = 0, ay = 0;
    for (let i = 0; i < NOM; i++) { this.o[i] = 0.5 * (o2[0][i] + o2[1][this.mi[i]]); const ph = 2 * Math.PI * i / NOM; ax += this.o[i] * Math.cos(ph); ay += this.o[i] * Math.sin(ph); }
    return [this.gain * ax * 2 / NOM, this.gain * ay * 2 / NOM];   // gain: the sleep probe's eye calibration (fly_calib.js), 1 = as shelved
  }
}
class NormEye {  // fly/fly.py NormEye: the eye's arrow through a shelf normalizer cell (norm_e05_avg, fly_norm.js), one more port tick
  constructor(eye, c) { this.e = eye; this.c = new Adder(c, AL); }
  step(b) { return this.c.step(this.e.step(b), [0, 0]).slice(); }
}
class Exact { constructor() { this.out = [0, 0]; this.inp = [[0,0],[0,0]]; } step(x, y) { this.inp = [x.slice(), y.slice()]; this.out = [x[0] + y[0], x[1] + y[1]]; return this.out; } }
// ---------------------------------------------------------------- brain (fly/fly.py Brain)
const NAMES = ['lean', 'level', 'steady', 'climb', 'turn'];
const turnA = (v, u) => { const ph = Math.atan2(u[1], u[0]), c = Math.cos(ph), s = Math.sin(ph); return [c * v[0] - s * v[1], s * v[0] + c * v[1]]; };
const loomIn = b => { let m = 0; for (const x of b) m += x; m /= b.length; return Math.max(0, Math.min(1.2, 12 * (m - 0.114))); };
const teacherG = d => Math.max(0, Math.min(1, (d - P.D_NEAR) / (P.D_FAR - P.D_NEAR)));
class Brake {  // fly/fly.py Brake: loom cell -> g; number-to-angle cell -> u; two opposite twists into one more adder = 2 g v
  constructor(S, m, exact, ga = 1) { this.exact = exact; this.g = 1; this.u = [1, 0]; this.out = [0, 0]; this.dist = 1;
    if (!exact) { this.loom = new Adder(S.loom[m], AL); this.nang = new Adder(S.nangle[m], AL); this.add = new Adder(S.adder[m], AL, ga); } else this.add = new Exact(); }
  step(s, eh, dist) {
    const g0 = this.g, u0 = this.u, a = turnA(eh, u0), b = turnA(eh, [u0[0], -u0[1]]), gc = Math.max(-1, Math.min(1, g0));
    if (!this.exact) { this.g = this.loom.step([loomIn(s.bh), loomIn(s.bv)], [0, 0])[0]; this.u = this.nang.step([gc, 0], [0, 0]).slice(); }
    else { this.g = teacherG(this.dist); this.u = [gc, Math.sqrt(Math.max(0, 1 - gc * gc))]; }
    this.out = this.add.step(a, b).slice(); this.dist = dist; return this.out;
  }
}
class Brain {
  constructor(seed, adder, m, brake, cal) { const S = P.seeds[seed], K = window.FLY_CALIB.seeds[seed], ge = cal === 'on' ? K.eye : 1, ga = cal === 'on' ? K.adder[m] : 1;
    this.eH = new Eye(S.eye, ge); this.eV = new Eye(S.eye, ge);
    if (cal === 'norm') { const nc = window.FLY_NORM.seeds[seed][m]; this.eH = new NormEye(this.eH, nc); this.eV = new NormEye(this.eV, nc); }   // sleep probe (fly/export_calib.py): eye scaled to a unit arrow, adders matched to their own 1x response
    this.B = brake ? new Brake(S, m, adder === 'exact', ga) : null; this.sc = [0, 0];
    // field adders: the five-adder flight board as compiled from the shelf (volumes/toys.json -> compiled/flight.js, run by
    // ../style/volumes.js); rebuilt by CI when the shelf parts change. The brake keeps the 16-point shelf adder.
    this.board = adder === 'field' ? Volumes.board(window.VOLUME_BOARDS['fly/flight'], seed + '/' + m) : null;
    this.A = this.board ? NAMES.map(n => this.board.cells[n]) : NAMES.map(() => adder === 'exact' ? new Exact() : new Adder(S.adder[m], AL, ga));
    this.o = NAMES.map(() => [0, 0]); this.eh = [0, 0]; this.ev = [0, 0]; this.s = null; }
  call(fly, fruit) {
    const s = senses(fly, fruit), o = this.o, sc = (v, g) => [g * v[0], g * v[1]]; this.s = s;
    const eyeIn = this.B ? sc(this.sc, 0.5) : this.eh;
    const ins = [[sc(eyeIn, W.GE), sc(s.flow, -W.GF)], [o[0], sc(s.tilt, -1)], [o[1], sc(s.halt, -W.GH)], [[W.GZ * this.ev[1], 0], [-W.GV * s.vz, 0]], [[W.GY * this.eh[1], 0], [-W.GR * s.r, 0]]];
    if (this.B) ins[3][0] = turnA(ins[3][0], this.B.u);
    if (this.board) {   // raw senses in: the wiring gains, half-turns and the brake's twist live in the board (volumes/boards/fly_toy.json)
      const r = this.board.step({eye: eyeIn, flow: s.flow, tilt: s.tilt, halt: s.halt, eyeH: this.eh, eyeV: this.ev, vz: s.vz, yawRate: s.r, u: this.B ? this.B.u : [1, 0]});
      this.o = NAMES.map(n => r[n]); }
    else this.o = this.A.map((a, i) => a.step(ins[i][0], ins[i][1]).slice());
    if (this.B) this.sc = this.B.step(s, this.eh, Math.hypot(fruit[0] - fly.p[0], fruit[1] - fly.p[1], fruit[2] - fly.p[2]));
    this.eh = this.eH.step(s.bh); this.ev = this.eV.step(s.bv);
    const O = this.o, cz = Math.max(fly.R[2][2], 0.3), cl = (x, a, b) => Math.max(a, Math.min(b, x));
    const phi = C.PHI_HOVER * Math.sqrt(Math.max(1 + W.KZ * O[3][0], 0) / cz), dr = -W.KR * O[2][1];
    return {phiL: cl(phi * (1 - dr), 0, 3), phiR: cl(phi * (1 + dr), 0, 3), phi0: cl(-W.KP * O[2][0], -0.6, 0.6), yaw: cl(W.KY * O[4][0], -1, 1)};
  }
}
// ---------------------------------------------------------------- world
let rngS = 12345; const rnd = () => (rngS = (rngS * 16807) % 2147483647) / 2147483647;
const newFruit = () => [0.08 + rnd() * (ROOM - 0.16), 0.08 + rnd() * (ROOM - 0.16), 0.08 + rnd() * 0.32];
const opt = {adder: 'field', seed: '1', m: '1', speed: 1, brake: 'on', cal: 'norm'};
let fly, brain, fruit, eaten, soft, lastSpeed, crashes, pause, u, trail, t0wall;
function reset() {
  fly = new Fly([0.25, 0.25, 0.15], rnd() * 6.28); brain = new Brain(opt.seed, opt.adder, opt.m, opt.brake === 'on', opt.cal); fruit = newFruit(); eaten = 0; soft = 0; lastSpeed = null; crashes = 0; pause = 0; u = null; trail = [];
}
function tick() {
  if (fly.k % C.SUB === 0) u = pause > 0 ? {phiL: C.PHI_HOVER, phiR: C.PHI_HOVER, phi0: 0, yaw: 0} : brain.call(fly, fruit);
  fly.step(u); pause--;
  if (Math.hypot(fly.p[0] - fruit[0], fly.p[1] - fruit[1], fly.p[2] - fruit[2]) < C.EAT) { eaten++; lastSpeed = Math.hypot(...fly.v); if (lastSpeed < 0.05) soft++; fruit = newFruit(); }
  const tilt = Math.acos(Math.max(-1, Math.min(1, fly.R[2][2])));
  if (fly.p[2] <= 0 || tilt > 80 * deg || fly.p.some(x => x < -0.02 || x > ROOM + 0.02)) {
    crashes++; fly.p = fly.p.map(x => Math.max(0.05, Math.min(ROOM - 0.05, x))); fly.p[2] = Math.max(fly.p[2], 0.1); fly.v = [0,0,0]; fly.w = [0,0,0];
    fly.R = rot([0, 0, heading(fly.R)[1]]); pause = Math.round(0.5 / DT);
  }
}
// ---------------------------------------------------------------- drawing
const cv = document.getElementById('cv'), cx = cv.getContext('2d'), bd = document.getElementById('board'), bx = bd.getContext('2d');
let Wd, Hd, sc0, ox, oy;
const probe = document.createElement('span'); probe.style.display = 'none'; document.body.appendChild(probe); const colCache = {};
const css = n => colCache[n] || (probe.style.color = `var(${n})`, colCache[n] = getComputedStyle(probe).color);   // resolves light-dark() for the canvas
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { for (const k in colCache) delete colCache[k]; });
function size() { const r = cv.getBoundingClientRect(), d = devicePixelRatio || 1; cv.width = r.width * d; cv.height = r.height * d; cx.setTransform(d, 0, 0, d, 0, 0);
  Wd = r.width; Hd = r.height; sc0 = Math.min(Wd / (2 * 0.87 * ROOM) * 0.92, Hd / (2.2 * ROOM)); ox = Wd / 2; oy = Hd * 0.97; }
const c30 = Math.cos(30 * deg), s30 = 0.5;
const iso = (x, y, z) => [ox + (x - y) * c30 * sc0, oy - ((2 * ROOM - x - y) * s30 + z) * sc0];   // the corner x = y = 0 at the back, its walls behind
// Drawn in the owner's pyrography style (docs/style/pyro.js): the room as web threads on the wood, the path burnt in,
// stippled shadows, the fly as a stippled body with smudged wing trails.
const PY = Pyro.kit(cx), PB = Pyro.kit(bx), INK = Pyro.ink;
function line3(a, b, col, w, dash) { const p = iso(...a), q = iso(...b); PY.line([p, q], { w, col, ends: false, wob: 0 }); }
function drawRoom() {
  PY.ground(Wd, Hd, 3); let k = 0;
  const T = (a, b, al) => PY.thread(iso(...a), iso(...b), { a: al, sag: 0.8 + Pyro.hn(k++) * 1.6, seed: k });
  for (let v = 0.1; v <= ROOM + 1e-9; v += 0.1) {
    T([v, 0, 0], [v, ROOM, 0], 0.2); T([0, v, 0], [ROOM, v, 0], 0.2);                 // floor
    T([0, v, 0], [0, v, ROOM], 0.14); T([0, 0, v], [0, ROOM, v], 0.14);                // left back wall (x = 0)
    T([v, 0, 0], [v, 0, ROOM], 0.14); T([0, 0, v], [ROOM, 0, v], 0.14);                // right back wall (y = 0)
  }
  const o = iso(0, 0, 0); for (const e of [[0, 0, ROOM], [ROOM, 0, 0], [0, ROOM, 0]]) PY.seg(o[0], o[1], ...iso(...e), { w: 1.8, a: 0.85, seed: e[0] * 7 + e[1] * 3 + e[2] + 1 });
}
function shadowDots(p, rx, n, seed) { const q = iso(p[0], p[1], 0); PY.stipple(q[0], q[1], rx, { ry: rx * 0.5, n, seed, a: 0.5, even: true }); }
function drawScene() {
  drawRoom();
  // the path, burnt in (fading), and its stippled shadows on the floor and both walls
  const n = trail.length;
  for (let i = 2; i < n; i += 2) { const a = trail[i - 2], b = trail[i], al = i / n;
    for (const [pa, pb] of [[[a[0], a[1], 0], [b[0], b[1], 0]], [[0, a[1], a[2]], [0, b[1], b[2]]], [[a[0], 0, a[2]], [b[0], 0, b[2]]]]) { const q = iso(...pb); cx.fillStyle = INK(0.3 * al); cx.fillRect(q[0] - 0.6, q[1] - 0.6, 1.3, 1.3); } }
  PY.trail(trail.map(t => iso(...t)), { w: 2, a: 0.85 });
  // fruit: a ball with a stem and a stippled shadow; a dotted thread down to the floor
  shadowDots(fruit, 8, 40, 7); const fq = iso(...fruit), ff = iso(fruit[0], fruit[1], 0);
  cx.setLineDash([2, 4]); PY.thread(fq, ff, { a: 0.35, sag: 0 }); cx.setLineDash([]);
  const fr = Math.max(5, C.FR * sc0); PY.ball(fq[0], fq[1], fr, { seed: 21, wash: Pyro.tint('ember', 0.35) }); PY.line([[fq[0], fq[1] - fr], [fq[0] + 2, fq[1] - fr - 5]], { w: 1.3, seed: 4 });
  // fly: shadow, drop thread, smudged wing trails, stippled body
  const p = fly.p; shadowDots(p, 7, 30, 9); cx.setLineDash([1, 3]); PY.thread(iso(...p), iso(p[0], p[1], 0), { a: 0.3, sag: 0 }); cx.setLineDash([]);
  const ax = mv(fly.R, [1, 0, 0]), ay = mv(fly.R, [0, 1, 0]), az = mv(fly.R, [0, 0, 1]), L = 0.024;
  const P3 = (f, s, z) => iso(p[0] + L * (f * ax[0] + s * ay[0] + z * az[0]), p[1] + L * (f * ax[1] + s * ay[1] + z * az[1]), p[2] + L * (f * ax[2] + s * ay[2] + z * az[2]));
  const uu = fly.u, ph = fly.t * 2 * Math.PI * 25;   // drawn at 25 Hz, the real beat is 200 Hz
  for (const side of [1, -1]) {
    const amp = (side > 0 ? uu.phiL : uu.phiR) / 2, r0 = P3(0, side * 0.15, 0.2);
    for (let g = 4; g >= 0; g--) {      // old wing positions as soft smudges, the newest as a burnt outline
      const a = Math.sin(ph - g * 0.35) * amp * 0.5 + uu.phi0, ca = Math.cos(a), sa = Math.sin(a);
      const tip = P3(-0.2 + 1.1 * sa, side * 1.2 * Math.abs(ca) + side * 0.2, 0.35), m = [(r0[0] + tip[0]) / 2, (r0[1] + tip[1]) / 2], len = Math.hypot(tip[0] - r0[0], tip[1] - r0[1]) / 2, ang = Math.atan2(tip[1] - r0[1], tip[0] - r0[0]);
      if (g) PY.smudge(m[0], m[1], len + 1, len * 0.45, { rot: ang, a: 0.16 - g * 0.025 });
      else PY.circle(m[0], m[1], len, { ry: len * 0.4, rot: ang, w: 1, a: 0.75, seed: side > 0 ? 3 : 5 });
    }
  }
  const t0 = P3(-0.7, 0, 0), t1 = P3(0.45, 0, 0); PY.tube([t0, [(t0[0] + t1[0]) / 2, (t0[1] + t1[1]) / 2], t1], [2.8, 3.6, 3.2], { seed: 31 });
  const hd = P3(0.75, 0, 0.02); PY.ball(hd[0], hd[1], 4.2, { seed: 33, wash: Pyro.tint('rust', 0.45), n: 22 });
  // halteres: two small knots on stalks behind the wings
  for (const side of [1, -1]) { const h = P3(-0.15, side * 0.4, 0.1 + 0.15 * Math.sin(ph * 1.0 + 3)), b0 = P3(-0.1, side * 0.15, 0.1); PY.line([b0, h], { w: 0.9, ends: false }); PY.knot(h[0], h[1], 2); }
  PY.label(`${fly.t.toFixed(1)} s · click the floor to drop a fruit`, 12, 20, { a: 0.75 });
}
function arrowPx(c, x, y, v, s, col, w) { const K = c === bx ? PB : PY, ex = x + v[0] * s, ey = y - v[1] * s, l = Math.min(8, Math.hypot(ex - x, ey - y));
  if (l > 2) K.arrow(x, y, ex, ey, { w, col, head: l, seed: Math.round(x + y) }); else K.knot(x, y, w * 0.8); }
const cap = v => { const l = Math.hypot(v[0], v[1]); return l > 0.5 ? [v[0] * 0.5 / l, v[1] * 0.5 / l] : v; };   // drawn x 70 px, capped at length 0.5
function drawBoard() {
  const c = bx, ink = INK(0.9), dim = INK(0.55), ash = Pyro.tint('ash', 0.9); PB.ground(bd.width, bd.height, 5);
  c.font = 'italic 13px Alegreya, Georgia, serif'; c.textAlign = 'center';
  // eye rings: a thread circle with ommatidia as small balls, burnt darker when they see the fruit
  [['eye round the head', brain.eH.o, brain.eh, 60, 70], ['eye up-down ring', brain.eV.o, brain.ev, 60, 200]].forEach(([nm, o, a, x, y], ri) => {
    PB.circle(x, y, 34, { w: 0.9, a: 0.35, seed: 40 + ri });
    const b = nm.startsWith('eye round') ? brain.s && brain.s.bh : brain.s && brain.s.bv;
    for (let i = 0; i < NOM; i++) { const ph = 2 * Math.PI * i / NOM, bb = b ? Math.min(1, b[i] / 0.65) : 0, ex = x + 34 * Math.cos(ph), ey = y - 34 * Math.sin(ph);
      if (bb > 0.05) PB.smudge(ex, ey, 7, 7, { tint: 'ember', a: 0.6 * bb }); PB.circle(ex, ey, 3.6, { w: 0.9, a: 0.4 + 0.5 * bb, seed: i }); if (bb > 0.3) PB.knot(ex, ey, 1.6, bb); }
    arrowPx(c, x, y, a, 30, ink, 2.4); c.fillStyle = dim; c.fillText(nm, x, y + 52);
  });
  // adders: burnt boxes, the half-turn seam on input b as a hatched band
  const boxes = [[200, 70], [300, 70], [400, 70], [250, 200], [400, 200]], A = brain.A;
  NAMES.forEach((nm, i) => { const [x, y] = boxes[i];
    PB.hatch(x + 26, y - 40, 6, 80, { gap: 3, a: 0.6, col: Pyro.tint('ember', 0.75) });
    PB.line([[x - 40, y - 40], [x + 40, y - 40], [x + 40, y + 40], [x - 40, y + 40]], { close: true, w: 1.6, a: 0.85, seed: 60 + i });
    arrowPx(c, x, y, cap(A[i].inp[0]), 70, dim, 1.2); arrowPx(c, x, y, cap(A[i].inp[1]), 70, ash, 1.2); arrowPx(c, x, y, cap(A[i].out), 70, ink, 2.8);
    c.fillStyle = ink; c.fillText(nm, x, y + 56); });
  [[240, 70, 260, 70], [340, 70, 360, 70], [440, 70, 470, 70], [290, 200, 330, 200], [440, 200, 470, 200], [100, 70, 160, 70], [100, 200, 210, 200]].forEach(([a, b, d, e], i) => PB.thread([a, b], [d, e], { a: 0.55, sag: 1.5, seed: i, w: 1 }));
  c.fillStyle = dim; c.textAlign = 'left'; c.fillText('→ wings', 470, 74); c.fillText('→ lift', 470, 204);
  if (brain.B) { const gw = 60 * Math.max(0, Math.min(1, brain.B.g)); if (gw > 1) PB.hatch(20, 268, gw, 8, { gap: 2, a: 0.8, col: Pyro.tint('ember', 0.85) });
    PB.line([[20, 268], [80, 268], [80, 276], [20, 276]], { close: true, w: 1.1, a: 0.8, seed: 77 });
    c.fillStyle = ink; c.fillText(`loom → brake g ${brain.B.g.toFixed(2)}`, 88, 276); }
  c.fillText('thin brown: input a · thin blue: input b (before the seam) · thick: output (each drawn 2.8× in the box)', 20, 320);
}
// ---------------------------------------------------------------- loop and controls
let last = performance.now(), simDebt = 0;
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now; simDebt += dt * opt.speed;
  let n = 0; while (simDebt > DT && n < 200) { tick(); simDebt -= DT; n++; } if (n >= 200) simDebt = 0;
  { const l = trail[trail.length - 1]; if (!l || Math.hypot(l[0] - fly.p[0], l[1] - fly.p[1], l[2] - fly.p[2]) > 0.002) { trail.push(fly.p.slice()); if (trail.length > 400) trail.shift(); } }
  drawScene(); drawBoard();
  document.getElementById('r1').textContent = `${eaten} fruit · ${soft} soft landings · ${crashes} crashes`;
  const tilt = Math.acos(Math.max(-1, Math.min(1, fly.R[2][2]))) / deg;
  document.getElementById('r2').textContent = (lastSpeed == null ? '' : `last contact ${(lastSpeed * 100).toFixed(1)} cm/s · `) + (brain.B ? `brake g ${brain.B.g.toFixed(2)} · ` : '') + `height ${(fly.p[2] * 100).toFixed(1)} cm · tilt ${tilt.toFixed(0)}° · stroke L ${(fly.u.phiL / deg).toFixed(0)}° R ${(fly.u.phiR / deg).toFixed(0)}° · ${opt.adder === 'exact' ? 'exact adders' : (opt.adder === 'field' ? 'field adders' : 'trained adders') + ', seed ' + opt.seed + ', density ' + opt.m + '×'}`;
  requestAnimationFrame(frame);
}
function group(attr, key, conv) { document.querySelectorAll(`button[data-${attr}]`).forEach(b => b.onclick = () => {
  document.querySelectorAll(`button[data-${attr}]`).forEach(x => x.classList.toggle('on', x === b)); opt[key] = conv ? conv(b.dataset[attr]) : b.dataset[attr]; if (key !== 'speed') reset(); }); }
group('a', 'adder'); group('b', 'brake'); group('c', 'cal'); group('s', 'seed'); group('m', 'm'); group('v', 'speed', Number);
const hz = document.getElementById('hz'), hzv = document.getElementById('hzv'); const showH = () => hzv.textContent = hz.value + ' cm'; hz.oninput = showH; showH();
document.getElementById('puff').onclick = () => { fly.w = [fly.w[0] + (rnd() - 0.5) * 60, fly.w[1] + (rnd() - 0.5) * 60, fly.w[2] + (rnd() - 0.5) * 30]; };
cv.addEventListener('click', ev => { const r = cv.getBoundingClientRect(), h = hz.value / 100, sx = ev.clientX - r.left, sy = ev.clientY - r.top;
  const d = (sx - ox) / (c30 * sc0), s = 2 * ROOM - ((oy - sy) / sc0 - h) / s30; const x = (s + d) / 2, y = (s - d) / 2;    // the click, read on the plane at the fruit's height
  if (x > 0.03 && x < ROOM - 0.03 && y > 0.03 && y < ROOM - 0.03) fruit = [x, y, h]; });
{ const el = document.getElementById('compiled-src'); if (el) el.textContent = 'Running: ' + Volumes.provenance(window.VOLUME_BOARDS['fly/flight']) + '.'; }
addEventListener('resize', size); size(); reset(); requestAnimationFrame(frame);
</script>
<script src="../style/pin.js" data-pin=".stage .fig"></script>
</body>
</html>
