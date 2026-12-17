<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="A bug on a floating meadow chooses between foraging, fleeing and resting. Hunger, fatigue and fear feed two small trained gate cells; the senses, the fear and the memory bit are shelf parts. It runs live in the page.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-top:8px}
p,li{max-width:72ch}
p{margin:.5em 0}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:72ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:start}
.fig{position:relative;min-height:500px;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.attention{display:grid;gap:8px;padding:12px;border:1px solid var(--line);border-radius:10px;background:var(--panel)}
.attention button{padding:5px 10px}
.attention label{display:flex;align-items:center;gap:6px;min-height:44px;cursor:pointer}
.attention input{width:18px;height:18px;accent-color:var(--ember)}
.attention p{margin:0}
#retina{display:block;width:100%;height:auto;color:var(--ink)}
.attention{min-width:0;grid-template-columns:minmax(0,1fr)}
#sample{position:absolute;top:10px;left:14px;right:14px;font-variant-numeric:tabular-nums;font-size:15px;line-height:1.35;pointer-events:none}
#sample b{color:var(--ink)}
#charge{width:100%;height:4px;background:var(--line);margin:5px 0}
#charge i{display:block;height:100%;background:var(--ember);transform-origin:left}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
.row>span{min-width:76px;color:var(--dim)}
button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
#board{width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:10px}
.readout{border-top:1px solid var(--line);padding-top:8px;font-variant-numeric:tabular-nums}
.note{font-size:14px;color:var(--dim)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n,th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.honest{margin:12px 0;padding:10px 14px;border-left:3px solid var(--dim);background:var(--panel);max-width:72ch}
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
  <p class="lede">@@AG:fields:p@@ <b>forage</b> (go to the food it sees, else walk on), <b>flee</b> (away from the spider) and <b>rest</b> (stand still to recover).</p>
<details class="cc-fold"><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-2@@ <i>add</i> their steering arrows. Here two small trained cells read the bug's <b>drives</b> (hunger, fatigue, fear and a held "I am resting" bit) and <b>gate</b> the skills. The eyes, the fear and the memory bit are shelf parts. Hunger and fatigue are now <b>counted</b> by an up/down integrator made of a trained chain part (switch to "read from the body" for the old stand-ins). The bug learned when to rest and wake from examples of the old rule. Everything runs live from the trained numbers. On hills, an effort cell sets how hard the legs push, and fatigue is counted from that push.</p></details>
  <div class="stage">
    <div class="fig">
      <canvas id="cv" aria-label="A floating meadow with food, a spider and the bug. Its colour wash shows its choice. A ray marks the direction sampled by the listening tree."></canvas>
      <div id="sample">
        <b id="signal"></b>
        <div id="charge" hidden><i></i></div>
        <div id="meal"></div>
      </div>
    </div>
    <div class="side">
      <div data-material="Meadow eyes">Watch the food and danger rings together.</div>
      <div class="attention">
        <div class="row"><span>Food eye</span><button data-vision="full">@@AG:fields:button@@</button><button data-vision="tree">@@AG:fields:button-2@@</button><button data-vision="phase">@@AG:fields:button-3@@</button><button data-vision="instant">@@AG:fields:button-4@@</button></div>
        <div class="row"><span>Start</span><button data-fork="0">@@AG:fields:button-5@@</button><button data-fork="1">@@AG:fields:button-6@@</button></div>
        <div class="row"><label><input id="blink" type="checkbox">Blink food</label><button id="restart">@@AG:fields:button-7@@</button><button id="pause">@@AG:fields:button-8@@</button><button id="one">@@AG:fields:button-9@@</button></div>
        <svg id="retina" viewBox="0 0 360 94" role="img" aria-label="Food brightness by bearing. Outlines show the raw signal. Solid bars reach the eye. The triangle shows the eye's direction.">
          <path d="M180 18V74 M0 74H360" stroke="currentColor" opacity=".3"/>
          <g font-size="12" fill="currentColor"><text x="0" y="13">Left</text><text x="180" y="13" text-anchor="middle">Ahead</text><text x="360" y="13" text-anchor="end">Right</text></g>
          <g id="columns"></g><path id="bearing" d="M0 76l-6 10h12Z" fill="var(--ember)"/>
        </svg>
        <p class="note">@@AG:fields:p-3@@ <b>Two bites</b> with <b>Full ring</b> to see it point between meals.</p>
        <p class="note">@@AG:fields:p-4@@ <a href="../volume/moire.html">listening tree</a> samples a 60° window. <b>Tree</b> can replay a glimpse through a blink. <b>Phase only</b> holds the direction without replay. <b>Instant</b> bypasses the relay. Switch eyes to replay the same start.</p>
        <details class="note"><summary>@@AG:fields:summary-2@@</summary>
          <p>@@AG:fields:p-5@@</p>
        </details>
      </div>
      <div class="row"><span>Brain</span><button data-a="dial" class="on">@@AG:fields:button-10@@</button><button data-a="trained">@@AG:fields:button-11@@</button><button data-a="hand">@@AG:fields:button-12@@</button><button data-a="blend">@@AG:fields:button-13@@</button></div>
      <div class="row"><span>Memory</span><button data-l="feedback" class="on">@@AG:fields:feedback@@</button><button data-l="bit">@@AG:fields:button-14@@</button><button data-l="cmp">@@AG:fields:button-15@@</button><button data-l="hand">@@AG:fields:button-16@@</button></div>
      <div class="row"><span>Ground</span><button data-g="effort" class="on">@@AG:fields:button-17@@</button><button data-g="hills">@@AG:fields:button-18@@</button><button data-g="flat">@@AG:fields:button-19@@</button></div>
      <div class="row"><span>Drives</span><button data-d="chain" class="on">@@AG:fields:button-20@@</button><button data-d="body">@@AG:fields:button-21@@</button></div>
      <div class="row"><span>Seed</span><button data-s="1" class="on">@@AG:fields:button-22@@</button><button data-s="2">@@AG:fields:button-23@@</button><button data-s="3">@@AG:fields:button-24@@</button></div>
      <div class="row"><span>Speed</span><button data-v="1">@@AG:fields:button-25@@</button><button data-v="3" class="on">@@AG:fields:button-26@@</button><button data-v="10">@@AG:fields:button-27@@</button><button id="nw">@@AG:fields:button-28@@</button></div>
      <canvas id="board" width="440" height="350" aria-label="The bug's drives, the two gates and its choice, drawn as gauges"></canvas>
      <div class="readout"><div id="r1"></div><div id="r2" class="note"></div></div>
    </div>
  </div>
</div>
</section>

<section class="band" style="padding-top:0">
<div class="wrap">
  <h2>@@AG:fields:h2@@</h2>
  <p>@@AG:fields:p-6@@ <b>gate cell</b>: three slices on the field port, <code>[F(hunger, fatigue), P, F(fear, held)]</code>, whose middle slice's arrow x is one gate. One copy learns <b>g_flee</b>, another <b>g_rest</b>. The skills are then mixed by the gates: steer = forage + g_flee × (flee − forage), speed = 1 − g_rest. A first try, one cell giving both gates as one arrow, failed in 4 of 4 seeds (its arrow could not reach the corners), so the job was split into two mini schools.</p>
  <ul>
    <li><b>Senses (shelf):</b> the mirror-paired bearing eye, once on the food and once on the spider. A <b>calibration probe</b> (no training) subtracts each eye's arrow on an empty scene. Without it, at 2× point density the eye "saw" a spider that was not there, and every board fled until exhausted.</li>
    <li><b>Fear (shelf):</b> the hold cell from the antennae, on the danger arrow's length: a fading memory of the spider.</li>
    <li><b>Rest memory:</b> the trained comparator reads fatigue against a reference that moves with the last result. When the bug is resting, it takes a greater recovery to start moving again. The same part reads the inputs in both orders. Their difference updates the memory. Examples teach the two levels. The smallest reliable differences guide how strongly the result changes memory. Each life still starts awake.</li>
    <li><b>Earlier ring memory:</b> the memory thread's ring bit. It is set while fatigue is above 0.75 and reset below 0.15. The bit replaced the hand latch with <b>no retraining</b> of anything: the port was designed for it.
      <b>New (12-12, a lead):</b> who decides "above 0.75" and "below 0.15" can now be a trained part too. One small <b>compare</b> cell answers "is a above b?". Two copies of it, one fed 0.75 and one fed 0.15 on its second field, write the bit: (s(fatigue, 0.75) + s(fatigue, 0.15)) / 2 is +1 above, −1 below and 0 between. On 256 fresh meadows × 3 part seeds × 1× to 3×, it scores the same as the hand comparators: +0.25 ± 0.15 points with the hand selector, −0.25 ± 0.17 with the dial. Without any latch the bug loses 0.8 to 1.2 points and stays exhausted 4 to 6 times longer. A single cell that tried the whole window failed 9 of 9 runs: cells drift to one S curve, and a comparator <i>is</i> one S curve. Try it with the <b>bit + trained comparators</b> button. It waits for an independent check before becoming the default. <a href="../journal/">Journal 12-12</a></li>
    <li><b>Drives (shelf, new):</b> hunger and fatigue are <b>counted</b>, not read from the body. Each is a chain of 16 slices of the new <b>two-way relay</b> holding a thermometer code: a run of full arrows from the head, then empty ones. An <i>up</i> tick shifts a full arrow in at the head; a <i>down</i> tick runs the same points with the links' direction term flipped (the chain seen end for end) and shifts an empty arrow in at the tail. Between ticks the chain is not stepped, so it holds with no leak; full and empty saturate by themselves. The level is the mean arrow, with no trained read-out. Hunger ticks up with a clock and down on each meal (the "ate" sense); fatigue ticks up with effort (speed²) and down while standing still. The spike makers (a rate turned into ticks) are the hand-written part. The shelf relay alone could not do it: its mirror carries backwards but sags (level off by 11 to 24%), so a small school taught one part both ways. It counts within 2.5 to 4% at 1× to 3× (3 of 3 seeds), not at ½×. Two fixes with no training: a tick fires at half a tick pending, and a power-on probe reads the empty and the full chain to scale the level. On 256 fresh meadows per board the counted drives score the same as the body's numbers at 1× to 3× (hand rule −0.13 points on average over 9 boards, trained gates −0.11 over 12; every board within noise; 3 of 3 part seeds), and a little worse at ½× (−0.4, −0.25). <b>Spike makers from shelf parts (13 Dec):</b> the hunger clock is now a 4-slice relay ring with a half-turn seam, read by trained compare copies (a tie at 1× to 3×). The meal is a pulse stretcher (a relay line read front minus back, then one compare copy) around a 16-slice delay line and the ring bit: exactly 18 down ticks per spaced meal, but a second meal while the first is counting is lost. That ties the hand meal size on the hand board and loses 0.9 points at 1× on the dial (3 seeds, 256 fresh worlds), so it stays an option (<code>HMEAL=1</code>). <b>Effort ticks (14 Dec, failed):</b> effort ticks need a clock that reads a wave at every phase. Two clocks with seams both have even periods and lock together. A ring with no seam carries a pattern written at birth around a lap of 7.3 ticks, so the lock goes and the effort rate follows speed² at 1×. Away from 1× it fails: with no seam nothing keeps the swing loud, and it fades to a level the compare part misreads.</li>
    <li><b>Scaffolds:</b> the drive spikes and the reference levels. The earlier ring options keep a three-tick reset. The plain ring and hand latch also use handwritten comparisons.</li>
    <li><b>Teacher:</b> a hand rule (sums inside a squashing function) is the school's target, one tick late. It is scaffolding too.</li>
  </ul>

  <h2>@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-7@@ <b>head</b>: half the ring lit (+0.8), half dark. A forward tick turns it one slice, a backward tick (the same points, links' direction flipped) the other way, and between ticks it stays, so <b>where the head points is the bug's commitment</b>. Its direction is simply the ring's arrow, read by the same port as everything else. Forage, flee and rest sit at 0°, 120° and 240°. Each drive pulls the hand toward its place (forage: 0.4 + hunger; flee: 3 × fear; rest: fatigue + ½ held − ½ hunger), the pulls are added as arrows, and the hand turns toward their sum at most one slice per tick. The gates are read from where it points. Nothing new is trained; the six pull strengths can be tuned on other worlds.</p>
  <ul>
    <li><b>Heads die if they are thin:</b> a one-slice bump on the ring fades within a few ticks (the Turing machine's weak spot, phantom and lost heads). A half-ring head lives through 1,000 random moves at 1×–3×. With the pull loop closed it follows its target 100% of the time at 1×–3×; at ½× some heads die.</li>
    <li><b>On 256 fresh meadows per board</b> (3 seeds, counted drives): hand rule 8.11 points at 1×–3×, trained gate cells 7.02, the dial by eye 7.65 (94%), tuned 7.91 (97%). At ½×: 4.48, 2.94, 4.13, 3.84.</li>
    <li><b>Two hands</b> (a slow "act" hand following a fast "want" hand, like a clock's hour and minute hands) did worse here: 6.2, 6.3 and 4.9 against 6.8 for one hand. This meadow has a fast spider and nothing that pays for patience.</li>
  </ul>

  <h2 id="clown">@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-8@@</p>
  <ul>
    <li><b>One trick per world: no.</b> On 256 fresh worlds one fixed attempt length (0.8&ndash;1.6 m) beats every rule that changes it (45 s against 65&ndash;90 s to the goal). Even a cheat that knows the true distance loses (49 s against 44). With no idea where the goal is, the hard part is the heading, and small corrections find it.</li>
    <li><b>A show where tricks come back: yes.</b> 64 worlds &times; 12 tricks; the bug remembers where it found the goal before. When tricks repeat, one committed walk to the remembered spot takes 19 s, walking that way in small steps 31 s, no memory 43 s. When they rarely repeat the big guess costs almost nothing (39.8 s against 39.2), so &ldquo;always guess&rdquo; wins and a trust counter has nothing to save.</li>
    <li><b>Trace-back</b> (the owner's &ldquo;tree balancing&rdquo;): the bug sums its own steps, and when the probes reach the goal the whole wandering path becomes one direct act from the entrance, refined each time it is reused. One repeated trick: 16 s against 13.5 s with exact memory and 36 s with none (48 worlds). With two spots it often walks the wrong shortcut and gains nothing yet.</li>
    <li><b>So pain comes next:</b> a wrong committed act has to cost something (a blind walk through thorns), or confidence and dopamine have no job.</li>
  </ul>
  <p class="note">@@AG:fields:p-9@@ <code>decide/clown.py</code>, <code>decide/clown_show.py</code>, <code>decide/clown_oracle.py</code>; results <code>decide/results/clown_*</code>; log 2026-12-09 20:25.</p>

  <h2 id="effort">@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-10@@ <b>hills</b> (the "Ground" switch; four round hills or hollows per meadow, grades up to about 0.4). Uphill the ground takes speed away, downhill it gives it. Between the brain's speed command and the legs sits an <b>effort body layer</b>: the shelf <b>effort cell</b> (the biped's trained slow low-pass, <a href="../biped/#effort">biped</a>) hears the grade under the bug and the speed it lacks, and the legs push harder uphill and hold back downhill. The body pays fatigue for the <b>push</b>, not for the ground speed. So the fatigue counter has to count the push: it now counts the legs' own copy of their drive (an efference copy), not the speed sense.</p>
  <p>@@AG:fields:p-11@@&ndash;@@AG:fields:p-12@@</p>
  <ul>
    <li><b>Counted fatigue against the body's.</b> Counting the push gives RMSE 0.06&ndash;0.07 with or without effort, at 1&times;&ndash;3&times;, the same as on the flat meadow. Counting the speed sense with effort on gives 0.16, because the counter misses what climbing costs. That bug is then exhausted 17 s a day against 10.</li>
    <li><b>Speed.</b> The effort cell evens it out: 0.76&ndash;0.79 m/s uphill against 0.60&ndash;0.63 without effort, and 0.70&ndash;0.73 downhill against 1.00&ndash;1.04.</li>
    <li><b>Points.</b> No clear change: 7.3&ndash;7.9 with effort against 7.3&ndash;8.2 without (seed spread about &plusmn;0.8). Braking downhill gives up speed the hills offered for free.</li>
  </ul>
  <p class="note">@@AG:fields:p-13@@ <code>decide/effort_body.py</code>, <code>decide/meadow.py</code> (HILLS, EFFORT), <code>decide/integrator.py</code> (FEED=drive), <code>decide/effort_meadow.py</code>; table <code>decide/results/effort/summary.md</code>; log 2026-12-09 effort into fatigue.</p>
  <h2 id="motion-shortfall">@@AG:fields:h2-5@@</h2>
  <p>@@AG:fields:p-14@@</p>
  <p>@@AG:fields:p-15@@</p>
  <label for="shortfall-case">@@AG:fields:label@@</label>
  <select id="shortfall-case">
    <option value="split_a">@@AG:fields:option@@</option>
    <option value="split_b">@@AG:fields:option-2@@</option>
    <option value="balanced">@@AG:fields:option-3@@</option>
    <option value="rest">@@AG:fields:option-4@@</option>
    <option value="forward_stall">@@AG:fields:option-5@@</option>
    <option value="reverse_stall">@@AG:fields:option-6@@</option>
    <option value="following">@@AG:fields:option-7@@</option>
    <option value="wrong_way">@@AG:fields:option-8@@</option>
  </select>
  <p id="shortfall-readout" class="note" aria-live="polite"></p>
  <script>
  (() => {
    const rows = {"rest":[0.0,0.0,0.0,0.0],"forward_stall":[0.428,0.0,0.276,81.0],"reverse_stall":[0.428,0.0,0.276,81.0],"following":[0.0,0.0,0.0,81.0],"wrong_way":[0.501,0.0,0.428,81.0],"split_a":[0.335,0.0,0.0,72.0],"balanced":[0.0,0.0,0.0,72.0],"split_b":[0.0,0.335,0.0,72.0]};
    const select = document.getElementById('shortfall-case');
    const readout = document.getElementById('shortfall-readout');
    function show() {
      const [a, b, pooled, effort] = rows[select.value];
      readout.textContent = `Local A ${a.toFixed(3)} · Local B ${b.toFixed(3)} · Pooled ${pooled.toFixed(3)} · Effort proxy ${effort}`;
    }
    select.addEventListener('change', show);
    show();
  })();
  </script>
  <h2>@@AG:fields:h2-6@@</h2>
  <div id="results"><p class="note">@@AG:fields:p-16@@</p></div>
  <div class="honest" id="honest"></div>
  <p class="note">@@AG:fields:p-17@@ <code>decide/</code> (meadow.py, choose.py, select_school.py, es_select.py, evaluate.py). Log: <code>log/2026-12-09/</code>, the decision volume entries. The browser brain matches Python to within 5e-4 on recorded senses, the counted drives included (<code>decide/toy_test.js</code>). Integrator: <code>decide/integrator.py</code>, <code>library/twoway.py</code>.</p>
</div>
</section>

<script src="../style/pyro.js"></script>
<script src="decide_parts.js"></script>
<script src="brain.js"></script>
<script src="../volume/moire_data.js"></script>
<script src="../volume/tree_core.js"></script>
<script src="../volume/beat_counter_data.js"></script>
<script src="../volume/beat_counter.js"></script>
<script src="../volume/attention.js"></script>
<script src="food_attention.js"></script>
<script src="../style/effortcell_parts.js"></script>
<script src="../style/effortcell.js"></script>
<script src="results.js"></script>
<script>
{
const P = window.DECIDE_PARTS, C = P.consts, {Brain} = window.DecideBrain;
// ---------------------------------------------------------------- the meadow (decide/meadow.py, one world; own random numbers)
let rs = 1;
const rnd = () => { rs |= 0; rs = rs + 0x6D2B79F5 | 0; let t = Math.imul(rs ^ rs >>> 15, 1 | rs); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const gauss = () => Math.sqrt(-2 * Math.log(rnd() + 1e-12)) * Math.cos(2 * Math.PI * rnd());
const disc = (r = C.R * 0.9) => { const a = rnd() * 2 * Math.PI, d = r * Math.sqrt(rnd()); return [d * Math.cos(a), d * Math.sin(a)]; };
function ring(objs) {   // brightness per column from [[bearing, dist], ...]
  const N = C.N, acc = 0.5 * 2 * Math.PI / N, b = new Array(N).fill(0);
  for (const [ang, d] of objs) { const c = Math.max(0, 1 - d / C.SEE), sz = Math.atan(C.SIZE / Math.max(d, 0.05));
    for (let i = 0; i < N; i++) { const dd = ((2 * Math.PI * i / N - ang + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; b[i] = Math.max(b[i], c * Math.exp(-dd * dd / (2 * (acc * acc + sz * sz)))); } }
  return b.map(x => 0.05 + 0.6 * x);
}
const listening = new URLSearchParams(location.search).get('listen') === '1';
const opt = {arm: 'dial', latch: 'feedback', drives: 'chain', seed: '1', speed: listening ? 1 : 3, ground: 'effort',
             vision: listening ? 'tree' : 'full', fork: listening, blink: listening};
// hills and effort (decide/meadow.py HILLS=1 + decide/effort_body.py; log 2026-12-09 effort into fatigue): 4 round hills (or hollows) per meadow;
// the ground speed is drive x (1 - KG grade); the effort body layer (the shelf effort cell, docs/style/effortcell.js) pushes harder uphill and
// holds back downhill; fatigue is paid for the drive, and the fatigue counter counts the drive copy (FEED=drive).
const EB = {KG: 1.0, CS: 1.2, CE: 0.5, KD: 1.6, NH: 4, HA: 1.4, HS: 2.2};
function grow(day) { let q = 104729 * day + 7; const r = () => { q = q + 0x6D2B79F5 | 0; let t = Math.imul(q ^ q >>> 15, 1 | q); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  return Array.from({length: EB.NH}, () => { const a = r() * 6.283, d = C.R * 0.85 * Math.sqrt(r()); return [d * Math.cos(a), d * Math.sin(a), (0.5 + 0.5 * r()) * EB.HA * (r() < 0.3 ? -1 : 1)]; }); }
const hgt = (H, x, y) => H.reduce((s, h) => s + h[2] * Math.exp(-((x - h[0]) ** 2 + (y - h[1]) ** 2) / (2 * EB.HS ** 2)), 0);
const hgrad = (H, x, y) => H.reduce((g, h) => { const dx = x - h[0], dy = y - h[1], e = h[2] * Math.exp(-(dx * dx + dy * dy) / (2 * EB.HS ** 2)); return [g[0] - dx / EB.HS ** 2 * e, g[1] - dy / EB.HS ** 2 * e]; }, [0, 0]);
let W, brain, day = 1;
function newWorld() {
  rs = 7919 * day + 13; const p = disc(C.R * 0.3); let sp; do sp = disc(); while (Math.hypot(sp[0] - p[0], sp[1] - p[1]) < C.CHASE_D + 1.5);
  W = {p, th: rnd() * 6.283, food: Array.from({length: C.NFOOD}, () => disc()), sp, sth: rnd() * 6.283, E: 0.7, F: 0.2, exh: false, alive: true, t: 0, eaten: 0,
       chase: 0, tired: 0, v: 0, ate: 0, trail: [], strail: [], how: '', choice: 'forage',
       H: opt.ground === 'flat' ? [] : grow(day), cell: opt.ground === 'effort' && window.EffortCell ? new EffortCell(+opt.seed) : null, grade: 0, D: 1, drive: 0};
  if (opt.fork) setupFork(W, day);
  W.attention = new FoodAttention(opt.vision);
  W.dark = false;
  W.firstMeal = null;
  brain = new Brain(P, opt.seed, opt.arm, opt.latch, opt.drives);
}
function obs() {
  const f = W.food.map(q => [Math.atan2(q[1] - W.p[1], q[0] - W.p[0]) - W.th, Math.hypot(q[0] - W.p[0], q[1] - W.p[1])]);
  const s = [[Math.atan2(W.sp[1] - W.p[1], W.sp[0] - W.p[0]) - W.th, Math.hypot(W.sp[0] - W.p[0], W.sp[1] - W.p[1])]];
  return {fe: ring(f), se: ring(s), hunger: 1 - W.E, fatigue: Math.min(1, Math.max(0, W.F)), speed: W.v / C.VMAX, drive: W.drive / C.VMAX, ate: W.ate, alive: W.alive};
}
function tick() {
  if (!W.alive) return;
  const senses = obs();
  W.dark = opt.blink && Math.round(W.t/C.DT)%10 >= 7;
  W.rawFood = W.dark ? senses.fe.map(() => .05) : senses.fe;
  senses.fe = W.attention.step(senses.fe, W.th, W.dark);
  W.eyeFood = senses.fe;
  const {arrow, speed} = brain.step(senses), DT = C.DT;
  const om = Math.max(-C.TURN_MAX, Math.min(C.TURN_MAX, C.TURN_K * Math.atan2(arrow[1], arrow[0])));
  let v = C.VMAX * Math.max(0, Math.min(1, speed)); if (W.exh) v = Math.min(v, C.EXH_V);
  W.th += om * DT; let drv = v;
  if (W.H.length) { const g = hgrad(W.H, W.p[0], W.p[1]); W.grade = g[0] * Math.cos(W.th) + g[1] * Math.sin(W.th);
    if (W.cell) { const E = W.cell.step(Math.max(-0.5, Math.min(0.5, EB.CS * W.grade + EB.CE * (v - W.v) / C.VMAX))); W.D = Math.max(0.4, Math.min(1.8, 1 + EB.KD * E)); drv = v * W.D; if (W.exh) drv = Math.min(drv, C.EXH_V); }
    v = Math.max(0, Math.min(1.6 * C.VMAX, drv * (1 - EB.KG * W.grade))); }
  W.v = v; W.drive = drv;
  W.p = [W.p[0] + v * DT * Math.cos(W.th), W.p[1] + v * DT * Math.sin(W.th)];
  const r = Math.hypot(...W.p); if (r > C.R) { W.p = W.p.map(x => x * C.R / r); W.th = Math.atan2(-W.p[1], -W.p[0]) + (rnd() * 2 - 1); }
  W.E -= DT / C.STARVE; W.F += DT * C.TIRE * (drv / C.VMAX) ** 2; if (v < C.STILL * C.VMAX) W.F -= DT * C.REST_F; W.F = Math.max(0, Math.min(1, W.F));
  W.exh = W.F >= 1 ? true : W.F < C.EXH_OFF ? false : W.exh;
  W.ate = 0; W.food.forEach((q, j) => { if (Math.hypot(q[0] - W.p[0], q[1] - W.p[1]) < C.EAT_D) { W.eaten++; W.ate++; W.E = Math.min(1, W.E + C.EAT_E); W.food[j] = disc(); } });
  const sv = [W.p[0] - W.sp[0], W.p[1] - W.sp[1]], sd = Math.hypot(...sv), chasing = sd < C.CHASE_D && W.tired <= 0 && W.chase < C.CHASE_T;
  if (W.ate && W.firstMeal === null) W.firstMeal = W.t + DT;
  W.chase = chasing ? W.chase + DT : sd > C.CHASE_D + 1 ? 0 : W.chase;
  if (W.chase >= C.CHASE_T && W.tired <= 0) W.tired = C.TIRED_T; else W.tired -= DT; if (W.tired > 0) W.chase = 0;
  W.sth = chasing ? Math.atan2(sv[1], sv[0]) : W.sth + gauss() * 0.6 * Math.sqrt(DT); W.chasing = chasing;
  const sv2 = chasing ? C.SPIDER_V : C.WANDER_V; W.sp = [W.sp[0] + sv2 * DT * Math.cos(W.sth), W.sp[1] + sv2 * DT * Math.sin(W.sth)];
  const rr = Math.hypot(...W.sp); if (rr > C.R) { W.sp = W.sp.map(x => x * C.R / rr); W.sth = Math.atan2(-W.sp[1], -W.sp[0]); }
  if (Math.hypot(W.p[0] - W.sp[0], W.p[1] - W.sp[1]) < C.CATCH) { W.alive = false; W.how = 'caught by the spider'; }
  if (W.E <= 0) { W.alive = false; W.how = 'starved'; }
  W.t += DT; const L = brain.last; W.choice = opt.arm === 'blend' ? 'blend' : (L.gf > 0.5 ? 'flee' : L.gr > 0.5 ? 'rest' : 'forage');
  if (W.t >= C.SECS) { W.alive = false; W.how = 'survived the day'; }
}
// ---------------------------------------------------------------- drawing (docs/style/pyro.js: the owner's pyrography style)
const cv = document.getElementById('cv'), cx = cv.getContext('2d'), bd = document.getElementById('board'), bx = bd.getContext('2d');
const PY = Pyro.kit(cx), PB = Pyro.kit(bx); let cw = 0, ch = 0, sc = 20, ox = 0, oy = 0;
function size() { const r = cv.getBoundingClientRect(), d = devicePixelRatio || 1; cv.width = r.width * d; cv.height = r.height * d; cx.setTransform(d, 0, 0, d, 0, 0);
  cw = r.width; ch = r.height; sc = Math.min(cw / (2 * C.R * 1.25), ch / (2 * C.R * 0.95)); ox = cw / 2; oy = ch * 0.44; }
const iso = (x, y, z = 0) => [ox + (x - y) * 0.72 * sc, oy + (x + y) * 0.40 * sc - z * sc];   // the floating meadow, seen at an angle
const TINT = {forage: 'moss', flee: 'ember', rest: 'sea', blend: 'ochre'};
function drawScene() {
  PY.ground(cw, ch);
  const rim = [], under = [];
  for (let i = 0; i <= 64; i++) { const a = i / 64 * 2 * Math.PI; rim.push(iso(C.R * Math.cos(a), C.R * Math.sin(a))); under.push(iso(0.6 * C.R * Math.cos(a), 0.6 * C.R * Math.sin(a), -2.6 - 0.6 * Math.cos(3 * a))); }
  // the underside: a hanging clump of soil and roots (a floating island), drawn first so the meadow covers its top
  const base = iso(0, 0, -6.5), front = rim.filter(q => q[1] >= oy - 1).sort((a, b) => a[0] - b[0]);
  cx.save(); cx.beginPath(); front.forEach((q, i) => i ? cx.lineTo(q[0], q[1]) : cx.moveTo(q[0], q[1]));
  cx.quadraticCurveTo(base[0] + sc * 3, base[1] - sc * 0.5, base[0], base[1]); cx.quadraticCurveTo(base[0] - sc * 3, base[1] - sc * 0.5, front[0][0], front[0][1]);
  cx.fillStyle = Pyro.tint('clay', 0.28); cx.fill(); cx.restore();
  PY.stipple(base[0], (base[1] + oy) / 2 + sc * 1.6, sc * 4.6, {ry: sc * 1.6, n: 320, seed: 5, a: 0.6});
  for (let k = 0; k < 9; k++) { const q = front[Math.round((k + 0.5) / 9 * (front.length - 1))], m = [(q[0] + base[0]) / 2 + (k - 4) * 4, (q[1] + base[1]) / 2 + 6];
    PY.line([q, m, [base[0] + (k - 4) * 2, base[1] + 8 + (k % 3) * 6]], {w: 1.0, a: 0.65, seed: 40 + k}); }
  PY.line(rim, {w: 1.6, a: 0.9, seed: 3, ends: false});
  cx.save(); cx.beginPath(); rim.forEach((q, i) => i ? cx.lineTo(q[0], q[1]) : cx.moveTo(q[0], q[1])); cx.closePath(); cx.fillStyle = Pyro.tint('moss', 0.10); cx.fill(); cx.restore();
  for (let k = 0; k < 40; k++) { const a = (k * 2.39996) % 6.283, d = C.R * 0.95 * Math.sqrt((k * 0.618) % 1), q = iso(d * Math.cos(a), d * Math.sin(a)); PY.line([[q[0] - 2, q[1]], [q[0], q[1] - 4], [q[0] + 2, q[1]]], {w: 0.8, a: 0.45, seed: 100 + k, ends: false}); }
  // hills: contour threads and stippled flanks (away from the light, upper left); hollows dashed
  W.H.forEach((h, j) => { for (const f of [0.25, 0.55, 0.85]) { const rr = EB.HS * Math.sqrt(-2 * Math.log(f)), pts = [];
      for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.283, x = h[0] + rr * Math.cos(a), y = h[1] + rr * Math.sin(a); if (Math.hypot(x, y) < C.R) pts.push(iso(x, y, 0.35 * hgt(W.H, x, y))); }
      if (pts.length > 2) PY.line(pts, {w: 0.9, a: h[2] > 0 ? 0.45 : 0.3, seed: 300 + j * 7 + Math.round(f * 10), ends: false}); }
    const c = iso(h[0] + 0.8, h[1] + 0.8, 0.35 * hgt(W.H, h[0], h[1])); PY.stipple(c[0], c[1], sc * 1.4, {ry: sc * 0.8, n: 60, seed: 330 + j, a: h[2] > 0 ? 0.45 : 0.25}); });
  const hz = (x, y) => W.H.length ? 0.35 * hgt(W.H, x, y) : 0;
  // Draw the sampled world bearing, clipped to the meadow rim.
  const eye = W.attention;
  if (opt.vision !== 'full' && Number.isFinite(eye.angle) && W.t > 0) {
    const dx = Math.cos(eye.angle), dy = Math.sin(eye.angle), [x, y] = W.p;
    const dot = x * dx + y * dy;
    const end = Math.min(C.SEE, Math.sqrt(Math.max(0, C.R*C.R - x*x - y*y + dot*dot)) - dot);
    const point = d => iso(x + d*dx, y + d*dy, hz(x + d*dx, y + d*dy) + 0.12);
    const tint = eye.heard ? 'ember' : eye.locked ? 'rust' : 'clay';
    const tip = point(end);
    cx.save();
    cx.beginPath();
    rim.forEach((q, i) => i ? cx.lineTo(...q) : cx.moveTo(...q));
    cx.clip();
    cx.beginPath();
    cx.moveTo(...point(0));
    for (let k = -8; k <= 8; k++) {
      const a = eye.angle + k * Math.PI / 48;
      const u = x + C.SEE * Math.cos(a), v = y + C.SEE * Math.sin(a);
      cx.lineTo(...iso(u, v, hz(u, v) + 0.12));
    }
    cx.closePath();
    cx.fillStyle = Pyro.tint(tint, eye.locked ? 0.24 : 0.13);
    cx.fill();
    cx.restore();
    PY.line([point(0), tip], {tint, w:eye.locked ? 2.4 : 1.4, a:0.92, seed:213});
    PY.smudge(...tip, 6, 5, {tint, a:0.55});
  }
  // Food remains edible while its cue is dark.
  if (!W.dark) W.food.forEach((q, j) => { const s = iso(q[0], q[1], hz(q[0], q[1])); PY.ball(s[0], s[1] - 3, 3.4, {seed: 20 + j}); PY.smudge(s[0], s[1] - 3, 6, 5, {tint: 'ochre', a: 0.35}); });
  // trails
  if (W.trail.length > 1) PY.trail(W.trail.map(q => iso(q[0], q[1])), {w: 1.4, a: 0.5});
  if (W.strail.length > 1) PY.trail(W.strail.map(q => iso(q[0], q[1])), {w: 1.2, a: 0.35, tint: 'plum'});
  // spider: round body and eight legs
  { const s = iso(W.sp[0], W.sp[1], hz(W.sp[0], W.sp[1])); if (W.chasing) PY.smudge(s[0], s[1], 16, 9, {tint: 'ember', a: 0.25});
    for (let k = 0; k < 8; k++) { const a = W.sth + (k < 4 ? 1 : -1) * (0.5 + (k % 4) * 0.45), l = 0.55, kn = 0.32;
      const p1 = iso(W.sp[0] + kn * Math.cos(a), W.sp[1] + kn * Math.sin(a), 0.25), p2 = iso(W.sp[0] + l * Math.cos(a + (k < 4 ? 0.3 : -0.3)), W.sp[1] + l * Math.sin(a + (k < 4 ? 0.3 : -0.3)));
      PY.leg([s, p1, p2], 0.9, {seed: 60 + k}); }
    PY.ball(s[0], s[1] - 2, 5.5, {seed: 9}); PY.wash(g => { g.arc(s[0], s[1] - 2, 5.5, 0, 6.283); }, 'plum', 0.35); }
  // the bug: a three-part body as an outlined tube, six short legs; a soft wash shows its choice
  { const c = Math.cos(W.th), s_ = Math.sin(W.th), at = (u, w = 0) => iso(W.p[0] + u * c - w * s_, W.p[1] + u * s_ + w * c, 0.12 + hz(W.p[0], W.p[1]));
    const ph = W.t * 9 * (W.v / C.VMAX);
    for (let k = 0; k < 6; k++) { const u = -0.12 + 0.12 * (k % 3), sd = k < 3 ? 1 : -1, sw = 0.08 * Math.sin(ph + k * 2.1); PY.leg([at(u), at(u + 0.08 + sw, sd * 0.18), at(u + 0.12 + sw, sd * 0.3)], 0.7, {seed: 80 + k}); }
    const b = at(0); PY.smudge(b[0], b[1], 14, 9, {tint: TINT[W.choice], a: 0.45});
    PY.tube([at(-0.4), at(-0.12), at(0.14), at(0.36)], [4.4, 6, 4.6, 3.2], {seed: 7});
    PY.line([at(0.3), at(0.5, 0.12)], {w: 0.9, seed: 71}); PY.line([at(0.3), at(0.5, -0.12)], {w: 0.9, seed: 72});
    if (W.choice === 'rest') PY.label('z', b[0] + 10, b[1] - 12, {a: 0.8}); }
  if (!W.alive) PY.label(W.how + ' · press "new meadow"', 14, ch - 16, {a: 0.9});
}
function gauge(K, x, y, w, v, label, tint, seed) {
  const vv = Math.max(0, Math.min(1, v || 0)); if (vv * w > 1) { K.wash(g => g.rect(x, y, vv * w, 10), tint, 0.55); K.hatch(x, y, vv * w, 10, {gap: 3, a: 0.5}); }
  K.line([[x, y], [x + w, y], [x + w, y + 10], [x, y + 10]], {close: true, w: 1.1, a: 0.8, seed});
  bx.fillStyle = Pyro.ink(0.9); bx.fillText(`${label} ${isNaN(v) ? '—' : v.toFixed(2)}`, x + w + 8, y + 9);
}
function drawBoard() {
  const c = bx; PB.ground(440, 350); c.font = '14px "Alegreya Sans", system-ui, sans-serif'; c.fillStyle = Pyro.ink(0.9);
  const L = brain.last, held = L.held ?? 0;
  c.fillText('drives (into the gate cells)', 16, 22);
  if (opt.drives === 'chain') {
    gauge(PB, 16, 34, 110, L.hunger ?? 0.3, `hunger · counted (body ${(1 - W.E).toFixed(2)})`, 'ochre', 11);
    gauge(PB, 16, 56, 110, L.fatigue ?? 0.2, `fatigue · counted (body ${W.F.toFixed(2)})`, 'clay', 12);
  } else {
    gauge(PB, 16, 34, 110, 1 - W.E, 'hunger · read from the body', 'ochre', 11);
    gauge(PB, 16, 56, 110, W.F, 'fatigue · read from the body', 'clay', 12);
  }
  gauge(PB, 16, 78, 110, L.fear, 'fear · shelf hold cell', 'ember', 13);
  gauge(PB, 16, 100, 110, held, opt.latch === 'feedback' ? 'held · trained feedback' : opt.latch === 'bit' ? 'held · trained ring bit' : opt.latch === 'cmp' ? 'held · bit + trained comparators' : 'held · hand latch', 'sea', 14);
  PB.arrow(220, 126, 220, 150, {w: 1.2});
  c.fillText(opt.arm === 'dial' ? 'the choice dial (a head on a ring)' : opt.arm === 'trained' ? 'two trained gate cells' : opt.arm === 'hand' ? 'hand rule (the teacher)' : 'no gates: arrows summed', 16, 146);
  if (opt.arm === 'dial' && brain.dial) {        // the dial: 12 slices of the two-way relay; the head is the half that points (+), drawn as a hand
    const cx = 338, cy = 192, r = 38, d = brain.dial, ph = [['forage', 0, 'moss'], ['flee', 2 * Math.PI / 3, 'ember'], ['rest', 4 * Math.PI / 3, 'sea']];
    PB.circle(cx, cy, r, {w: 1.2});
    for (let i = 0; i < d.n; i++) { const a = 2 * Math.PI * i / d.n, x = d.ar[i][0], px = cx + r * Math.cos(a), py = cy - r * Math.sin(a);
      if (x > 0) PB.smudge(px, py, 4 + 5 * x, 4 + 5 * x, {tint: 'ochre', a: 0.35 + 0.4 * x}); PB.knot(px, py); }
    for (const [name, a, tint] of ph) { const px = cx + (r + 16) * Math.cos(a), py = cy - (r + 16) * Math.sin(a); PB.smudge(px, py, 16, 8, {tint, a: 0.3}); c.fillStyle = Pyro.ink(0.85); c.fillText(name, px - 16, py + 4); }
    const hd = L.head ?? 0; PB.arrow(cx, cy, cx + (r - 10) * Math.cos(hd), cy - (r - 10) * Math.sin(hd), {w: 1.6});
    c.fillStyle = Pyro.ink(0.9);
  }
  if (opt.arm !== 'blend') { gauge(PB, 16, 160, 110, L.gf, 'g_flee', 'ember', 15); gauge(PB, 16, 182, 110, L.gr, 'g_rest', 'sea', 16); }
  c.fillText('choice', 16, 226); PB.smudge(90, 222, 30, 12, {tint: TINT[W.choice], a: 0.5}); c.font = '18px Alegreya, Georgia, serif'; c.fillText(W.choice, 72, 228);
  c.font = '13px "Alegreya Sans", system-ui, sans-serif'; c.fillStyle = Pyro.ink(0.75);
  c.fillText('steer = forage + g_flee × (flee − forage) · speed = 1 − g_rest', 16, 258);
  c.fillText(`energy ${W.E.toFixed(2)} · ${W.exh ? 'EXHAUSTED · ' : ''}t ${W.t.toFixed(0)} s of ${C.SECS}`, 16, 280);
  if (W.H.length) { c.font = '13px "Alegreya Sans", system-ui, sans-serif';
    gauge(PB, 16, 296, 110, 0.5 + W.grade, `grade under the bug (${W.grade >= 0 ? 'uphill' : 'downhill'})`, 'clay', 17);
    gauge(PB, 16, 318, 110, W.cell ? (W.D - 0.4) / 1.4 : NaN, W.cell ? `effort cell: drive ×${W.D.toFixed(2)}, ground ${W.v.toFixed(2)} m/s` : 'effort (off)', 'rust', 18); }
}
// ---------------------------------------------------------------- loop and controls
let last = performance.now(), debt = 0, frameN = 0;
const columns = document.getElementById('columns'), bearing = document.getElementById('bearing');
// The back column wraps at the two ends of the strip. Positive yaw turns clockwise on the projected meadow.
const strips = Array.from({length:25}, (_, j) => {
  const bar = solid => {
    const r = document.createElementNS(columns.namespaceURI, 'rect');
    r.setAttribute('x',15*j-(solid?4:6)); r.setAttribute('width',solid?8:12);
    r.setAttribute('fill',solid?'var(--ember)':'none');
    if (!solid) r.setAttribute('stroke','currentColor');
    columns.append(r);
    return r;
  };
  return [bar(false), bar(true)];
});
function drawRetina() {
  strips.forEach((pair,j) => pair.forEach((r,k) => {
    const value = (k ? W.eyeFood : W.rawFood)?.[(j+12)%24] ?? .05;
    const h = Math.max(0,(value-.05)*85);
    r.setAttribute('height',h); r.setAttribute('y',74-h);
    r.style.visibility = h < .2 ? 'hidden' : 'visible';
  }));
  const [x,y] = brain.vf;
  bearing.style.visibility = Math.hypot(x,y) < .01 ? 'hidden' : 'visible';
  bearing.setAttribute('transform','translate('+(180+Math.atan2(y,x)*180/Math.PI)+' 0)');
}
let paused = false;
const pauseButton = document.getElementById('pause');
function pause(value) {
  paused = value;
  pauseButton.textContent = value ? 'Play' : 'Pause';
  debt = 0;
}
pauseButton.onclick = () => pause(!paused);
document.getElementById('one').onclick = () => { pause(true); tick(); };
const charge = document.getElementById('charge'), signal = document.getElementById('signal'), meal = document.getElementById('meal');
function showAttention() {
  const eye = W.attention, full = opt.vision === 'full';
  const state = full ? 'Full ring' : eye.heard ? 'Hit' : eye.locked ? 'Holding' : 'Scanning';
  const level = Math.min(1, Math.max(0, eye.level || 0));
  charge.hidden = full;
  charge.firstElementChild.style.transform = 'scaleX(' + level + ')';
  const meter = full ? '' : ' · ' + (opt.vision === 'instant' ? 'instant ' : 'relay ') + Math.round(100*level) + '%';
  signal.textContent = state + meter + (W.dark ? ' · dark' : '');
  meal.textContent = 'Day ' + day + ' · ' + (W.firstMeal === null ? 'No bite yet' : 'First bite at ' + W.firstMeal.toFixed(1) + ' s') + ' · ' + W.eaten + ' eaten';
}
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000); last = now; if (!paused) debt += dt * opt.speed; let n = 0;
  while (debt > C.DT && n < 60) { tick(); debt -= C.DT; n++; if (W.alive && (n % 2 === 0)) { W.trail.push(W.p.slice()); W.strail.push(W.sp.slice()); if (W.trail.length > 160) W.trail.shift(); if (W.strail.length > 160) W.strail.shift(); } }
  if (n >= 60) debt = 0;
  drawScene(); drawBoard();
  showAttention();
  drawRetina();
  document.getElementById('r1').textContent = `day ${day}: ${W.eaten} food eaten${W.alive ? '' : ' · ' + W.how}`;
  document.getElementById('r2').textContent = `${opt.arm === 'dial' ? 'choice dial (two-way ring seed ' + opt.seed + ')' : opt.arm === 'trained' ? 'trained gates (seed ' + opt.seed + ')' : opt.arm === 'hand' ? 'hand rule' : "today's blend"} · eye and hold seed ${opt.seed} · memory: ${opt.latch === 'feedback' ? 'feedback with comparator 2' : opt.latch === 'bit' ? 'trained ring bit' : opt.latch === 'cmp' ? 'ring bit set and reset by a trained compare part' : 'hand latch'} · drives: ${opt.drives === 'chain' ? 'counted' : 'from the body'}`;
  requestAnimationFrame(frame);
}
function group(attr, key, conv) { document.querySelectorAll(`button[data-${attr}]`).forEach(b => b.onclick = () => {
  document.querySelectorAll(`button[data-${attr}]`).forEach(x => x.classList.toggle('on', x === b)); opt[key] = conv ? conv(b.dataset[attr]) : b.dataset[attr]; if (key !== 'speed') newWorld(); }); }
group('a', 'arm'); group('g', 'ground'); group('l', 'latch'); group('d', 'drives'); group('s', 'seed'); group('v', 'speed', Number);
document.getElementById('nw').onclick = () => { day++; newWorld(); };
const blink = document.getElementById('blink');
function syncEyes() {
  for (const [attr, value] of [['vision', opt.vision], ['fork', Number(opt.fork)], ['v', opt.speed]]) {
    document.querySelectorAll('button[data-' + attr + ']').forEach(b => {
      const on = b.dataset[attr] === String(value);
      b.classList.toggle('on', on);
      if (attr !== 'v') b.setAttribute('aria-pressed', on);
    });
  }
  blink.checked = opt.blink;
}
function replay() { debt = 0; syncEyes(); newWorld(); }
document.querySelectorAll('button[data-vision]').forEach(b => b.onclick = () => { opt.vision = b.dataset.vision; replay(); });
document.querySelectorAll('button[data-fork]').forEach(b => b.onclick = () => { opt.fork = b.dataset.fork === '1'; replay(); });
blink.onchange = () => { opt.blink = blink.checked; replay(); };
document.getElementById('restart').onclick = replay;
if (listening) {
  document.querySelector('h1').textContent = 'Two bites and a listening tree';
  document.querySelector('.lede').textContent = 'Two meals lie equally far away. Watch the fan of light when the food goes dark. Will the bug keep looking in the same direction? The tree filters only the food eye. The bug still decides when to flee or rest.';
}
syncEyes();
if (window.DECIDE_RESULTS) { document.getElementById('results').insertAdjacentHTML('beforeend', window.DECIDE_RESULTS.table); document.getElementById('honest').innerHTML = window.DECIDE_RESULTS.honest; }
addEventListener('resize', size); size(); newWorld(); requestAnimationFrame(frame);
}
</script>
<script src="../style/pin.js" data-pin=".stage .fig"></script>
</body>
</html>
