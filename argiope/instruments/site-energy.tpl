<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Assembled creatures measured part by part: activity, saturation, settling time, how much of the target's direction reaches each port, and how a nudge travels through the body. Then a sleep pass that rescales the joins from replayed traffic.">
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
h2{font-size:clamp(24px,2.6vw,30px);margin-top:18px}
h3{font-size:20px;margin-top:14px}
p,li{max-width:74ch}
p{margin:.5em 0}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:74ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:start}
.fig{position:relative;min-height:470px;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
.row>span{min-width:70px;color:var(--dim)}
button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 12px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
.readout{border-top:1px solid var(--line);padding-top:8px;font-variant-numeric:tabular-nums}
.note{font-size:14px;color:var(--dim)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;max-width:780px;font-size:15px;margin:8px 0}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n,th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.honest{margin:12px 0;padding:10px 14px;border-left:3px solid var(--dim);background:var(--panel);max-width:74ch}
li.win::marker{content:'✓  '}li.fail::marker{content:'✗  '}li.mix::marker{content:'~  '}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}.fig{min-height:380px}}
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
<details class="cc-fold"><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-2@@ <a href="../fly/">fruit fly</a>, the <a href="../biped/">biped</a> and the <a href="../vision/">seeing bug</a>, are measured part by part, as the toys run them: how much activity each volume carries, how fast it settles, how much of the target's direction reaches each port, and how a small nudge travels through the body and fades. Then a "sleep" pass tries to rebalance the joins with no training.</p></details>
  <div class="stage">
    <div class="fig"><canvas id="cv" aria-label="The creature's brain drawn as balls (volumes) joined by threads. Stippling shows activity, a ring shows settling time. A nudge travels along the threads as a burnt glow and fades."></canvas></div>
    <div class="side">
<div data-material="Energy ports">Try loading twice, waiting and reversing.</div><div data-receiver="Current port values in node order, including relative body activity."></div>
      <div class="row"><span>Creature</span><button data-c="fly" class="on">@@AG:fields:button@@</button><button data-c="biped">@@AG:fields:button-2@@</button><button data-c="bug">@@AG:fields:button-3@@</button></div>
      <div class="row" id="mrow"><span>Density</span></div>
      <div class="row" id="srow"><span>Nudge</span></div>
      <div class="row"><span>Replay</span><button id="go" class="on">@@AG:fields:button-4@@</button><button data-v="0.25">@@AG:fields:button-5@@</button><button data-v="1" class="on">@@AG:fields:button-6@@</button></div>
      <div class="readout"><div id="r1"></div><div id="r2" class="note"></div></div>
      <p class="note">@@AG:fields:p-3@@ <b>Stippling</b>: its activity (mean of h², the "energy"). <b>Hatching</b>: the share of its points stuck at the edge of tanh (saturated). <b>The dashed ring</b>: how long it takes to settle (tau, in ticks; wider = slower). <b>Thread thickness</b>: how many bits about the target (fly, bug: its direction; biped: its pitch) the arrow on that thread carries. The glow is a recorded <b>twin run</b>: two copies of the creature, one nudged once at the chosen port; the glow is how far the copies differ, tick by tick (median of 8 nudges). The body ball glows with the difference in motion.</p>
    </div>
  </div>
</div>
</section>

<section class="band" style="padding-top:0">
<div class="wrap">
  <h2>@@AG:fields:h2@@</h2>
  <section id="bolt-evidence">
    <h3>@@AG:fields:h3@@</h3>
    <p>@@AG:fields:p-4@@</p>
    <p>@@AG:fields:p-5@@</p>
    <p>@@AG:fields:p-6@@</p>
    <div class="row"><label for="bolt-evidence-case">@@AG:fields:label@@</label> <select id="bolt-evidence-case"><option value="normal_noisy_11">@@AG:fields:option@@</option><option value="slick_noisy_11">@@AG:fields:option-2@@</option><option value="brief">@@AG:fields:option-3@@</option><option value="separated">@@AG:fields:option-4@@</option><option value="reset">@@AG:fields:option-5@@</option></select></div>
    <label for="bolt-evidence-tick">@@AG:fields:label-2@@</label><input id="bolt-evidence-tick" type="range" min="0" max="1" value="@@AG:initial:bolt-evidence-tick@@">
    <p><output aria-live="polite">Loading recordings…</output></p>
    <p class="note">@@AG:fields:p-7@@</p>
  </section>
  <section id="skin-budget">
    <section id="relay-recovery">
      <h3>@@AG:fields:h3-2@@</h3>
      <p id="local-readout">@@AG:fields:p-8@@ <a href="results/relay_local_20261211.json">Weights, checkpoint scores and replay results</a></p>
      <p>@@AG:fields:p-9@@ <a href="results/relay_pattern_20261211.json">Checkpoint results and touch comparisons</a></p>
      <p>@@AG:fields:p-10@@</p>
      <label>@@AG:fields:label-3@@ <select id="rr-seed"><option>@@AG:fields:option-6@@</option><option>@@AG:fields:option-7@@</option><option>@@AG:fields:option-8@@</option></select></label>
      <label>@@AG:fields:label-4@@ <input id="rr-count" type="range" min="0" max="10" value="@@AG:initial:rr-count@@"></label>
      <p><output id="rr-output">Loading slice readings…</output></p>
      <script>
      (() => {
        const seed=document.querySelector('#rr-seed'), count=document.querySelector('#rr-count'), out=document.querySelector('#rr-output');
        fetch('results/relay_recovery_20261211.json').then(r=>r.json()).then(data=>{
          function show(){
            const s=data.trials[Number(seed.value)-1], k=Number(count.value);
            const symbols=row=>row.arrows.map(([x])=>x>0?'●':'○').join('');
            out.textContent='Count '+k+' · Filling '+symbols(s.fill[k])+' · Draining '+symbols(s.drain[10-k]);
          }
          [seed,count].forEach(input=>input.addEventListener('input',show)); show();
        }).catch(()=>{out.textContent='Slice readings unavailable.';});
      })();
      </script>
    </section>
    <p id="relay-budget">@@AG:fields:p-11@@ <a href="results/touch_relay_20261211.json">Per-history commands and errors</a></p>
    <figure id="bend-sweep">
      <img src="results/bend_sweep_20261211.svg" style="width:100%;height:auto" alt="All three frozen bend checkpoints respond most strongly near the fresh field level and then decline as the new input increases.">
      <figcaption>@@AG:fields:figcaption@@ <a href="results/bend_sweep_20261211.json">Raw sweep</a></figcaption>
    </figure>
    <h3>@@AG:fields:h3-3@@</h3>
    <p id="bend-budget">@@AG:fields:p-12@@ <a href="results/bend_budget_20261211.json">Signed fields, command traces and response times</a></p>
    <p>@@AG:fields:p-13@@</p>
    <label>@@AG:fields:label-5@@ <select id="skin-mode"><option value="local">@@AG:fields:option-9@@</option><option value="exchange">@@AG:fields:option-10@@</option><option value="shared">@@AG:fields:option-11@@</option><option value="unlimited">@@AG:fields:option-12@@</option></select></label>
    <label>@@AG:fields:label-6@@ <select id="skin-offset"><option value="0">@@AG:fields:option-13@@</option><option value="1">@@AG:fields:option-14@@</option><option value="2">@@AG:fields:option-15@@</option><option value="4">@@AG:fields:option-16@@</option><option value="8">@@AG:fields:option-17@@</option></select></label>
    <label>@@AG:fields:label-7@@ <select id="skin-wait"><option>@@AG:fields:option-18@@</option><option>@@AG:fields:option-19@@</option><option>@@AG:fields:option-20@@</option><option>@@AG:fields:option-21@@</option></select></label>
    <label><input id="skin-pair" type="checkbox" checked> Add a second tap at the reference patch</label>
    <p><output id="skin-reading">Loading touch trials…</output></p>
    <script>
    (() => {
      const byId = id => document.getElementById('skin-'+id);
      fetch('results/skin_budget_20261211.json').then(r=>r.json()).then(rows=>{
        function show() {
          const trials=rows.filter(r=>r.mode===byId('mode').value && r.offset===Number(byId('offset').value)
            && r.wait===Number(byId('wait').value) && r.paired===byId('pair').checked);
          const values=trials.map(r=>100*r.field_ratio);
          byId('reading').textContent='Local source '+(100*trials[0].source_ratio).toFixed(1)+'% of fresh · Field response '
            +Math.min(...values).toFixed(1)+'–'+Math.max(...values).toFixed(1)+'% across three checkpoints';
        }
        ['mode','offset','wait','pair'].forEach(id=>byId(id).addEventListener('input',show));
        show();
      }).catch(()=>{byId('reading').textContent='Recorded touch trials unavailable.';});
    })();
    </script>
  </section>
  <section id="volume-budget">
    <h3>@@AG:fields:h3-4@@</h3>
    <p>@@AG:fields:p-14@@</p>
    <p>@@AG:fields:p-15@@</p>
    <label>@@AG:fields:label-8@@ <select id="budget-seed"><option>@@AG:fields:option-22@@</option><option>@@AG:fields:option-23@@</option><option>@@AG:fields:option-24@@</option></select></label>
    <label>@@AG:fields:label-9@@ <input id="budget-tick" type="range" min="1" max="250" value="@@AG:initial:budget-tick@@"></label>
    <p><output id="budget-reading">Loading recorded activity…</output></p>
    <script>
    (() => {
      const seed=document.querySelector('#budget-seed'), tick=document.querySelector('#budget-tick');
      const reading=document.querySelector('#budget-reading');
      fetch('results/volume_budget_20261211.json').then(r=>r.json()).then(data=>{
        function show() {
          const i=Number(tick.value)-1, s=data[seed.value], rested=s.rested[i];
          reading.textContent='Tick '+tick.value+' · Ordinary output '+s.ordinary[i].x.toFixed(3)
            +' · Continuous '+s.continuous[i].x.toFixed(3)+' · Rest schedule '+rested.x.toFixed(3)
            +' · Rest-schedule reserve '+rested.reserve.toFixed(2)+' / 2';
        }
        [seed,tick].forEach(input=>input.addEventListener('input',show));
        show();
      }).catch(()=>{reading.textContent='Recorded activity unavailable.';});
    })();
    </script>
  </section>
  <p>@@AG:fields:p-16@@ <code>h' = (1 − a) h + a tanh(A h + W h + drive)</code>. So one kit (<code>library/energy.py</code>) can read any part inside any creature from the states it visits, with no knowledge of its wiring:</p>
  <ul>
    <li><b>Activity budget.</b> Per volume: energy (mean h²), the share of points <i>saturated</i> (|tanh| &gt; 0.95: such a point no longer passes small changes) and <i>silent</i> (|h| &lt; 0.02). Per port: the arrow's length.</li>
    <li><b>Gain spectrum.</b> The Jacobian of each volume's own update at the visited states. Its largest eigenvalue ρ says how a disturbance inside the part dies: below 1 it fades with a settling time τ = −1/ln ρ ticks, at or above 1 it holds or grows (a latch, or a travelling front that regenerates). For field-port cells also the <b>DC gain</b>: how much a small held change of the input arrow moves the output arrow (an exact adder: 1).</li>
    <li><b>Information flow.</b> Mutual information (bits, Gaussian estimate, best lag) between the true direction of the target and each port down the chain; transfer entropy between neighbouring ports; and per adder the <b>join error</b>, the delivered arrow against the exact sum a + b.</li>
    <li><b>Twin runs.</b> Copy the creature and its world, nudge one port by 0.05 for one tick, run both copies and follow the difference at every port and in the body's motion: how much of the nudge each join passes on, how late, and how fast the whole loop, body included, forgets it.</li>
  </ul>
  <div id="findings"></div>

  <h2 id="leakage">@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-17@@</p>
  <p><b>Sum lost</b> is the uncertainty about the intended sum left after seeing the readout, H(T | Y). <b>Split leaked</b> is how many bits the readout reveals about the input split once the sum is known, I(D; Y | T). The sum starts with 3.17 bits. Arrow error checks numerical accuracy even when every sum is distinguishable.</p>
  <p>@@AG:fields:p-18@@</p>
  <div class="row">
    <label for="leakage-tick">@@AG:fields:label-10@@</label>
    <select id="leakage-tick" disabled><option value="2">@@AG:fields:option-25@@</option><option value="8">@@AG:fields:option-26@@</option><option value="32" selected>@@AG:fields:option-27@@</option></select>
    <label for="leakage-width">@@AG:fields:label-11@@</label>
    <select id="leakage-width" disabled><option value="0.25">@@AG:fields:option-28@@</option><option value="0.125">@@AG:fields:option-29@@</option><option value="0.0625" selected>@@AG:fields:option-30@@</option></select>
  </div>
  <p id="leakage-status" class="note" role="status"></p>
  <div class="scroll">
    <table id="leakage-table" hidden>
      <thead><tr><th scope="col">Adder</th><th scope="col">Seed</th><th scope="col">Density</th><th scope="col" class="n">Sum lost (bits)</th><th scope="col" class="n">Split leaked (bits)</th><th scope="col" class="n">Arrow RMSE</th></tr></thead>
      <tbody></tbody>
    </table>
  </div>
  <p class="note">@@AG:fields:p-19@@ <a id="leakage-report" href="results/arrow_leakage_20261211.json">Download the probe results</a>.</p>

  <h2 id="pruning">@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-20@@</p>
  <p>@@AG:fields:p-21@@</p>
  <div class="row">
    <label for="pruning-stage">@@AG:fields:label-12@@</label>
    <select id="pruning-stage" disabled>
      <option value="0">@@AG:fields:option-31@@</option>
      <option value="1">@@AG:fields:option-32@@</option>
      <option value="2">@@AG:fields:option-33@@</option>
      <option value="3" selected>@@AG:fields:option-34@@</option>
    </select>
  </div>
  <p id="pruning-status" class="note" role="status"></p>
  <div class="scroll">
    <table id="pruning-table" hidden>
      <thead><tr><th scope="col">Readout</th><th scope="col" class="n">Split leaked (bits)</th><th scope="col" class="n">Sum lost (bits)</th><th scope="col" class="n">Arrow RMSE</th></tr></thead>
      <tbody></tbody>
    </table>
  </div>
  <p>@@AG:fields:p-22@@ <a id="pruning-report" href="results/arrow_pruning_20261211.json">Download the circuit and every tested cut</a>.</p>

  <h3 id="creature-cuts">@@AG:fields:h3-5@@</h3>
  <p>@@AG:fields:p-23@@</p>
  <div class="scroll"><table>
    <thead><tr><th scope="col">Creature and task</th><th scope="col">Decision</th><th scope="col">Matched trajectories</th><th scope="col">Candidate leakage at 0.0625 (bits)</th></tr></thead>
    <tbody>
      <tr><th scope="row">Fruit fly in flight</th><td>Disconnect the lateral climb and turn readouts</td><td>6/6</td><td>0.056 → 0</td></tr>
      <tr><th scope="row">Biped at fixed speed</th><td>Remove the unused mark volume from recurrent updates</td><td>6/6</td><td>0 → 0</td></tr>
      <tr><th scope="row">Biped walking to a mark</th><td>Keep the mark volume</td><td>0/6 for the cut</td><td>0.056 → 0</td></tr>
      <tr><th scope="row">Seeing bug</th><td>Keep the mirrored eye pass</td><td>0/6 for the cut</td><td>1.141 → 1.585</td></tr>
    </tbody>
  </table></div>
  <p>@@AG:fields:p-24@@</p>
  <p><b>The response curve matters.</b> A straight-line replacement through the endpoints removed all measured curvature from the fly's climb and turn responses while preserving all target bits at both resolutions. The accepted fly cuts preserved the actual curves and trajectories. The pruning check compares unquantized output at five target levels for each nuisance input. <a href="results/creature_prune_20261211.json">Download the creature results and curve comparisons</a>.</p>
  <p id="fly-cut-timing"><b>The emitted fly runner saves work but misses the timing target.</b> The lateral climb and turn cuts preserved the consumed outputs in six 20-second fixed-input replays at 1×. The five adders executed 64 fewer scalar operations per board update. The cut freed 128 rolling-array slots, less than 1% of the full allocation, and kept all 240 recurrent source slots. Across 15 timing pairs per seed, the cut missed the predeclared 5% timing target across all three seeds. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-12/0014-emitted-fly-readout-cut-costs.md">Timing protocol and per-seed results</a>.</p>

  <h3 id="fly-artifact">@@AG:fields:h3-6@@</h3>
  <p>@@AG:fields:p-25@@<sup>−12</sup>. An explicit reset between worlds clears the board delays and
    recurrent state. Moving it by one tick exposed retained state.
    <a href="https://github.com/trbremm/creepy-crawlers/blob/main/volumes/README.md#build-and-verify-the-frozen-fly">Build and verify</a> ·
    <a href="../fly/">Fly the source toy</a></p>

  <h2 id="sleep">@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-26@@ <b>its own</b> points (its own cloud, at its density) at a grid of scales and keeps the one with the smallest error against a + b. No task teacher, no training: one number per adder component. Judged on fresh worlds against the toy's wiring.</p>
  <div id="balance"></div>
  <div class="honest" id="honest"></div>

  <h2>@@AG:fields:h2-5@@</h2>
  <div id="meaning"></div>
  <p class="note">@@AG:fields:p-27@@ <code>library/energy.py</code> (the kit), <code>energy/rigs.py</code> (the three creatures with named ports), <code>energy/analyze.py</code>, <code>energy/balance.py</code>, <code>energy/summary.py</code>; tables in <code>energy/results/summary_*.md</code>. Log: <code>log/2026-12-09/</code>, the energy balance entries. This page's data: <code>energy/export_site.py</code> → <code>energy_data.js</code>.</p>
</div>
</section>

<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script src="energy_data.js"></script>
<script src="text.js"></script>
<script src="page.js"></script>
<script src="leakage.js"></script>
<script src="pruning.js"></script>
<script src="bolt_effort_view.js"></script>
<script src="../style/pin.js" data-pin=".stage .fig"></script>
</body>
</html>
