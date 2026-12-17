<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="How small skills are trained alone in mini schools, frozen on a shelf, and stacked: each new school stands on earlier ones, and creatures are built from shelf parts. With the real examples, what failed and what fixed it.">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f3efe6,#16130f);--panel:light-dark(#fbf8f1,#211c16);--ink:light-dark(#2b1d12,#efe4d2);--mute:light-dark(#6b5a49,#b3a28c);--line:light-dark(#ddd2bf,#3a3128);--acc:light-dark(#7a3b1e,#d9925f);--bad:light-dark(#a3361f,#e8795f)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:1220px;margin:0 auto;padding:clamp(16px,4vw,40px) max(4vw,16px) 80px}
h1,h2,h3{font-family:Georgia,"Iowan Old Style","Palatino Linotype",serif;font-weight:600;line-height:1.15;text-wrap:balance}
h1{font-size:clamp(30px,5vw,44px);margin:0 0 10px}
h2{font-size:clamp(21px,3vw,27px);margin:0 0 8px}
h3{font-size:18px;margin:16px 0 4px}
p{margin:0 0 12px;max-width:66ch}
a{color:var(--acc)}
.num{font:600 13px/1 system-ui;letter-spacing:.08em;text-transform:uppercase;color:var(--acc);margin-bottom:6px}
.lede{font-size:19px;max-width:64ch}
.mute{color:var(--mute)}.small{font-size:14.5px}
.stage{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(16px,2.5vw,36px);margin-top:22px}
.fig{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:12px;display:flex;flex-direction:column;gap:8px;min-height:460px}
.fig canvas{width:100%;height:0;flex:1 1 auto;min-height:340px;display:block;cursor:pointer}
@media(max-width:900px){.fig canvas{min-height:520px}}
.ctl{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.ctl button{font:600 14px system-ui;padding:6px 12px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}
.ctl button.on{background:var(--acc);color:var(--panel);border-color:var(--acc)}
.legend{font-size:13.5px;color:var(--mute);line-height:1.45;min-height:3.2em}
.legend b{color:var(--ink)}
@media(max-width:900px){.stage{grid-template-columns:minmax(0,1fr)}.stage .fig{order:-1}}
@media(min-width:901px){.stage .fig{position:sticky;top:10px;align-self:start;height:calc(100vh - 20px);max-height:680px}}
section.st{padding:22px 0 26px;border-top:1px solid var(--line)}
section.st:first-child{border-top:0;padding-top:0}
section.st.cur h2{color:var(--acc)}
ol.recipe{padding-left:22px;max-width:66ch}ol.recipe li{margin:0 0 6px}
ul{max-width:66ch;padding-left:20px}ul li{margin:0 0 5px}
table{border-collapse:collapse;margin:10px 0 14px;font-size:14.5px}
th,td{padding:5px 10px 5px 0;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--mute);font-weight:600}
.honest{margin:12px 0;padding:10px 14px;border-left:3px solid var(--mute);background:var(--panel);font-size:15px;max-width:66ch}
.fail{color:var(--bad);font-weight:600}
code{font:0.9em ui-monospace,"Cascadia Code",Consolas,monospace}
footer{margin-top:48px;padding-top:16px;border-top:1px solid var(--line);font-size:14.5px;color:var(--mute)}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<div class="wrap">
<p class="num">@@AG:fields:p@@</p>
<h1>@@AG:fields:h1@@</h1>
<p class="lede">@@AG:fields:p-2@@</p>
<p class="small mute">@@AG:fields:p-3@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/SCHOOLS.md"><code>SCHOOLS.md</code></a> in the repository. Background: <a href="../method/#school">the method</a>, <a href="../catalog/">the parts shelves</a>.</p>

<div class="stage">
<div>

<section class="st" data-focus="*" data-mode="cycle">
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@ <b>school</b> is a training run for one skill, small enough to judge in one line: "every slice copies the slice before it one tick later", or "the steer is within 0.10 of the teacher's". It has:</p>
<ul>
<li>a <b>part</b>: one slice of points (a ring of 16 neurons) repeated as a chain, closed as a ring, or a few slices as a cell;</li>
<li>a <b>world</b> where only this skill scores, with only the senses it needs;</li>
<li>a <b>teacher</b>: a reference scaffold, a designed signal, or a part already on the shelf;</li>
<li>a <b>bar</b>, written before the run, and at least 3 seeds.</li>
</ul>
<p>@@AG:fields:p-6@@ <b>operation</b> (a ring, a twist, a mirror) with no training; grey marks supplied interfaces and sensory scaffolds. The strip below it shows one school running. Click any part to read its story.</p>
</section>

<section class="st" data-focus="clock,wave,relay,seek,leg,bug" data-mode="cycle">
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-7@@</p>
<h3>@@AG:fields:h3@@</h3>
<p>@@AG:fields:p-8@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/SCHOOLS.md#agent-roles">Agent roles and handoff</a></p>
<p>@@AG:fields:p-9@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/REVIEWER.md">Reviewer role</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/main/BACKLOG.md">Replacement backlog</a></p>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-10@@<a href="../critters/">critters toy</a>).</p>
<ul>
<li><b>Each school is cheap.</b> A part has a few hundred numbers and trains in minutes on one CPU thread.</li>
<li><b>Failure is local.</b> With every library part except the legs the bug ate 15.6 food a minute, above the hand-made bug (13.8). With the library legs too, 7.1. Swapping one part at a time pointed at the leg school in one afternoon (8 seed mixes × 10 worlds).</li>
<li><b>Each pass makes the next school smaller.</b> The medulla did not have to learn what change is; the lamina below it already gives it. The tentacle's bend cell did not have to learn to feel; the skin gives it a clean field.</li>
<li><b>One generic school can carry a creature.</b> The <a href="../fly/">fruit fly</a> flies on five copies of one arrow adder (a + b, or a − b through a seam), a two-minute school with nothing about flight in it, plus the shelf's bearing eye: 18.7–21.2 fruit per 20 s against 23.7 for the hand controller, 3 of 3 seeds, no crashes at 1×–3× density.</li>
</ul>
</section>

<section class="st" data-focus="relay" data-mode="cycle">
<h2>@@AG:fields:h2-4@@</h2>
<p>@@AG:fields:p-11@@</p>
<p>@@AG:fields:p-12@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/SCHOOLS.md#how-to-choose-a-research-question">Worked decisions in the agent guide</a></p>
<h2>@@AG:fields:h2-5@@</h2>
<p>@@AG:fields:p-13@@ <code>1100</code> represents 2. Shift a 1 in from the left and the chain becomes <code>1110</code>, which reads 3. Counting first and then incrementing gives the same answer. Check that agreement for every allowed operation and state.</p>
<p>@@AG:fields:p-14@@ <code>0011</code> also reads 2, yet the same shift gives <code>1001</code>, still 2. The counter abstraction depends on the filled slices staying together at the left. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/SCHOOLS.md#how-to-abstract-a-problem-with-a-homomorphism">Worked counter and fish examples</a></p>
<h2>@@AG:fields:h2-6@@</h2>
<ol class="recipe">
<li><b>Name the reaction or operation.</b> State the inputs, the expected port response and when it should rise, persist or release.</li>
<li><b>Check the shelf</b> (<code>python library/lib.py</code>): which frozen parts can be this school's input or world? Can an operation do the job with no school at all?</li>
<li><b>Write the design and predictions</b> in the log before running. Identify the matched baseline and set aside fresh cases for the final test.</li>
<li><b>Lay the part on the port</b>: inputs arrive in field slices, outputs are arrows read from the part's own points. No trained read-out.</li>
<li><b>Train with averaged links at mixed density</b> (½× to 3× points, jittered). If nothing learns, density 1 first.</li>
<li><b>Test off the trained point</b>: other densities, other sizes, unseen inputs, late input, and in the board that will use it.</li>
<li><b>Report the port and board results separately.</b> For a reaction, compare the live body on matched worlds with the urge active and held neutral. Record the checkpoint’s shelf status and how many independent training starts passed. Then the next school stands on it.</li>
</ol>
<p class="small mute">@@AG:fields:p-15@@</p>
</section>

<section class="st" data-focus="relay,wave" data-mode="density">
<h2>@@AG:fields:h2-7@@</h2>
<p>@@AG:fields:p-16@@ <b>sum</b> what each point hears. Packed 2× or 3× denser, or with its points moved by 2–5%, the shelf relay then followed only 8–42% of slices (3 seeds). New volume schools divide incoming contributions by density and vary density during training. The relay school sampled ½×, ¾×, 1×, 2× or 3× copies of each point, each copy jittered by 0.05.</p>
<p>@@AG:fields:p-17@@</p>
<p class="honest"><b>Not for every part yet.</b> Cells lose precision under the rule: the averaged seek is 0 of 9 under its bar even with 6× the steps, and in the bug it costs a third of the food. The old seek stays on the shelf. A recipe for cells is open.</p>
</section>

<section class="st" data-focus="lamina,medulla,motion" data-mode="curriculum">
<h2>@@AG:fields:h2-8@@</h2>
<p>@@AG:fields:p-18@@ <b>lamina</b> school teaches one ring to give each column's own change (3 of 3 seeds, correlation 0.91–0.98 at 1×–3×). Then it is frozen, and the <b>medulla</b> school trains a second ring on top of it to read motion, with no hand-made input at all.</p>
<p>@@AG:fields:p-19@@ <span class="fail">0 of 7 starts</span> with density varied from step 1. Three changes, one at a time, fixed it:</p>
<ol class="recipe">
<li><b>Curriculum:</b> 1,000 steps at density 1, then mixed densities.</li>
<li><b>A relay port:</b> each medulla column also hears its own lamina column one tick late (4 of 4 learn, against 3 of 4 without).</li>
<li><b>Train where the skill lives:</b> at 1×–3×. Motion compares neighbouring columns in time, and at ½× each column keeps only 8 random points; that is a known limit, on the datasheet.</li>
</ol>
<p>@@AG:fields:p-20@@ <a href="../vision/#stack">Vision schools</a></p>
</section>

<section class="st" data-focus="clock,nangle,mult,twistbug,bearing" data-mode="op">
<h2>@@AG:fields:h2-9@@</h2>
<p>@@AG:fields:p-21@@</p>
<ul>
<li><b>Clock:</b> the wave part closed into a ring, kicked once, keeps a sine. No school. It holds only at 7 + 1 slices (period 16), so the leg school was taught periods 12–28 to cover it.</li>
<li><b>Multiplier:</b> a flat cell trained to output a·b <span class="fail">failed, 0 of 3</span> (RMSE 0.10–0.38). A <b>twist join</b> turns the arrow (a, 0) by an angle; a tiny school only maps the number b to that angle (5 of 6 seeds). The product is then within 0.019–0.033, and a·b·c through two twists within 0.016–0.022. The legs use it for their turning gain.</li>
<li><b>Bearing:</b> one eye ring trained at 12 units is right only at 12. A crossing between two layers did not help (<span class="fail">3 of 3 fail</span>). The <b>mirror pair</b>, the ring plus its mirror image, is right at 8–32 units in 3 of 3.</li>
</ul>
<p>@@AG:fields:p-22@@ <a href="../volume/seams.html">seams</a> again: the shape does the operation.</p>
</section>

<section class="st" data-focus="port,seek" data-mode="port">
<h2>@@AG:fields:h2-10@@</h2>
<p>@@AG:fields:p-23@@ <b>arrow</b> is read from the points' places, (2/16) Σ a<sub>k</sub>(cos θ<sub>k</sub>, sin θ<sub>k</sub>), and written clean into the next part's field slice. Parts trained apart, with no shared teacher, join through it: 20 of 20 pairs of wave parts, 9 of 9 sender and receiver pairs on the tentacle.</p>
<p>@@AG:fields:p-24@@ <b>Check that the bar can be reached through the port before blaming the part.</b></p>
</section>

<section class="st" data-focus="skin,bend,tentacle" data-mode="es">
<h2>@@AG:fields:h2-11@@</h2>
<p>@@AG:fields:p-25@@ <b>one</b> part with the rest frozen, by evolution strategy: try small changes in ± pairs, rank them by the outcome, step toward the better ones.</p>
<ul>
<li>The tentacle's bend cell, fine-tuned on "is the object held", with steps of size 0.02: <span class="fail">worse in 2 of 3 seeds</span>. The changed copies scored far below the centre; the steps broke the cell.</li>
<li>With steps of 0.005, a small learning rate (0.002) and the best kept on a fixed check set: <b>+13 to +17 points</b> on 16 segments with the port on at once, 3 of 3.</li>
<li>The skin under it had the same story in shape form: a skin learned at one spacing made false touches at others; the <b>drum skin</b> trains only each cell's local reading and lets the chain's own heat kernel spread it. It keeps its score from 1.25 to 8 cm cell spacing (within 4 points, 3 of 3).</li>
</ul>
<p><a href="../tentacle/">Tentacle</a> · <a href="../tentacle-skin/">touch skin</a></p>
</section>

<section class="st" data-focus="lamina,leg" data-mode="seeds">
<h2>@@AG:fields:h2-12@@</h2>
<p>@@AG:fields:p-26@@</p>
<ul>
<li>Seed 1 settled to a constant output in every eye-ring task (lamina, both moiré eyes, medulla). Later schools start from seeds 2–4, and the log says so before the run.</li>
<li>In the twist tree 3 of 9 seeds fall into one failing family, visible at step 1,000 (≤ 0.59 against ≥ 0.81). A screen there, then a restart, leaves 5 of the 6 screened seeds exact.</li>
</ul>
<p>@@AG:fields:p-27@@ <b>report the rate over every start you tried</b>, never the best one.</p>
</section>

<section class="st" data-focus="leg,seek" data-mode="fail">
<h2>@@AG:fields:h2-13@@</h2>
<table>
<tr><th>School</th><th>Result</th><th>Lesson</th></tr>
<tr><td>Leg cell</td><td class="fail">1 of 6 ready</td><td>Turning must run through links with no input gain. The bar tested steer ±0.5; seek gives small values. A bar must test what the board gives.</td></tr>
<tr><td>Live learning in the bug</td><td class="fail">no arm reaches the bar</td><td>Biases buy turning only by losing walking; learning the whole part per tick is unstable.</td></tr>
<tr><td>Medulla, density varied from step 1</td><td class="fail">0 of 7</td><td>Curriculum first.</td></tr>
<tr><td>Flat multiplier</td><td class="fail">0 of 3</td><td>Let a twist do the product.</td></tr>
<tr><td>Averaged seek</td><td class="fail">0 of 9</td><td>Cells need another recipe under the averaging rule.</td></tr>
<tr><td>Moiré eye for motion</td><td class="fail">0 of 3 (space), 1 of 6 (time)</td><td>No gain over a fixed delay; the seed decided.</td></tr>
<tr><td>Crossing for handedness</td><td class="fail">3 of 3 fail</td><td>A symmetry must be in the shape.</td></tr>
<tr><td>Relay pieces passing a bend on (turning by bending)</td><td class="fail">14.0 food vs hand 17.2</td><td>Swap each piece for an exact rule first: an exact delay ate 13.7, an exact leak 17.2. The missing skill was a leak; the FOLLOW school then matched the hand rule.</td></tr>
<tr><td>FOLLOW cells trained alone</td><td class="fail">2 of 3 coil at 16 joints</td><td>A part that feeds itself through the body must be schooled as that chain: chain schooling fixed seed 3.</td></tr>
<tr><td>A part that wins alone, swapped into a creature (the field wave chain in the fish)</td><td class="fail">no gain on fresh worlds</td><td>The fish was limited by another part: its fin cells lose the most at ½×. Hold every part but one at 1× to find the part that limits, and judge a swap on worlds it was not picked on.</td></tr>
<tr><td>Field fin cell, evolved on a heading course</td><td class="fail">course bar 3 of 3, pond 17&ndash;25 food a minute against 28&ndash;29</td><td>Before evolution the field fin swam as well as the old one. The course fed the true heading in every tick, so it never tested turning on the eye's slower steer. Judge an evolution stage in the world the part will live in.</td></tr>
<tr><td>Field adders in the biped</td><td class="fail">½× walks (95–100% up), 1× falls a little more</td><td>A board's gains were tuned around the old part. Re-school the gains with the new part before judging it there.</td></tr>
<tr><td>Spider's gap pick (GAP rings), and CHOOSE alone</td><td class="fail">0 of 8</td><td>No ring learned to pick one of several near-equal peaks; its arrow points between them. This gap-picking test remains distinct from choosing among forage, flee and rest drives.</td></tr>
</table>
</section>

<section class="st" data-focus="*" data-mode="cycle">
<h2>@@AG:fields:h2-14@@</h2>
<p>@@AG:fields:p-28@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/SCHOOLS.md"><code>SCHOOLS.md</code></a>: the recipe, the checklist and these worked examples. Since 8 December the sessions pick their own next school, merge their own results when they hold on fresh tests, log failures as plainly as successes, and put every working part into a toy you can play with (the <a href="../critters/">critters</a>, the <a href="../tentacle/">tentacle</a>, the <a href="../arena/">arena</a>, the <a href="../catalog/#bench">shelves bench</a>, or a new one). They ask before changing direction.</p>
<p>@@AG:fields:p-29@@</p>
</section>

</div>

<div class="fig" id="fig">
  <div class="ctl">
    <button id="grow">@@AG:fields:button@@</button><button id="pause">@@AG:fields:button-2@@</button><button id="all">@@AG:fields:button-3@@</button>
  </div>
  <canvas id="cv" aria-label="The shelf of parts as a growing tree, with one school running below"></canvas>
  <div class="legend" id="info"></div>
  <div data-material="Practice ring">Reverse the wave and watch the old bulge relax. This changes only the illustration.</div>
  <button id="reverseWave">@@AG:fields:button-4@@</button>
</div>
</div>

<footer>
<p>@@AG:fields:p-30@@ <a href="https://github.com/trbremm/creepy-crawlers">github.com/trbremm/creepy-crawlers</a>. Written with Claude.</p>
</footer>
</div>

<script src="../style/pyro.js"></script>
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-bench.js"></script>
<script>
(function(){
const PAL={bg:['#efdcb2','#16130f'],panel:['#f4e4c4','#211c16'],ink:['#3a2210','#efe4d2'],mute:['#6b4c33','#b3a28c'],line:['rgba(58,34,16,.3)','#3a3128'],acc:['#7a3b1e','#d9925f'],bad:['#a3361f','#e8795f'],ok:['#3b6ea5','#7fa8d6']};
const dark=matchMedia('(prefers-color-scheme: dark)');
const C=n=>PAL[n][0];   // the canvas is the wood board in burnt ink (owner's pyrography style, docs/style/pyro.js), in light and dark mode
const PK=Pyro.kit(document.getElementById('cv').getContext('2d'));

// kind: hand | school | op | creature ; lvl 0..4 ; x 0..1
const N=[
 {id:'port',lvl:0,x:.30,kind:'hand',name:'Field port',s:'standard interface',
  t:'The one standard every part speaks: a ring of 16 points whose arrow is read from their places and written clean into the next field slice. Parts trained apart join through it (20 of 20 wave pairs; 9 of 9 tentacle pairs). A join costs one tick.'},
 {id:'senses',lvl:0,x:.74,kind:'hand',name:'Senses',s:'sensory scaffolds',
  t:'Eyes, feelers, skin pressure, the clock kick: sensors write their value into a field slice. Hand geometry, like the port.'},
 {id:'wave',lvl:1,x:.06,kind:'school',name:'Wave chain',s:'3/3 body, 2/3 invert',deps:['port'],
  t:'Each slice repeats the slice before one tick later (body) or turned over (invert). Averaged and schooled at ½×–3×: the body wave follows 96 slices alone and holds 100% at 2×–3×.'},
 {id:'relay',lvl:1,x:.18,kind:'school',name:'Relay',s:'3/3',deps:['port'],
  t:'Passes the slow steer line down the body. Cut at random into pieces during the school, so pieces from any seeds join: 20 of 20 mixes at 16 segments. Averaged at mixed density: 100% from ¾× to 3×, 3 of 3; with plain sums the same school fails.'},
 {id:'seek',lvl:1,x:.30,kind:'school',name:'Seek',s:'3/3 (v3)',deps:['port','senses'],
  t:'Two food eyes to a steer. v1 and v2 stalled at RMSE 0.15 because the bar ignored the port’s one-tick lag. Taught the target one tick late: 0.078–0.090, 3 of 3. Averaged seek: 0 of 9 under the bar, so the old one stays.'},
 {id:'leg',lvl:1,x:.42,kind:'school',name:'Leg',s:'1/6',warn:true,deps:['port','senses'],
  t:'The weak school: DAgger on the millipede, 1 of 6 seeds ready (straight walking 3/6, turning 1/6). With library legs the bug eats half as much. Its turning gain now comes from a twist join instead.'},
 {id:'nangle',lvl:1,x:.54,kind:'school',name:'b→angle',s:'5/6',deps:['port'],
  t:'A tiny map from a number b to the unit arrow (b, √(1−b²)). The only trained piece of the multiplier: 5 of 6 seeds within 0.05.'},
 {id:'bearing',lvl:1,x:.66,kind:'school',name:'Bearing pair',s:'3/3',deps:['port','senses'],
  t:'Which way the bright blob is. One ring trained at 12 units fails at other sizes; a crossing does not help (3/3 fail). The mirror pair is right at 8–32 units in 3 of 3 (2–6°).'},
 {id:'lamina',lvl:1,x:.80,kind:'school',name:'Lamina',s:'3/3 (seeds 2–4)',deps:['port','senses'],
  t:'Each column’s own change (a high-pass). Seed 1 is a constant output in every ring task; seeds 2–4: 3 of 3, correlation 0.91–0.98 at 1×–3×. Frozen, it is the medulla’s world.'},
 {id:'skin',lvl:1,x:.93,kind:'school',name:'Drum skin',s:'3/3',deps:['senses'],
  t:'Each skin cell reads only its own 8 pressure points (178 numbers, 13 s to train); the chain’s heat kernel spreads it. Keeps its score from 1.25 to 8 cm spacing, 3 of 3. A skin that learned the spread itself failed at other spacings.'},
 {id:'clock',lvl:2,x:.06,kind:'op',name:'Clock ring',s:'no training',deps:['wave'],
  t:'The invert wave closed into a ring of 7 + 1 slices and kicked once keeps a sine of period 16. Longer rings jump to period 8 or die, so the leg school was taught periods 12–28.'},
 {id:'mult',lvl:2,x:.54,kind:'op',name:'Twist mult.',s:'no training',deps:['nangle','port'],
  t:'A twist join turns the arrow (a, 0) by the angle from number → angle: x = a·b. RMSE 0.019–0.033; a·b·c 0.016–0.022. A flat cell trained to multiply failed, 0 of 3.'},
 {id:'steer',lvl:2,x:.66,kind:'school',name:'Steer',s:'3/3',deps:['bearing'],
  t:'Turns the eye ring’s arrow into the body’s steer, schooled on the frozen bearing part (3 seeds).'},
 {id:'medulla',lvl:2,x:.80,kind:'school',name:'Medulla',s:'4/4',deps:['lamina'],
  t:'Motion read from the frozen lamina, no hand input. Density varied from step 1: 0 of 7 learn. Curriculum (density 1 first) + a column-to-column relay port + training at 1×–3×: 0.89–0.95 at 2×, 4 of 4.'},
 {id:'bend',lvl:2,x:.93,kind:'school',name:'Bend + ES',s:'3/3',deps:['skin','port'],
  t:'Curls the arm under the touch. Fine-tuned on the outcome by evolution strategy: steps of 0.02 made 2 of 3 worse; steps of 0.005 with keep-best: +13 to +17 points, 3 of 3.'},
 {id:'bug',lvl:3,x:.24,kind:'creature',name:'Library bug',s:'15.6 food/min (no lib legs)',deps:['clock','wave','relay','seek','leg'],
  t:'A creature as a list of shelf parts, any seeds mixed. Every library part but the legs: 15.6 food a minute (hand-made bug 13.8). Library legs too: 7.1, which is how the weak school was found.'},
 {id:'motion',lvl:3,x:.80,kind:'creature',name:'Motion eye',s:'0.89–0.95 at 2×',deps:['medulla'],
  t:'Lamina → medulla: a learned eye that sees motion as well as a ring fed a hand-made change signal at 2×–3× density (0.93–0.97). Both at chance at ½×.'},
 {id:'tentacle',lvl:3,x:.93,kind:'creature',name:'Tentacle',s:'in the toy',deps:['bend','skin'],
  t:'Drum skin → field port → fine-tuned bend cell, live on the tentacle page: 82% held at once, 93% late on 300 touches.'},
 {id:'twistbug',lvl:4,x:.38,kind:'creature',name:'Twisted-leg bug',s:'in the toy',deps:['bug','mult'],
  t:'The library bug whose legs get their stroke gain through a twist join; walks in the critters toy, checked against Python.'},
 {id:'seeing',lvl:4,x:.62,kind:'creature',name:'Seeing bug',s:'in the toy',deps:['bug','steer'],
  t:'An eye ring of 12, the bearing ring and steer in place of two hand eyes; in the critters toy.'},
];
const ORDER=['port','senses','wave','relay','clock','seek','leg','bug','nangle','mult','twistbug','bearing','steer','seeing','skin','bend','tentacle','lamina','medulla','motion'];
const byId={};N.forEach(n=>byId[n.id]=n);

const cv=document.getElementById('cv'),ctx=cv.getContext('2d'),info=document.getElementById('info');
let W=0,H=0,dpr=1;
function size(){dpr=Math.min(2,devicePixelRatio||1);const r=cv.getBoundingClientRect();W=r.width;H=r.height;cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr);ctx.setTransform(dpr,0,0,dpr,0,0);}
new ResizeObserver(size).observe(cv);size();

// state
let focus=null, mode='cycle', sel=null, playing=true, growT=0, growing=false, built=new Set(ORDER), t0=performance.now(), tt=0;
const STEP=0.7;
function startGrow(){growing=true;growT=0;built=new Set();}

const LV=['interfaces and scaffolds','schools on the port','stacked / operations','creatures','creatures of creatures'];
function geo(){
  const treeH=H*0.64, top=34, bot=treeH-26;
  const ys=[0,1,2,3,4].map(l=>bot-(bot-top)*l/4);
  const r=Math.max(9,Math.min(16,W/48));
  return {treeH,ys,r};
}
function pos(n,g){return [18+(W-36)*n.x, g.ys[n.lvl]];}
function isFocus(n){return !focus||focus.has(n.id);}
function hit(x,y){const g=geo();let best=null,bd=1e9;N.forEach(n=>{const [px,py]=pos(n,g);const d=Math.hypot(px-x,py-y);if(d<bd){bd=d;best=n}});return bd<g.r*2.2?best:null;}

cv.addEventListener('click',e=>{const r=cv.getBoundingClientRect();const n=hit(e.clientX-r.left,e.clientY-r.top);sel=n;showInfo();});
cv.addEventListener('mousemove',e=>{const r=cv.getBoundingClientRect();cv.style.cursor=hit(e.clientX-r.left,e.clientY-r.top)?'pointer':'default';});
function showInfo(){
  const n=sel;
  if(!n){info.innerHTML='<b>Click a part</b> to read how it was reached. Solid ring: trained in a school. Dashed: made by an operation, no training. Grey: interface or sensory scaffold. Filled: a creature. Red mark: the school is still weak.';return;}
  info.innerHTML='<b>'+n.name+'</b> · '+n.s+'. '+n.t;
}
showInfo();

document.getElementById('grow').onclick=()=>{startGrow();playing=true;pb.textContent='Pause';};
const pb=document.getElementById('pause');pb.onclick=()=>{playing=!playing;pb.textContent=playing?'Pause':'Play';};
document.getElementById('all').onclick=()=>{growing=false;built=new Set(ORDER);focus=null;mode='cycle';};

// scroll sync
const secs=[...document.querySelectorAll('section.st')];
function sync(){
  let best=null;secs.forEach(s=>{const r=s.getBoundingClientRect();const mid=innerHeight*0.4;if(r.top<mid&&r.bottom>mid)best=s;});
  if(!best)return;secs.forEach(s=>s.classList.toggle('cur',s===best));
  const f=best.dataset.focus;focus=(f==='*')?null:new Set(f.split(','));mode=best.dataset.mode||'cycle';}
let tick=false;addEventListener('scroll',()=>{if(tick)return;tick=true;requestAnimationFrame(()=>{tick=false;sync();});},{passive:true});sync();

// deterministic jitter
function rnd(i){const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x);}

function drawTree(g){
  const acc=C('acc'),ink=C('ink'),mute=C('mute'),line=C('line'),panel=C('panel'),bad=C('bad');
  // level labels
  ctx.font='11px Alegreya,Georgia,serif';ctx.fillStyle=mute;ctx.textAlign='left';
  // edges
  N.forEach(n=>{(n.deps||[]).forEach((d,k)=>{
    const m=byId[d]; if(!built.has(n.id)||!built.has(m.id))return;
    const [x1,y1]=pos(m,g),[x2,y2]=pos(n,g); const on=isFocus(n)&&isFocus(m);
    ctx.strokeStyle=on?acc:line; ctx.globalAlpha=on?(m.id==='port'?0.35:0.8):0.35; ctx.lineWidth=on?1.6:1;
    ctx.beginPath();ctx.moveTo(x1,y1-g.r);ctx.bezierCurveTo(x1,(y1+y2)/2,x2,(y1+y2)/2,x2,y2+g.r);ctx.stroke();
    // pulse travelling up the edge
    if(on&&m.id!=='port'&&m.id!=='senses'){
      const u=((tt*0.45+k*0.37+n.x)%1);
      const P=bez(x1,y1-g.r,x1,(y1+y2)/2,x2,(y1+y2)/2,x2,y2+g.r,u);
      ctx.globalAlpha=1;ctx.fillStyle=acc;ctx.beginPath();ctx.arc(P[0],P[1],2.6,0,7);ctx.fill();
    }
  });});
  ctx.globalAlpha=1;
  // nodes
  N.forEach(n=>{
    if(!built.has(n.id))return;
    const [x,y]=pos(n,g); const on=isFocus(n); const r=n.kind==='creature'?g.r*1.15:g.r;
    let age=1; if(growing){const i=ORDER.indexOf(n.id);age=Math.min(1,Math.max(0,(growT-i*STEP)/0.5));}
    ctx.globalAlpha=(on?1:0.38)*age;
    ctx.lineWidth=n===sel?3.2:2;
    ctx.setLineDash(n.kind==='op'?[4,3]:n.kind==='hand'?[3,3]:[]);
    ctx.strokeStyle=n.kind==='hand'?mute:acc;
    ctx.fillStyle=n.kind==='creature'?acc:panel;
    ctx.beginPath();ctx.arc(x,y,r*(0.6+0.4*age),0,7);ctx.fill();ctx.stroke();ctx.setLineDash([]);if(n.kind!=='creature')PK.stipple(x,y,r*(0.6+0.4*age)*0.92,{seed:x|0,n:Math.round(10+r*2),a:0.5});
    // inner ring of points for trained parts
    if(n.kind==='school'){ctx.fillStyle=acc;for(let k=0;k<8;k++){const a=k/8*6.283+tt*0.3;ctx.beginPath();ctx.arc(x+Math.cos(a)*r*0.55,y+Math.sin(a)*r*0.55,1.3,0,7);ctx.fill();}}
    if(n.kind==='op'){ctx.strokeStyle=acc;ctx.lineWidth=1.4;ctx.beginPath();ctx.arc(x,y,r*0.45,tt,tt+4.5);ctx.stroke();}
    if(n.warn){ctx.fillStyle=bad;ctx.beginPath();ctx.arc(x+r*0.8,y-r*0.8,4,0,7);ctx.fill();}
    // label
    ctx.fillStyle=ink;ctx.font=(on?'600 ':'')+Math.max(10,Math.min(12.5,W/60))+'px Alegreya,Georgia,serif';ctx.textAlign='center';
    const ly=y+r+12; const words=n.name.split(' ');
    ctx.lineWidth=3;ctx.strokeStyle=panel;ctx.lineJoin='round';const lab=(s2,yy)=>{ctx.strokeText(s2,x,yy);ctx.fillText(s2,x,yy);};
    if(W<620&&words.length>1){lab(words[0],ly);lab(words.slice(1).join(' '),ly+12);}else lab(n.name,ly);
    ctx.globalAlpha=1;
  });
  // legend for levels
  ctx.fillStyle=mute;ctx.font='10.5px Alegreya,Georgia,serif';ctx.textAlign='left';
  ctx.globalAlpha=.8;ctx.fillText('shelf grows upward: each school stands on frozen parts below it',8,12);ctx.globalAlpha=1;
}
function bez(x0,y0,x1,y1,x2,y2,x3,y3,u){const v=1-u;return [v*v*v*x0+3*v*v*u*x1+3*v*u*u*x2+u*u*u*x3, v*v*v*y0+3*v*v*u*y1+3*v*u*u*y2+u*u*u*y3];}

// ---------- the school strip ----------
const MS=[0.5,0.75,1,2,3];
// One practice hoop under the changing sample density. Training curves stay illustrative.
const hoop={}, offsets=new Float64Array(16);
let angle=0, direction=1, elapsed=0;
document.getElementById('reverseWave').onclick=()=>{direction*=-1};
document.querySelector('[data-material]').addEventListener('materialclear',()=>offsets.fill(0));
function roll(dt){
  elapsed+=dt;
  while(elapsed>=.02){
    elapsed-=.02;
    angle+=direction*.026;
    offsets.set(HyperBench.bank(hoop,offsets.map((_,k)=>Math.cos(k*Math.PI/8-angle))));
  }
}
function drawSchool(g){
  const acc=C('acc'),ink=C('ink'),mute=C('mute'),line=C('line'),panel=C('panel'),bad=C('bad'),ok=C('ok');
  const y0=g.treeH+6,h=H-y0-4;
  ctx.strokeStyle=line;ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(8,y0);ctx.lineTo(W-8,y0);ctx.stroke();
  // which part is in school
  let n=sel; if(!n&&focus){n=N.find(q=>focus.has(q.id)&&q.kind==='school')||N.find(q=>focus.has(q.id));}
  if(!n)n=byId[ORDER.filter(i=>byId[i].kind==='school')[Math.floor(tt/9)%10]]||byId.relay;
  const T=9, ph=(tt%T)/T; // phase within one school run
  const curr=(n.id==='medulla'||mode==='curriculum');
  const failing=(mode==='fail'||n.warn);
  ctx.fillStyle=ink;ctx.font='600 13px Alegreya,Georgia,serif';ctx.textAlign='left';
  const title=n.kind==='op'?'Operation: '+n.name+' (no school)':n.kind==='hand'?n.name+' ('+n.s+')':n.kind==='creature'?'Creature: '+n.name+' (a spec of shelf parts)':'School: '+n.name;
  ctx.fillText(title,12,y0+17);
  // ring of points
  const cx=12+Math.min(h*0.55,90),cy=y0+h*0.58,R=Math.min(h*0.33,58);
  let stage, m=1;
  if(n.kind==='school'){
    if(ph<0.62){stage='train';const b=Math.floor(ph*60);m=curr&&ph<0.25?1:MS[Math.floor(rnd(b+3)*5)];}
    else if(ph<0.84){stage='test';m=MS[Math.floor((ph-0.62)/0.22*5)%5];}
    else stage='frozen';
  } else stage=n.kind;
  // draw points
  const base=16; const cnt=Math.max(4,Math.round(base*m));
  const b=Math.floor(ph*60);
  const frozen=stage==='frozen'||n.kind!=='school';
  ctx.strokeStyle=line;ctx.lineWidth=1;ctx.beginPath();ctx.arc(cx,cy,R,0,7);ctx.stroke();
  for(let i=0;i<cnt;i++){
    const k=i%16, a=k/16*6.283, j=i>=16||m<1?0.07:0; const jx=(rnd(i*7+b)-.5)*j*R*3, jy=(rnd(i*13+b)-.5)*j*R*3;
    const act=Math.cos(a-angle), radius=R*(1+5*offsets[k]);
    ctx.fillStyle=frozen?acc:(act>0?acc:ok); ctx.globalAlpha=frozen?0.9:0.35+0.6*Math.abs(act);
    ctx.beginPath();ctx.arc(cx+Math.cos(a)*radius+jx,cy+Math.sin(a)*radius+jy,Math.max(1.6,3.2/Math.sqrt(Math.max(1,m))),0,7);ctx.fill();
  }
  ctx.globalAlpha=1;
  // arrow read from places
  const ax=Math.cos(angle)*R*0.7, ay=Math.sin(angle)*R*0.7;
  if(n.kind!=='creature'){ctx.strokeStyle=ink;ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(cx,cy);ctx.lineTo(cx+ax,cy+ay);ctx.stroke();
    const an=Math.atan2(ay,ax);ctx.beginPath();ctx.moveTo(cx+ax,cy+ay);ctx.lineTo(cx+ax-7*Math.cos(an-.4),cy+ay-7*Math.sin(an-.4));ctx.lineTo(cx+ax-7*Math.cos(an+.4),cy+ay-7*Math.sin(an+.4));ctx.closePath();ctx.fillStyle=ink;ctx.fill();}
  if(frozen&&n.kind==='school'){ // lock
    ctx.strokeStyle=ink;ctx.lineWidth=2;ctx.beginPath();ctx.arc(cx+R+4,cy-R+2,5,3.14,0);ctx.stroke();ctx.fillStyle=ink;ctx.fillRect(cx+R-3,cy-R+2,14,10);}
  ctx.fillStyle=mute;ctx.font='11.5px Alegreya,Georgia,serif';ctx.textAlign='center';
  if(n.kind==='school')ctx.fillText((stage==='frozen'?'frozen at 1×':'density '+(m===0.5?'½':m===0.75?'¾':m)+'×, links ÷ density'),cx,y0+h-4);
  // right: loss curve / text
  const lx=cx+R+30, lw=W-lx-14, sy=y0+30, ly=y0+30+54, lh=Math.max(30,h-54-48);
  ctx.textAlign='left';ctx.font='12px Alegreya,Georgia,serif';
  if(n.kind==='school'){
    ctx.strokeStyle=line;ctx.beginPath();ctx.moveTo(lx,ly);ctx.lineTo(lx,ly+lh);ctx.lineTo(lx+lw,ly+lh);ctx.stroke();
    ctx.fillStyle=mute;ctx.fillText('loss',lx+4,ly+10);
    if(curr){ctx.fillStyle=acc;ctx.globalAlpha=.12;ctx.fillRect(lx,ly,lw*0.25/0.62,lh);ctx.globalAlpha=1;ctx.fillStyle=mute;ctx.fillText('density 1 first',lx+4,ly+lh-6);}
    const upto=Math.min(ph,0.62)/0.62;
    ctx.strokeStyle=failing?bad:acc;ctx.lineWidth=1.8;ctx.beginPath();
    for(let i=0;i<=80*upto;i++){const u=i/80;let v;
      if(failing)v=0.85-0.15*u+0.08*Math.sin(u*40)*rnd(i);
      else v=0.08+0.8*Math.exp(-u*(curr?4:5))+0.05*(rnd(i+Math.floor(u*20))-.5)*(1-u);
      const X=lx+u*lw,Y=ly+lh*(1-v); i?ctx.lineTo(X,Y):ctx.moveTo(X,Y);}
    ctx.stroke();
    // step label
    const steps=[['train','1 · train: a new density every batch'],['test','2 · test at ½×, 1×, 2×, 3×, other sizes, 3+ seeds'],['frozen',failing?'3 · below the bar: logged as failed, not shelved':'3 · passes its bar: frozen onto the shelf']];
    steps.forEach((s,i)=>{ctx.fillStyle=s[0]===stage?(failing&&s[0]==='frozen'?bad:ink):mute;ctx.font=(s[0]===stage?'600 ':'')+(W<560?'10.5px':'12px')+' system-ui,sans-serif';ctx.fillText(s[1],lx,sy+i*16+8);});
  } else {
    ctx.fillStyle=mute;
    const msg=n.kind==='op'?['Geometry does the job: a ring, a twist, a mirror.','The parts it uses stay frozen; nothing is trained.','Test it at the sizes you will use.']
      :n.kind==='hand'?['Supplied interface or sensory scaffold.','The standard the schools are trained against.']
      :['Built from a spec of shelf parts, any seeds mixed.','If it falls short: swap one part at a time,','fix that school, or fine-tune that one part.'];
    msg.forEach((s,i)=>ctx.fillText(s,lx,sy+8+i*17));
  }
}

function frame(now){
  const dt=Math.min(0.05,(now-t0)/1000);t0=now;
  if(playing)roll(dt);
  if(playing){tt+=dt; if(growing){growT+=dt;ORDER.forEach((id,i)=>{if(growT>=i*STEP)built.add(id);}); if(growT>ORDER.length*STEP+0.6)growing=false;}}
  ctx.clearRect(0,0,W,H);PK.ground(W,H,11);
  const g=geo();drawTree(g);drawSchool(g);
  requestAnimationFrame(frame);
}
startGrow();
requestAnimationFrame(frame);
})();
</script>
<script src="../style/pin.js" data-pin="#cv"></script>
</body>
</html>
