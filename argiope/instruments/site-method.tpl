<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="How the creepy crawlers are built: neurons laid out in space, one shared local rule, skills trained alone in schools, parts joined at standard ports, and seams that change what a volume computes.">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f3efe6,#16130f);--panel:light-dark(#fbf8f1,#211c16);--ink:light-dark(#2b1d12,#efe4d2);--mute:light-dark(#6b5a49,#b3a28c);--line:light-dark(#ddd2bf,#3a3128);--acc:light-dark(#7a3b1e,#d9925f);--code:light-dark(#efe8da,#2a231b)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:880px;margin:0 auto;padding:clamp(16px,4vw,48px) max(4vw,16px) 80px}
h1,h2,h3{font-family:Georgia,"Iowan Old Style","Palatino Linotype",serif;font-weight:600;line-height:1.15;text-wrap:balance}
h1{font-size:clamp(30px,5vw,46px);margin:0 0 10px}
h2{font-size:clamp(22px,3.2vw,30px);margin:0 0 6px}
h3{font-size:18px;margin:18px 0 4px}
p{margin:0 0 12px;max-width:70ch}
a{color:var(--acc)}
.lede{font-size:19px;color:var(--ink);max-width:62ch}
.mute{color:var(--mute)}
.small{font-size:14.5px}
nav.toc{margin:22px 0 8px;padding:14px 18px;background:var(--panel);border:1px solid var(--line);border-radius:10px}
nav.toc ol{margin:6px 0 0;padding-left:22px;columns:2;column-gap:28px}
nav.toc li{break-inside:avoid;font-size:15px}
nav.pages{margin:22px 0 8px;padding:14px 18px;background:var(--panel);border:1px solid var(--line);border-radius:10px}
nav.pages dl{margin:8px 0 0;display:grid;grid-template-columns:max-content 1fr;gap:6px 16px;font-size:15px}
nav.pages dt{font-weight:600}
nav.pages dd{margin:0;color:var(--mute)}
@media (max-width:640px){nav.pages dl{grid-template-columns:1fr;gap:2px}nav.pages dd{margin-bottom:8px}}
.demo{display:flex;gap:16px;align-items:center;flex-wrap:wrap;margin:22px 0;padding:16px 18px;border:2px solid var(--acc);border-radius:12px;background:var(--panel)}
.demo a.btn{display:inline-block;padding:10px 18px;border-radius:8px;background:var(--acc);color:var(--panel);text-decoration:none;font-weight:600}
section.ch{margin:56px 0 0;padding-top:24px;border-top:1px solid var(--line)}
.num{font:600 13px/1 system-ui;letter-spacing:.08em;text-transform:uppercase;color:var(--acc);margin-bottom:6px}
figure{margin:16px 0 14px}
figure img{display:block;max-width:100%;height:auto;border-radius:8px;border:1px solid var(--line);background:#fff}
figcaption{font-size:14px;color:var(--mute);margin-top:6px;max-width:70ch}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}
@media (max-width:640px){.pair{grid-template-columns:1fr}nav.toc ol{columns:1}}
.facts{margin:10px 0 12px;padding:0;list-style:none}
.facts li{padding:6px 0 6px 18px;position:relative;max-width:70ch}
.facts li::before{content:"";position:absolute;left:2px;top:15px;width:7px;height:7px;border-radius:50%;background:var(--acc)}
.honest{margin:12px 0;padding:10px 14px;border-left:3px solid var(--mute);background:var(--panel);font-size:15px;max-width:70ch}
.honest b{color:var(--ink)}
pre{background:var(--code);border:1px solid var(--line);border-radius:8px;padding:12px 14px;overflow-x:auto;font:13.5px/1.5 ui-monospace,"Cascadia Code",Consolas,monospace;margin:10px 0 14px}
code{font:0.9em ui-monospace,"Cascadia Code",Consolas,monospace}
table{border-collapse:collapse;margin:10px 0 14px;font-size:15px}
th,td{padding:5px 12px 5px 0;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--mute);font-weight:600}
td.r,th.r{text-align:right;font-variant-numeric:tabular-nums}
.schem{margin:14px 0 8px;overflow-x:auto;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:8px}
.schem svg{display:block;width:100%;min-width:720px;height:auto}
.fit-layout{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:20px;align-items:start}
.fit-stage{position:sticky;top:12px;width:100%;height:auto;display:block;border:1px solid var(--line);border-radius:8px}
.fit-controls label,.fit-controls output{display:block}
.fit-controls output{min-height:3em;font-variant-numeric:tabular-nums}
@media (max-width:640px){.fit-layout{grid-template-columns:1fr}}
.s-h{font:600 15px Georgia,"Iowan Old Style",serif;fill:var(--ink)}
.s-t{font-size:13px;fill:var(--ink)}
.s-small{font-size:11px;fill:var(--mute)}
.s-note{font-size:11px;fill:var(--mute);font-style:italic}
.s-mute{font-style:italic}
.s-box-learned rect,rect.s-box-learned{fill:var(--bg);stroke:var(--acc);stroke-width:2}
.s-box-hand rect,rect.s-box-hand{fill:var(--bg);stroke:var(--mute);stroke-width:1.5;stroke-dasharray:5 4}
.s-box-sense rect,rect.s-box-sense{fill:var(--bg);stroke:var(--mute);stroke-width:1.2;stroke-opacity:.6}
.s-half rect,rect.s-half{fill:var(--acc);fill-opacity:.25;stroke:var(--acc);stroke-width:1.2}
.s-link line{stroke:var(--acc);stroke-width:3}
.s-wire line,.s-wire path{stroke:var(--mute);stroke-width:1.3}
.s-wire-hand{stroke:var(--mute);stroke-width:1.3;stroke-dasharray:4 3}
.s-wire-strong{stroke:var(--acc);stroke-width:2.5}
.s-wire-faint{stroke:var(--mute);stroke-width:1;stroke-dasharray:2 4}
.s-arrowhead{fill:var(--mute)}
.s-ring circle{fill:var(--acc)}
.s-body{stroke:var(--ink);stroke-width:9;stroke-linecap:round}
.s-leg line{stroke:var(--ink);stroke-width:2.5}
.s-couple line{stroke:var(--acc);stroke-width:1.2;stroke-dasharray:3 3}
.s-foot circle{fill:var(--panel);stroke:var(--acc);stroke-width:2}
footer{margin-top:64px;padding-top:20px;border-top:1px solid var(--line);font-size:14.5px;color:var(--mute)}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<div class="wrap">
<p class="num">@@AG:fields:p@@</p>
<h1>@@AG:fields:h1@@</h1>
<p class="lede">@@AG:fields:p-2@@ <a href="../schools/">School design and examples</a></p>
<p>@@AG:fields:p-3@@</p>
<section id="method-glance" style="margin:28px 0 0">
<h2>@@AG:fields:h2@@</h2>
<div class="schem" role="img" aria-label="Schematic of the method in five steps: one small rule; the rule repeated over neurons laid out in space, forming a volume; each volume trained alone in a school; the result kept as a part with a datasheet and standard ports; parts joined into a creature, partly by hand.">
<svg viewBox="0 0 900 190" xmlns="http://www.w3.org/2000/svg" font-family="system-ui,-apple-system,Segoe UI,sans-serif">
  <defs><marker id="mh" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="s-arrowhead"/></marker></defs>
  <g class="s-box-learned">
    <rect x="10" y="30" width="150" height="110" rx="8"/><rect x="195" y="30" width="150" height="110" rx="8"/><rect x="380" y="30" width="150" height="110" rx="8"/><rect x="565" y="30" width="150" height="110" rx="8"/>
  </g>
  <rect x="750" y="30" width="140" height="110" rx="8" class="s-box-hand"/>
  <g class="s-wire"><line x1="160" y1="85" x2="193" y2="85" marker-end="url(#mh)"/><line x1="345" y1="85" x2="378" y2="85" marker-end="url(#mh)"/><line x1="530" y1="85" x2="563" y2="85" marker-end="url(#mh)"/><line x1="715" y1="85" x2="748" y2="85" marker-end="url(#mh)"/></g>
  <g class="s-t" text-anchor="middle"><text x="85" y="22">1 · a rule</text><text x="270" y="22">2 · a volume</text><text x="455" y="22">3 · a school</text><text x="640" y="22">4 · a part</text><text x="820" y="22">5 · a creature</text></g>
  <!-- 1 rule: a neuron and its neighbours -->
  <g class="s-ring"><circle cx="85" cy="70" r="6"/></g>
  <g class="s-wire"><line x1="85" y1="70" x2="55" y2="70"/><line x1="85" y1="70" x2="115" y2="70"/><line x1="85" y1="70" x2="85" y2="45"/><line x1="85" y1="70" x2="85" y2="95"/></g>
  <g class="s-foot"><circle cx="55" cy="70" r="4"/><circle cx="115" cy="70" r="4"/><circle cx="85" cy="45" r="4"/><circle cx="85" cy="95" r="4"/></g>
  <text x="85" y="122" class="s-small" text-anchor="middle">a few numbers, local links</text>
  <!-- 2 volume: grid of identical dots -->
  <g class="s-ring">
    <circle cx="230" cy="50" r="3"/><circle cx="250" cy="50" r="3"/><circle cx="270" cy="50" r="3"/><circle cx="290" cy="50" r="3"/><circle cx="310" cy="50" r="3"/>
    <circle cx="230" cy="70" r="3"/><circle cx="250" cy="70" r="3"/><circle cx="270" cy="70" r="3"/><circle cx="290" cy="70" r="3"/><circle cx="310" cy="70" r="3"/>
    <circle cx="230" cy="90" r="3"/><circle cx="250" cy="90" r="3"/><circle cx="270" cy="90" r="3"/><circle cx="290" cy="90" r="3"/><circle cx="310" cy="90" r="3"/>
  </g>
  <text x="270" y="122" class="s-small" text-anchor="middle">the same rule everywhere</text>
  <!-- 3 school -->
  <text x="455" y="62" class="s-small" text-anchor="middle">one reaction or operation,</text><text x="455" y="78" class="s-small" text-anchor="middle">a measurable response,</text><text x="455" y="94" class="s-small" text-anchor="middle">a test in the board</text>
  <text x="455" y="122" class="s-small" text-anchor="middle">trained, then frozen</text>
  <!-- 4 part -->
  <rect x="605" y="50" width="70" height="44" rx="5" class="s-half"/>
  <line x1="590" y1="72" x2="605" y2="72" class="s-wire-strong"/><line x1="675" y1="72" x2="690" y2="72" class="s-wire-strong"/>
  <text x="640" y="122" class="s-small" text-anchor="middle">datasheet + standard ports</text>
  <!-- 5 creature -->
  <text x="820" y="62" class="s-small" text-anchor="middle">parts joined at ports;</text><text x="820" y="78" class="s-small" text-anchor="middle">a chooser picks which</text><text x="820" y="94" class="s-small" text-anchor="middle">one steers</text>
  <text x="820" y="122" class="s-small" text-anchor="middle">glue partly by hand</text>
  <g transform="translate(10,176)">
    <rect x="0" y="-11" width="26" height="14" rx="3" class="s-box-learned"/><text x="34" y="0" class="s-small">learned</text>
    <rect x="110" y="-11" width="26" height="14" rx="3" class="s-box-hand"/><text x="144" y="0" class="s-small">still partly built by hand</text>
  </g>
</svg>
</div>
<p>@@AG:fields:p-4@@ <a href="#seams">seam</a>, just below: a twist in the shape of a trained volume that changes what it computes, with no retraining.</p>
<p>@@AG:fields:p-5@@ <b>a small rule repeated across space, trained on one skill at a time, gives parts that can be reused, resized and joined</b>, where one big network trained on everything at once gives a tangle that can't be taken apart. The sections below take the five steps in turn. Each claim says how many independent runs (seeds) it rests on, because single runs have misled us before.</p>
</section>

<section class="ch" id="seams">
<p class="num">@@AG:fields:p-6@@</p>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-7@@ <b>seam</b> is one join in the loop where the next slice is seen turned by half a turn (or mirrored). Trained with a seam, the volume learns to <b>turn the carry over</b> wherever it crosses one.</p>
<div class="pair" style="align-items:center">
<figure style="margin:0"><img src="../media/seams_place.gif" alt="A trained looping volume adding two numbers, shown with no seam, one seam, two seams and a moved seam; each time the answer matches the rule" loading="lazy" width="466" height="458"><figcaption>@@AG:fields:figcaption@@</figcaption></figure>
<ul class="facts" style="margin:0">
<li>With one seam built in, the loop learns the turned-over carry exactly and keeps it from 8 to 128 bits: <b>100% in 6 of 6</b> volumes. A plain loop can't: 1–7% (3 of 3).</li>
<li>Then the seam becomes <b>a part you can place</b>. Add a second, move it, or take it out, with the same weights: 99–100% in 6 of 6 each.</li>
<li>Any arrangement of 0 to 16 seams of the volume's own kind: <b>87–100%</b> (6 volumes × 6 layouts).</li>
<li>The volume did not learn "the end of the number". It learned "where the join is twisted".</li>
</ul>
</div>
<div class="honest"><b>Limits:</b> swapping in the other kind of seam (mirror for half turn, or back) works in some volumes and not others (0–100%). Whether any marked place would do, or it has to be a twist, is not yet tested. Seeds are 3 per seam kind.</div>
<div class="demo">
  <a class="btn" href="../volume/seams.html">See how seams work →</a>
  <span class="small">Nine animated steps, running the real trained weights in your browser. At the end, click any join to add or remove a seam and test 100 sums yourself.</span>
</div>
</section>

<nav class="toc" aria-label="Sections">
<strong>The method</strong>
<ol>
  <li><a href="#seams">Seams: shape changes the answer</a></li>
  <li><a href="#volume">Neurons in space</a></li>
  <li><a href="#shared">One rule, shared everywhere</a></li>
  <li><a href="#shape">Shape does part of the work</a></li>
  <li><a href="#school">School a reaction or supporting part</a></li>
  <li><a href="#parts">Parts, ports and operations</a></li>
  <li><a href="#compose">Putting parts together</a></li>
  <li><a href="#training">How the numbers are found</a></li>
  <li><a href="#limits">What is still by hand</a></li>
</ol>
</nav>

<section class="ch" id="volume">
<p class="num">@@AG:fields:p-8@@</p>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-9@@ <b>volumetric network</b> puts every neuron at a place in space and lets it talk only to neurons near it. There is no layer that sees everything. Whatever the network computes has to travel through space, step by step, the way a signal travels along a nerve or a wave along a body.</p>
<p><b>How a volume is built now: a point cloud.</b> Each neuron is a point at a place that training chose. There is no wiring at all: how strongly two points act on each other is read off one curve shared by the whole volume, from how far apart they are. Moving a point changes who it hears. Separate volumes meet at <b>ports</b>, where one volume's activity is read by the next.</p>
<p class="small mute">@@AG:fields:p-10@@</p>
<p>@@AG:fields:p-11@@ <a href="../volume/">volume viewer</a> shows real trained point-cloud volumes this way.</p>
</section>

<section class="ch" id="shared">
<p class="num">@@AG:fields:p-12@@</p>
<h2>@@AG:fields:h2-4@@</h2>
<p>@@AG:fields:p-13@@ <b>the same small set of weights</b>. A leg, a body segment, a board cell or a slice of a ribbon all use one rule, and only what they sense differs. This is the single choice that has mattered most.</p>
<ul class="facts">
<li>The Game of Life rule was learned exactly from about 100 example boards with <b>594 shared weights</b>. Separate weights at every place (152,000) only blurred it, and a dense network (526,000) failed.</li>
<li>One <b>26-number</b> leg rule, trained on 6 legs, runs unchanged on 8 to 24 legs, about 11% short of a rule trained there; about 10 generations of fine-tuning close the gap.</li>
<li>A <b>20-number</b> segment rule slithers as a snake and crawls as a worm (2 of 3 seeds trained on both).</li>
</ul>
<p>@@AG:fields:p-14@@ <b>size is free</b>: train a small copy, then run the same rule on a bigger board, a longer body or more legs.</p>
</section>

<section class="ch" id="shape">
<p class="num">@@AG:fields:p-15@@</p>
<h2>@@AG:fields:h2-5@@</h2>
<p>@@AG:fields:p-16@@ <b>shape</b> of a volume is part of the program. The clearest case is a ribbon of slices, one slice per bit, asked to add binary numbers whose carry wraps from the top bit back to the bottom. Trained on 8 bits and tested on 128:</p>
<ul class="facts">
<li><b>Closed into a loop</b>, the wrap is just the next neighbour: learned in 6 of 6 runs, and 100% exact at 128 bits in 3 of 3 with a direction-aware link curve.</li>
<li><b>The same cloud with open ends</b> never learns it: about 40% exact at every length (6 of 6).</li>
<li><b>Bent into a torus</b>, it learns 8 bits but falls to 0 by 32–64 bits in 5 of 6, because lengthening a ring straightens it and changes every distance the rule relied on.</li>
</ul>
<p>@@AG:fields:p-17@@ <b>a volume extrapolates when making it bigger leaves every neuron's surroundings unchanged.</b> Some jobs can even be done by the shape alone: on a sphere, the geometry with no training at all lights the point opposite a smooth input spot, in 40 of 40 checks at radius 2 to 8. <a href="../volume/">The volume viewer</a> shows where the trained neurons sit.</p>
</section>

<section class="ch" id="school">
<p class="num">@@AG:fields:p-18@@</p>
<h2>@@AG:fields:h2-6@@</h2>
<p>@@AG:fields:p-19@@</p>
<p>@@AG:fields:p-20@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/bb881fbe04ea4a9efa8b68535e5aff32d7c6d443/log/2026-12-11/1715-live-integration-trades-reflex-pulses-for.md">Contact trials</a></p>
<p>@@AG:fields:p-21@@</p>
<ul class="facts">
<li><b>Isolate:</b> a small world where this skill is the only way to score, and where the brain sees only the senses this skill needs.</li>
<li><b>Grade:</b> easy cases first (food in front), then harder ones (food anywhere).</li>
<li><b>Transplant:</b> freeze the result and move it into the creature, without retraining.</li>
</ul>
<p>@@AG:fields:p-22@@ <b>10 of 11 skills in all 3 seeds</b> (seek, avoid, flee, orbit, wall-hug, scent trail, hearing, warmth, climb, contour). Memory got schools too: <b>27 of 27</b> memory lobes scored 99–100% and still worked after silences 8 times longer than in training. A school can even be a stand-in body: a steering brain trained on a <b>dot</b> that only imitates how a legged body turns drove real legs unchanged in 9 of 9 pairs.</p>
<p>@@AG:fields:p-23@@ <a href="../schools/"><b>Schools that compound</b></a>.</p>
</section>

<section class="ch" id="parts">
<p class="num">@@AG:fields:p-24@@</p>
<h2>@@AG:fields:h2-7@@</h2>
<p>@@AG:fields:p-25@@ <b>part</b>, with a datasheet like an electronic component: what it takes in, what it gives out, the size at which it is exact, and how many seeds that rests on. Parts meet at <b>ports</b>, standard interfaces that fix what a signal means, so that a part trained in one school can be plugged into a part trained in another.</p>
<ul class="facts">
<li>Without a fixed meaning, trained parts split into two opposite conventions and join only within one (40 of 40 inside a family, 0 across).</li>
<li>With a <b>labelled port</b>, a small extra loss that fixes what the port signal means, random boards of parts were at least 90% exact in 40 of 40 at 16 and 32 bits and 39 of 40 at 64.</li>
</ul>
<p>@@AG:fields:p-26@@</p>
<table>
<thead><tr><th>operation</th><th>what it does</th><th>rests on</th></tr></thead>
<tbody>
<tr><td><a href="#seams">seam</a> (half turn in a loop)</td><td>turns the carried signal over at that join; several seams multiply out</td><td>volumes trained with a seam: 6, 3 seeds per seam kind</td></tr>
<tr><td>twist (a tree branch turned over)</td><td>NOT on that branch</td><td>read in 6 of 6 volumes</td></tr>
<tr><td>negated twin</td><td>the same function with every activity's sign flipped</td><td>exact, 3 of 3</td></tr>
<tr><td>reflect</td><td>the same skill for the other side of the body</td><td>used in the <a href="../tentacle/">tentacle</a></td></tr>
</tbody>
</table>
<p>@@AG:fields:p-27@@ <a href="../catalog/">parts shelves</a> show every trained part, drawn from its learned points, with its numbers; these operations, each with its evidence, are on the older <a href="../catalog/table.html#reactions">periodic table</a>.</p>
</section>

<section class="ch" id="compose">
<p class="num">@@AG:fields:p-28@@</p>
<h2>@@AG:fields:h2-8@@</h2>
<p>@@AG:fields:p-29@@ <a href="../critters/">live critters</a>, seven senses each feed their own skill part, a chooser decides which skill steers, and one turn command goes down to six legs that all run the same leg rule. <a href="../notes/#map">The wiring diagram</a> is in the notes.</p>
<ul class="facts">
<li><b>The skills compose</b> under a hand-written switch (spider close → flee; something ahead → dodge; cold → warmth; …).</li>
<li><b>Showing each skill only its own senses was essential.</b> Blending all skills' outputs at once made them interfere.</li>
<li>A <b>learned chooser</b> (a ring volume that sees every skill's command) matched the hand switch but didn't beat it.</li>
<li>Frozen memory lobes from their school, wired in by hand, took the shorter way round a wall on 99–100% of trips after the first (9 of 9).</li>
</ul>
<p>@@AG:fields:p-30@@ <a href="../lab/">make your own brain</a>, which wires real trained parts into a bug.</p>
</section>

<section class="ch" id="training">
<p class="num">@@AG:fields:p-31@@</p>
<h2 id="reflex-evidence">@@AG:fields:h2-9@@</h2>
<p>@@AG:fields:p-32@@ <a href="../memory/#trained-reflex">Run the frozen parts</a>.</p>
<p>@@AG:fields:p-33@@</p>
<p>@@AG:fields:p-34@@ <a href="../memory/#held-completion">Replay the spring benchmark</a>.</p>
<div id="curve-fit">
<h2>@@AG:fields:h2-10@@</h2>
<p>@@AG:fields:p-35@@</p>
<div class="fit-layout">
<canvas class="fit-stage" id="curve-fit-stage" width="520" height="300" role="img" aria-label="Observed samples, fixed and fading fits, and the known curve"></canvas>
<div class="fit-controls">
<label for="fit-basis">@@AG:fields:label@@</label>
<select id="fit-basis" disabled><option value="1">@@AG:fields:option@@</option><option value="2" selected>@@AG:fields:option-2@@</option></select>
<label for="fit-fixture">@@AG:fields:label-2@@</label>
<select id="fit-fixture" disabled><option value="switch">@@AG:fields:option-3@@</option><option value="stationary">@@AG:fields:option-4@@</option></select>
<label for="fit-checkpoint">@@AG:fields:label-3@@</label>
<input id="fit-checkpoint" type="range" min="0" max="4" value="@@AG:initial:fit-checkpoint@@" disabled>
<output for="fit-basis fit-fixture fit-checkpoint" aria-live="polite">Loading the recorded fits.</output>
<p class="small">@@AG:fields:p-36@@</p>
</div>
</div>
<p>@@AG:fields:p-37@@</p>
</div>
<h2>@@AG:fields:h2-11@@</h2>
<p>@@AG:fields:p-38@@</p>
<p>@@AG:fields:p-39@@</p>
<p id="lessons"><b>What the project already learned</b> is kept short on purpose: one line per lesson, each with the experiment that taught it, in <a href="https://github.com/trbremm/creepy-crawlers/blob/main/LESSONS.md">LESSONS.md</a> (at most 80; wrong ones are retired with the reason, not deleted). Before designing a school or wiring a board, every agent runs <code>python lookup.py</code> with the operation it needs, which searches those lessons together with the shelf of trained parts, their datasheets, the worked examples, the open leads and the lab notebook, and then says in its prediction which part or lesson it reused. The lessons are built like the creatures&rsquo; reflexes: each has a cue (the files or part names it guards), a reaction and the evidence that taught it, so a change to the field-part code or a wiring of a shelf adder fires the lessons that guard them, at the moment of the change, without anyone reading the list.</p>
</section>

<section class="ch" id="density">
<p class="num">@@AG:fields:p-40@@</p>
<h2>@@AG:fields:h2-12@@</h2>
<p>@@AG:fields:p-41@@</p>
<p>@@AG:fields:p-42@@</p>
<table>
<tr><th>points per slice</th><th>relay, summed</th><th>relay, mean (÷ density)</th><th>seek RMSE, summed</th><th>seek RMSE, mean</th></tr>
<tr><td>½×</td><td>0–8% followed</td><td>0–58%</td><td>.34–.71</td><td>.36–.69</td></tr>
<tr><td>1× (as trained)</td><td>100%</td><td>100%</td><td>.08–.09</td><td>.08–.09</td></tr>
<tr><td>2×</td><td>17–42%</td><td>8–92%</td><td>.14–.28</td><td>.17–.24</td></tr>
<tr><td>3×</td><td>8–17%</td><td>8–50%</td><td>.14–.25</td><td>.14</td></tr>
</table>
<p>@@AG:fields:p-43@@</p>
<p><b>Fix tried:</b> the relay schooled with a new density (½× to 3×) and jittered points in every batch, links divided by the density. It follows all 12 trained slices at every density from ¾× to 3× in 3 of 3 seeds, and all 24 slices (twice its training length) at 2× and 3× in 2 of 3. The same school with summed links cannot find one rule for all densities (17–100% at 2×, 8–75% at 3×). Half density stays weak in both. <span class="mute">LOG 2026-12-08 14:52, 15:09; <code>library/density.py</code>, <code>library/density_school.py</code>.</span></p>
<p><b>Then the whole shelf</b> (owner: averaging is now the rule). Every field-port part was retrained with averaged links at mixed density, 3–6 seeds each. Chains take it well. The averaged body wave follows 96 slices alone where the old ones fade (100% against 26–30%), and relays and waves keep 100% at 2× and 3× density. Small cells pay in precision. The averaged seek is 0.107–0.14 against the old 0.08–0.09, even with six times the training. In the bug that costs a third of the food, while the averaged clock, wave and relay cost nothing. Only parts that match the old ones on every test went onto the shelf: one relay, one body wave and one number-to-angle cell. <span class="mute">LOG 2026-12-08 16:11, 17:32.</span></p>
</section>

<section class="ch" id="limits">
<p class="num">@@AG:fields:p-44@@</p>
<h2>@@AG:fields:h2-13@@</h2>
<ul class="facts">
<li><b>Glue is hand-written.</b> The chooser in the creature, the plumbing that asks a memory lobe and uses its answer, and the "lag organ" that lets the feet hear thumps in order are built by hand. Feet without the lag organ heard nothing (0 of 9).</li>
<li><b>Not every part is exact.</b> A tree that does logic from its own twisted shape reaches at best 97% of nodes right at 8 inputs, in one seed; others 80–90%.</li>
<li><b>Traps.</b> Asked to learn HighLife, a small variant of Life, every network learned plain Life and stayed there. Only a part trained first on a general sub-skill (counting neighbours) escaped.</li>
<li><b>Transfer depends on the part and range.</b> With averaged links and mixed-density training, all three relay seeds followed 12 slices from ¾× to 3×. Report where precision breaks down for each part. <a href="#density">Normalization</a></li>
<li><b>No gait switching by itself.</b> A leg rule that changes its gait when the body changes was not found (0 of 3; 1 of 3 with shape-dependent links).</li>
</ul>
</section>

<footer>
<p>@@AG:fields:p-45@@ <a href="https://github.com/trbremm/creepy-crawlers">github.com/trbremm/creepy-crawlers</a>; each claim says how many seeds it rests on.</p>
</footer>
</div>
<script src="../style/pyro.js"></script>
<script src="curve-fit.js"></script>
<script src="../style/pin.js" data-pin="#curve-fit-stage"></script>
</body>
</html>
