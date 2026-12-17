<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Every trained unit of the volumetric-networks project as a tile in a periodic table, and the known operations between units drawn as Feynman-style diagrams, each with its evidence.">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f3efe6,#16130f);--panel:light-dark(#fbf8f1,#211c16);--ink:light-dark(#2b1d12,#efe4d2);--mute:light-dark(#6b5a49,#b3a28c);--line:light-dark(#ddd2bf,#3a3128);--acc:light-dark(#7a3b1e,#d9925f);--code:light-dark(#efe8da,#2a231b);
  --ok:light-dark(#2f6b3a,#7fc08a);--part:light-dark(#8a5a12,#e0b264);--bad:light-dark(#8e2f25,#e8877b)}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:clamp(16px,4vw,44px) max(3vw,14px) 80px}
h1,h2,h3{font-family:Georgia,"Iowan Old Style","Palatino Linotype",serif;font-weight:600;line-height:1.15;text-wrap:balance}
h1{font-size:clamp(28px,4.6vw,44px);margin:0 0 10px}
h2{font-size:clamp(22px,3vw,30px);margin:0 0 8px}
h3{font-size:17px;margin:0 0 4px}
p{margin:0 0 12px;max-width:74ch}
a{color:var(--acc)}
.lede{font-size:18px;max-width:70ch}
.mute{color:var(--mute)} .small{font-size:14px}
.back{font-size:14px;margin-bottom:18px;display:inline-block}
section{margin:46px 0 0;padding-top:22px;border-top:1px solid var(--line)}
.num{font:600 12.5px/1 system-ui;letter-spacing:.08em;text-transform:uppercase;color:var(--acc);margin-bottom:6px}

/* legend and filters */
.bar{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;margin:14px 0 10px}
.bar .lab{font-size:13px;color:var(--mute);font-weight:600;text-transform:uppercase;letter-spacing:.06em}
.key{display:inline-flex;align-items:center;gap:6px;font-size:14px}
.sw{width:22px;height:16px;border-radius:3px;border:1.5px solid var(--ink);display:inline-block}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{font:inherit;font-size:13.5px;padding:4px 10px;border-radius:999px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
.chip[aria-pressed="true"]{background:var(--acc);border-color:var(--acc);color:var(--panel)}
.chip:focus-visible,.tile:focus-visible{outline:2px solid var(--acc);outline-offset:2px}

/* the table */
.table{display:grid;grid-template-columns:repeat(7,minmax(128px,1fr));gap:10px;margin:8px 0 6px;overflow-x:auto;padding-bottom:6px}
.group{display:flex;flex-direction:column;gap:8px;min-width:128px}
.ghead{font:600 13px/1.25 Georgia,serif;color:var(--acc);border-bottom:2px solid var(--acc);padding:0 2px 5px;min-height:38px;display:flex;align-items:flex-end}
.tile{position:relative;text-align:left;font:inherit;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:6px;padding:6px 8px 7px;cursor:pointer;min-height:92px;transition:opacity .2s,transform .15s}
.tile:hover{transform:translateY(-1px)}
.tile .z{position:absolute;left:7px;top:5px;font-size:11px;color:var(--mute);font-variant-numeric:tabular-nums}
.tile .m{position:absolute;right:7px;top:5px;font-size:11px;color:var(--mute);font-variant-numeric:tabular-nums}
.tile .sym{display:block;font:600 27px/1 Georgia,"Iowan Old Style",serif;margin:15px 0 3px}
.tile .nm{display:block;font-size:12.5px;line-height:1.2}
.tile .st{position:absolute;right:7px;bottom:6px;font-size:13px}
/* status: burnt (exact), stippled (works), hatched (partial), pale + struck (failed), dashed (predicted gap), dotted (being tested), double (hand-built) */
.s-exact{background:var(--acc);color:var(--panel);border-color:var(--acc)} .s-exact .z,.s-exact .m{color:color-mix(in srgb,var(--panel) 78%,transparent)}
.s-works{background-image:radial-gradient(color-mix(in srgb,var(--ink) 32%,transparent) 0.9px,transparent 1.3px);background-size:5px 5px}
.s-partial{background-image:repeating-linear-gradient(135deg,color-mix(in srgb,var(--ink) 24%,transparent) 0 1px,transparent 1px 6px)}
.s-failed{border-color:var(--mute);color:var(--mute);background:linear-gradient(to top right,transparent calc(50% - .6px),color-mix(in srgb,var(--mute) 60%,transparent) 50%,transparent calc(50% + .6px)),var(--panel)}
.s-gap{border-style:dashed;border-color:var(--mute);background:transparent;color:var(--mute)}
.s-testing{border-style:dotted;border-width:2.5px}
.s-hand{border-style:double;border-width:4px}
.sw.s-exact{background:var(--acc)}
.dim{opacity:.18}
.tile[aria-pressed="true"]{box-shadow:0 0 0 3px var(--acc)}

/* detail panel */
.detail{margin:14px 0 0;padding:16px 18px;background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--acc);border-radius:8px;min-height:120px}
.detail h3{font-size:21px;margin-bottom:2px}
.detail dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 14px;margin:10px 0 0;font-size:14.5px}
.detail dt{color:var(--mute);font-weight:600}
.detail dd{margin:0;max-width:80ch}
.badge{white-space:nowrap;flex-shrink:0;display:inline-flex;align-items:center;gap:5px;font-size:13px;font-weight:600;padding:2px 9px;border-radius:999px;border:1px solid currentColor;margin-left:6px;vertical-align:3px}
.b-exact,.b-works{color:var(--ok)} .b-partial,.b-testing{color:var(--part)} .b-failed{color:var(--bad)} .b-gap,.b-hand{color:var(--mute)}

/* reactions */
.rx{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px;margin-top:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px 12px}
.card h3{display:flex;justify-content:space-between;gap:8px;align-items:baseline}
.card svg{display:block;width:100%;height:auto;margin:4px 0 6px}
.card .rule{font-size:14.5px;margin:0 0 6px}
.card .ev{font-size:13px;color:var(--mute);margin:0}
.fl{fill:none;stroke:var(--ink);stroke-width:1.7;stroke-linecap:round}
.fl.frozen{stroke-dasharray:5 4}
.fl.wave{stroke:var(--acc);stroke-width:1.6}
.vx{fill:var(--panel);stroke:var(--ink);stroke-width:1.8}
.vg{font:600 17px Georgia,serif;fill:var(--ink);text-anchor:middle;dominant-baseline:central}
.tl{font-size:14.5px;fill:var(--ink)} .tl.m{fill:var(--mute)}
.dot{fill:var(--ink)}
.arrow{fill:var(--ink)}
.legend-fey{display:flex;flex-wrap:wrap;gap:6px 20px;font-size:14px;margin:6px 0 4px}
.legend-fey svg{vertical-align:middle}

/* laws */
.laws{counter-reset:law;list-style:none;padding:0;margin:10px 0 0;display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px}
.laws li{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px 12px 50px;position:relative;font-size:15px}
.laws li::before{counter-increment:law;content:counter(law);position:absolute;left:14px;top:10px;font:600 24px Georgia,serif;color:var(--acc)}
.laws b{display:block;font-family:Georgia,serif;font-size:16px;margin-bottom:2px}
.honest{margin:14px 0;padding:10px 14px;border-left:3px solid var(--mute);background:var(--panel);font-size:14.5px;max-width:80ch}
footer{margin-top:50px;font-size:13.5px;color:var(--mute)}
@media (max-width:760px){.table{grid-template-columns:repeat(7,128px)}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<div class="wrap">
<a class="back" href="./">← the shelves</a> <span class="mute small">·</span> <a class="back" href="../method/">the method</a> <span class="mute small">·</span> <a class="back" href="../lab/">make your own brain →</a>
<p class="honest"><b>History (until 8 December).</b> This was the catalogue before the part library. The trained parts now stand on <a href="./">the shelves</a>, drawn from their places. This page is kept for its older units (several trained on Game of Life, which is no longer used as a training ground) and for the <a href="#reactions">reactions</a> and <a href="#laws">rules</a> below, which still hold.</p>
<h1>@@AG:fields:h1@@</h1>
<p class="lede">@@AG:fields:p@@ <em>reactions</em>: what happens when units are copied, transplanted, overlaid, mirrored or paired. Each is drawn like a small Feynman diagram, and each rests on runs we did, usually three seeds.</p>
<p class="mute small">@@AG:fields:p-2@@</p>

<section id="table" style="border-top:0;margin-top:20px;padding-top:0">
<div class="num">The table</div>
<div class="bar" role="group" aria-label="Status legend">
  <span class="lab">Status</span>
  <span class="key"><span class="sw s-exact"></span>exact (≈100%)</span>
  <span class="key"><span class="sw s-works"></span>works</span>
  <span class="key"><span class="sw s-partial"></span>partly</span>
  <span class="key"><span class="sw s-failed"></span>failed</span>
  <span class="key"><span class="sw s-testing"></span>being tested</span>
  <span class="key"><span class="sw s-hand"></span>hand-built</span>
  <span class="key"><span class="sw s-gap"></span>gap (predicted)</span>
</div>
<div class="bar">
  <span class="lab">Shared along</span>
  <div class="chips" id="axes" role="group" aria-label="Highlight units by the axis their rule is shared along"></div>
</div>
<p class="small mute" id="axisnote">@@AG:fields:p-3@@</p>
<div class="table" id="grid"></div>
<div class="detail" id="detail" aria-live="polite"><p class="mute">@@AG:fields:p-4@@</p></div>
</section>

<section id="reactions">
<div class="num">Reactions</div>
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-5@@</p>
<div class="legend-fey">
  <span><svg width="46" height="12"><line class="fl" x1="2" y1="6" x2="44" y2="6"/></svg> a trained unit, free to change</span>
  <span><svg width="46" height="12"><line class="fl frozen" x1="2" y1="6" x2="44" y2="6"/></svg> a frozen unit</span>
  <span><svg width="46" height="12"><path class="fl wave" d="M2 6 q5 -6 10 0 t10 0 t10 0 t10 0"/></svg> a training signal (new read-out, healing, rehearsal)</span>
</div>
<div class="rx" id="rx"></div>
</section>

<section id="laws">
<div class="num">Laws</div>
<h2>@@AG:fields:h2-2@@</h2>
<ol class="laws">
  <li><b>The sharing law</b>A unit whose rule is shared along an axis transfers along that axis, and only that one. Seen 8 times: board, legs, segments, delay, log-pitch, channels, retina, synapses. It gives "where", not "how fast": speed never transferred.</li>
  <li><b>The cheapest cue</b>A unit learns the cheapest thing that scores. If the skill you want is not the only way to score, you get something else (orbiting instead of slowing; pitch instead of own motion).</li>
  <li><b>Pressure order</b>A cost applied after a skill exists trims it (memory kept 27/27 with less firing). The same cost from the start prevents the skill (energy, tiring, short reach).</li>
  <li><b>Exact before transplant</b>A sub-skill transplants well only once it is exact. The neighbour counter only lifted HighLife when it counted exactly (perfect 3/6, from 0/6).</li>
  <li><b>Bottleneck, not container</b>A direction whose removal breaks a skill is a gate the skill passes through, not where it is stored. Moving it moves nothing; flipping it can flip the behaviour.</li>
  <li><b>Stability wants symmetry, computation wants direction</b>Symmetric links settle downhill but cannot carry a result one way. Long addition: 0 of 10 with symmetric links.</li>
  <li><b>Pairs beat singles</b>Two opposing halves with a link beat one channel: commissure 6/6, canal pairs for every gravity direction, compartments that can erase on reversal.</li>
  <li><b>Quiet when idle</b>A unit may share an output with others only if it is quiet outside its moment. Units whose senses never go silent spoil a blend; a switch is one way to make units quiet (brain lab, 27 worlds). The tentacles agree: two arms fed best when each stayed out of the other's way.</li>
  <li><b>Measure between lessons, not at them</b>A learning rule's map measured at the lesson missed its main trick: reversal practice made memories fade about 10× faster between tastes (1% → 7–13% per encounter).</li>
  <li><b>One memory speed is enough when the world changes at one rate</b>With true lessons one speed reaches 99–100%. With lying lessons, slow and fast chambers add nothing (within 1 point over 3 seeds). Both tests had a single rate of change; mixed rates are untested.</li>
</ol>
<p class="honest"><b>How to read the numbers.</b> "3/3" means 3 of 3 independent runs (seeds). Ranges are over seeds. All runs, logs and predictions written before running are in the project's <a href="https://github.com/trbremm/creepy-crawlers">repository</a>, in <code>LOG.md</code> and <code>log/</code>; each tile names the file it lives in.</p>
</section>

<footer>Made from the project log, 5 December 2026. Units trained on a laptop (Ryzen 7 3750H, GTX 1650) and in the reviewer's cloud runs. The catalogue in code is <code>walk/lobes.py</code> (walking parts).</footer>
</div>

<script>
const GROUPS = [
  ['world', 'Rules of a world'], ['motor', 'Motor'], ['nav', 'Navigate & choose'], ['sense', 'Sense'],
  ['comp', 'Compare & predict'], ['mem', 'Memory & learning'], ['tool', 'Tools & wiring']];
const AXES = {board: 'board space', legs: 'legs', seg: 'body segments', delay: 'delay (time)', freq: 'frequency', pitch: 'log-pitch',
  chan: 'item channels', retina: 'retina', syn: 'synapses', bits: 'bit position', depth: 'depth layers', none: 'not shared'};
const STATUS = {exact: ['✓', 'exact'], works: ['✓', 'works'], partial: ['◐', 'partly'], failed: ['✗', 'failed'], gap: ['?', 'gap: predicted'], testing: ['…', 'being tested'], hand: ['✎', 'hand-built']};
// sym, name, group, size, axis, status, job, io, school, evidence, limits, where
const U = [
 ['Lf','Life rule','world',594,'board','exact','Predicts the next Game of Life board.','board → next board','Learned from ~100 example pairs; one 3×3×3 rule shared over the board, 5 settles.','Life exact; runs unchanged on bigger boards. A per-place volume (152k numbers) only blurs the rule; a dense net (526k) fails.','HighLife traps it: every volume learns plain Life and stays there.','ca/ca.py, ca/runs/tied_life_1_None.pt'],
 ['Nc','Neighbour counter','world',null,'board','exact','Counts each cell\'s live neighbours: a general sub-skill.','board → counts per cell','"Feature school", graded; then frozen.','Plugs into every rule with only a new read-out. Exact counter first, then HighLife: trap escaped 6/6, HighLife bar 5/6, perfect 3/6 (from scratch: 0/6).','Where it miscounts a rare class (dead with 7), the rule leaks.','ca/counter.py, ca/hlskill.py, ca/runs/counter_0.pt'],
 ['Fa','Family volumes','world',null,'depth','works','Still lifes, oscillators, ships: one volume per pattern family, 16 layers along depth.','board → next board','Trained per family (3 seeds each).','Each parent is best on its own family. Side by side + healing composes (all three 1.16% vs joint 0.55%).','Clusters inside are not tools: deleting one is never selective (0/12). Families can\'t rebuild Life on random soups (29.6% vs 29.4% baseline).','ca/spatial.py, ca/sparith.py'],
 ['Bb','Brian\'s Brain with memory','world',null,'board','partial','Brian\'s Brain from one frame at a time: needs a hidden "dying" state.','frame → next frame (recurrent)','3 models × 3 seeds.','1 of 3 memory seeds invented the hidden state: 99.8% of dying cells kept off, 97.6% of births caught.','None exact; the "born at exactly 2" bump stays hard.','ca/bb.py'],
 ['Fd','Folding volume','world',null,'none','partial','16 units that move in a fold space; links depend on distance, so the chain must fold to connect its ends.','board → next board','Reach shrinks during training (protein-folding idea).','Chains begin to fold: ends 15 → 11 apart, 3/3. With a reach that always bridges the ends, Life is kept in 2 of 3.','But then the chain does not fold (ends 13–15 apart): nothing rewards short wiring, and a fixed chain does as well (2 of 3). Folding as a wiring method is not shown.','ca/fold.py'],
 ['Ad','Long adder','world',null,'bits','partial','Adds long binary numbers with a gated, settling 1-D volume.','two bit strings → sum','Train on 8 bits; gate, noise on neurons, scoring at two settle counts.','8 → 128 bits perfect in 1 of 5 runs (reproduced: 1 of 5).','Fragile. Symmetric links break it: 0 of 10.','arith/add.py, arith/runs/tied_two_0.pt'],

 ['Lg','Leg rule','motor',null,'legs','works','Walks and steers: one rule per leg.','turn command → joint speeds','Evolution strategies (ES).','3/3 steer (26–27 m in 6 s); runs 8 and 12 legs unchanged.','Not 4 legs.','walk/lobes.py "legs"'],
 ['Sp','Spinning legs','motor',null,'legs','works','The most complete leg rule: steer, reverse, spin on the spot.','drive per side → joint speeds','ES.','3/3: turns on the spot at 2.4–2.5 rad/s; forward 26.5–27 m; reverse 30–31 m; 12 legs too.','No stop.','walk/lobes.py "legs_spin"'],
 ['Mp','Millipede segments','motor',null,'seg','works','The crawler\'s leg rule, one copy per body segment.','neighbour phases → legs + bend','Frozen transfer from the 6-legged crawler.','Runs a millipede with no retraining (12–27 m, 3/3), still working on 40 segments.','A learned bend on top: small and mixed.','walk/milli.py, walk/milli_es.py'],
 ['Tc','Tentacle segment cell','motor',217,'seg','works','One cell in every segment of a hanging tentacle.','bend, touch, neighbours, command → torque','ES, 3 seeds.','Hangs still 6/6; curls on command 3/3 when every cell hears it.','0/3 when the command must travel down cell by cell. Holding objects is the bottleneck.','walk/tentcell.py'],
 ['Mu','Tentacle muscle cell','motor',196,'seg','works','Shared muscle cell for the redesigned 8-segment arm (reviewer\'s branch).','own angle, tip error, neighbours → muscle pair','ES, 600 generations, curling to the left only.','Its curl eigenvector is a dial: ×0 straight, ×0.5 less, ×−1 curls purposefully to the unpractised side. Works on a floor arm in water.','Mirror errors ~2 m; seed 3 unfinished.','walk/tentacle_toy/mirror/'],
 ['Hv','Hover controller','motor',null,'none','hand','Keeps a fly-sized flapper hovering in the flight world.','height, tilt → wing settings','Hand-written check that the world is flyable.','Hovers at stroke amplitude ~143°.','A reference, not learned yet.','walk/flight.py'],

 ['Nv','Navigator','nav',null,'none','works','Steers a dot to targets around obstacles.','2 target eyes, 3 antennae → turn','ES on a dot, then put on legs.','3/3; touching 11% → 1–2%; works on legs 9/9 pairs.','','walk/lobes.py "navigate"'],
 ['Sk','Skill brains ×10','nav',null,'none','works','seek, listen, avoid, flee, orbit, hug, trail, warm, climb, contour.','22 senses → turn, claws','One school each, easy first.','Each 3/3; on legs 9/9.','Each is a specialist; choosing between them is a separate unit (Hb).','walk/skills.py, walk/lobes.py'],
 ['Fo','Forager','nav',null,'none','works','Finds food while avoiding danger.','food eyes, danger eyes, hunger, fear → turn','ES; starvation version.','6–8.5 food/min vs 0.7 random; hunger used as a drive 3/3.','Fear unused: the predator was not worth avoiding.','walk/forage.py'],
 ['Hm','Two halves + link','nav',45,'none','works','Two mirror halves of a brain with a link between them (commissure).','left/right senses → left/right drive','ES, 3 seeds per wiring.','On the right wiring 6/6 better: seek 22–23 → 27.9 m; avoid touching 6–7% → 1–3%.','Rescues the wrong wiring only 1 of 6.','walk/crosswire.py'],
 ['Ft','Feet that listen','nav',null,'none','works','Walks to a thumper from the order in which the feet feel it.','6 foot lags → turn','ES.','3/3 (12–13.5 m; −8 to −11 without the order); legs 9/9.','The lag organ is hand-built.','walk/lobes.py "feel_thump"'],
 ['Hb','Hub','nav',343,'none','partial','A learned chooser between skill brains.','senses, brain outputs → which brain drives','Copy the hand switch, then ES.','6.8–9.9 points vs the hand switch 7.5.','Only seek + flee + avoid with the hand switch scores 10.4: choosing is still the weak part.','walk/hub.py'],

 ['Tp','Tape lobe','sense',178,'delay','works','A delay line in front of the ears that listens for the mate\'s rhythm.','sound → filtered sound','School on streams, then frozen in front of the hearing brains.','2–3× hearing in the busy world (8.9–10.9 vs 2.9–4.6 m), ahead of a GRU (929 numbers) for all 9 pairs; really uses rhythm.','Still half the oracle; costs 1.6–2.5 m in quiet.','walk/rhythm.py'],
 ['Co','Cochlea lobe','sense',114,'freq','works','Resonators along frequency (inner-ear orientation).','sound → band energies','School on streams.','Re-tunes to another species\' rhythm by read-out alone.','In the world the time-oriented tape still hears best.','walk/rhythm2.py'],
 ['Pi','Pitch sheet','sense',166,'pitch','works','One rule shared along log-pitch, with Doppler in the data.','pitch bands → mate signal','School with Doppler at 30 m/s.','~4× busy-world hearing, 70–80% of the oracle; within 1–2 m of nets with 10–30× the numbers.','The "my own movement explains this shift" link only faintly.','walk/rhythm4.py'],
 ['Cn','Canal pairs','sense',null,'none','works','Push-pull pairs of canals for orientation (inner ear).','body motion → gravity direction','Orientation school (reviewer\'s branch).','Every gravity direction handled equally; single canals at right angles learn only "down" (3–4× worse sideways).','Some runs stall when practice starts on a hard school.','cog_orient/'],

 ['Cp','Comparator','comp',61,'chan','exact','Says whether two items are the same, one shared cell per channel, pooled verdict.','item, memory, probe → same / different','Same-or-different school, 3 seeds.','Novel items 100%; decoys in never-practised channels 100%; 24 channels 100% untrained. The raw cell invented the comparison.','A decoy differing in 1 of 16 channels: 65–77% (mean pooling dilutes it).','walk/sameschool.py'],
 ['Wr','"Where" sheet','comp',234,'retina','partial','Predicts where a dot will be, also behind covers.','retina → future position map','Left half of the retina only.','Unseen right half 1.5–2.0 cells (big nets 21–27); finds the dot after a wider cover 82–86%.','Drifts while the dot is hidden; faster dots fail (4.6–5.3 cells).','walk/permschool.py'],
 ['Im','Mutual imagination','comp',null,'none','works','Two arms with one shared rule each predict the other by running their own rule on it.','own state, other arm\'s state → where the other will be','Learned imagination of its own arm (reviewer\'s branch), then run on the neighbour.','Two arms feeding one mouth: 680 eaten vs 391 for one ball per arm, 6× less arm-on-arm contact; a central brain adds nothing (682). 30 games per condition.','Hand-written arm brains; learned cells not coordinated yet.','walk/tentacle_toy/two/'],
 ['Xp','Extrapolator','comp',298,'retina','failed','The "where" sheet plus products for moving activity by a carried speed.','retina → future position map','Graded speeds, acceleration, covers.','Unseen half kept (1.6–1.7 cells).','Never carried speed: faster dots 4.3–4.5 cells; a GRU did better inside its practised half (1.8).','walk/extrapschool.py'],

 ['Mh','Memory lobe','mem',250,'none','exact','Holds a fact through silence: hold, latest, "which side is good today".','cue, outcome → recalled fact','Memory schools, 3 schools × 3 cells × 3 seeds.','27/27 right at 10–80 s; no-memory control 49–52%. Transplanted unchanged to the wall world: short side on 99–100% of later trips, 9/9.','','walk/memschool.py, walk/mapmem.py'],
 ['Wh','Way home','mem',null,'none','partial','Keeps track of the way home from own speed and turning.','speed, turn rate → home direction, distance','Way-home school, 9 runs.','Points home within 8–15° on walks of trained length (no memory: 38°).','At 2× the length 22–37°, at 4× 40–66°: does not hold beyond practice.','walk/memschool.py "home"'],
 ['Mb','Learning rule','mem',59,'syn','exact','One plasticity rule shared by every synapse: learns an odour\'s meaning from one dopamine pulse.','Kenyon cells + dopamine → approach / avoid','Meta-trained on episodes (mushroom body).','100% at 4 odours, 96–97% at 12, 97–98% with twice the Kenyon cells, all untrained; 100% after reversals when practised. Trained live: 99–100% on 600-encounter streams.','Without reversal practice it only adds (40–45% after a flip).','walk/mbschool.py, walk/mb3.py'],
 ['Hg','Hourglass','mem',75,'syn','works','Kenyon cells → a narrow waist of 8 compartments → behaviour.','as Mb','As Mb.','Reinvents push-pull: the waist collapses to 1–2 directions with both dopamine signs (6/6); can erase a memory on reversal.','Not better than one output in the live stream while all compartments share one forgetting rate.','walk/mb2.py, walk/mb_eigen.py'],
 ['Ch','Memory chambers','mem',82,'syn','partial','Hourglass where each compartment forgets at its own speed (short- and long-term memory).','as Mb','Trained on live streams, then on streams where one lesson in four lies.','Keeps fast and slow chambers (0.1% to 32% forgetting per encounter), but scores the same as one speed.','With lying lessons, 8 chambers minus one speed: +0.2, +1.1, −0.1 points (3 seeds, at 75% true; best possible 81.5%, one speed 79.1–80.0%). One run of 15 collapsed to chance.','walk/mb4.py'],

 ['Ei','Function eigen-tools','tool',null,'depth','works','Finds the directions inside a volume that one function passes through.','gradients → tool directions','Generalised eigen-problem: one clause vs the rest.','Selective in 7/36 (variance-based: 0/36). A clean "birth" direction; the same tool reads the memory map\'s eigenvalues.','Bottleneck, not container: transplanting the birth directions moves nothing (92–98% birth errors).','ca/eigen_function.py, ca/eigen_combine.py'],
 ['Sw','Small-world links','tool',null,'none','works','A few long links across a sheet.','—','Orientation-school sheet (reviewer\'s branch).','2 long links close ~80% of the ordered → shuffled gap; path length to the read-out explains most of it.','35 local links help less than path length predicts.','cog_smallworld/'],

 ['Tx','Transmitters','nav',62,'none','works','Four broadcast signals set how loudly each skill brain speaks; every skill runs all the time.','six drives → 4 transmitters → 6 gains','Copy the hand switch, then ES on whole days.','12.2 / 14.6 / 10.7 points against the hand switch\'s 7.9 on the same 60 worlds (3 of 3 seeds); caught 8–10% of days against 13%.','A fixed seek + flee + avoid set scores 11.1: clearly beaten in 1 of 3 seeds. Two transmitters get a quarter of the gain; one or none lose to the switch. They keep no memory (time constants under 0.04 s).','walk/superbug.py'],
 ['Rt','Route rule','nav',1673,'board','works','One rule on every cell of a place sheet; activity settles and each cell points along the way to the nearest goal.','links to neighbours, goal cells → a direction per cell','Route school: random 8 × 8 mazes, target = shortest-route sides; settle counts over a 4× range.','Where practised it equals the hand rule (100% of 8 × 8 mazes exact, 3 of 3 seeds). On 32 × 32 sheets, unchanged, a walker gets there in 80–84% of starts, whatever the settling.','Trained at two settle counts only, the answer does not rest (30–98%). Not an exact planner on big mazes (10–23% of mazes exact), and not meant to be.','walk/routeschool.py'],
 ['Ps','Place sheet','nav',null,'none','hand','A sheet of place cells that wires itself by walking: two cells are linked once the bug has walked from one to the other.','own cell, bumps, meals → where to walk','Hand-built probe; the route rule above is the first learned part.','Maze of 16 rooms: 22–25 food a day against 16.4 with no memory (60 worlds); over a 3× longer day 77 against 51, and still rising.','Hand-written wiring, food memory, empty trace and curiosity. Chambers of different sizes added by hand gave nothing. The bug is told which cell it is in.','walk/mazemem.py'],
 ['Ve','Velocity unit','comp',null,'retina','gap','Predicted: a shared now × then coincidence cell (a fly-style motion detector) that reports local speed exactly.','retina → speed per place','Velocity school, then transport.','Expected to give what Wr and Xp lack: faster dots and hidden motion.','','proposed'],
 ['Gp','Grip','motor',null,'seg','gap','Predicted: a hold-on unit for the tentacle.','touch, load → grip','Grab school, smaller lessons.','Needed: only 23% of 3-D catches reach the mouth.','','proposed'],
 ['Gr','Map','nav',null,'none','gap','Predicted: a place memory (grid-code-like) for routes.','own motion, landmarks → place','Grid-code school.','Needed: 6 evolved map lobes found only a fixed habit. In an open field a place-code map added only 3–5 food over "stay near the last meal" (73 against 76); a maze is where it is needed.','','proposed'],
 ['Sm','Self-motion link','sense',null,'pitch','gap','Predicted: "my movement explains this pitch shift".','own speed, pitch → corrected pitch','Training where own motion is the only way to score.','Needed: two schools ignored own motion because cheaper cues scored.','','proposed'],
];

const grid = document.getElementById('grid'), detail = document.getElementById('detail');
let selected = null, axisSel = null, z = 0;
const tiles = [];
for (const [g, gname] of GROUPS) {
  const col = document.createElement('div'); col.className = 'group';
  col.innerHTML = `<div class="ghead">${gname}</div>`;
  for (const u of U.filter(u => u[2] === g)) {
    const [sym, name, , size, axis, st] = u; const b = document.createElement('button');
    const isGap = st === 'gap'; if (!isGap) z++;
    b.className = `tile s-${st}`; b.type = 'button'; b.setAttribute('aria-pressed', 'false');
    b.innerHTML = `<span class="z">${isGap ? '' : z}</span><span class="m">${size ?? ''}</span><span class="sym">${sym}</span><span class="nm">${name}</span><span class="st" aria-label="${STATUS[st][1]}">${STATUS[st][0]}</span>`;
    b.dataset.axis = axis; b.addEventListener('click', () => show(u, b)); col.appendChild(b); tiles.push(b);
  }
  grid.appendChild(col);
}
function show(u, b) {
  const [sym, name, , size, axis, st, job, io, school, ev, lim, where] = u;
  if (selected) selected.setAttribute('aria-pressed', 'false'); selected = b; b.setAttribute('aria-pressed', 'true');
  detail.innerHTML = `<h3>${sym} · ${name}<span class="badge b-${st}">${STATUS[st][0]} ${STATUS[st][1]}</span></h3>
    <p style="margin:4px 0 0">${job}</p><dl>
    <dt>Takes → gives</dt><dd>${io}</dd>
    <dt>Size</dt><dd>${size ? size.toLocaleString() + ' learned numbers' : '—'}</dd>
    <dt>Shared along</dt><dd>${AXES[axis]}</dd>
    <dt>${st === 'gap' ? 'How to build' : 'How it was taught'}</dt><dd>${school}</dd>
    <dt>${st === 'gap' ? 'Why' : 'Evidence'}</dt><dd>${ev}</dd>
    ${lim ? `<dt>Limits</dt><dd>${lim}</dd>` : ''}
    <dt>Where</dt><dd><code>${where}</code></dd></dl>`;
}
const axes = document.getElementById('axes'); const used = [...new Set(U.map(u => u[4]))];
for (const a of ['all', ...used]) {
  const c = document.createElement('button'); c.className = 'chip'; c.type = 'button'; c.textContent = a === 'all' ? 'show all' : AXES[a];
  c.setAttribute('aria-pressed', a === 'all' ? 'true' : 'false');
  c.addEventListener('click', () => { axisSel = a === 'all' ? null : a; [...axes.children].forEach(x => x.setAttribute('aria-pressed', x === c ? 'true' : 'false'));
    tiles.forEach(t => t.classList.toggle('dim', axisSel !== null && t.dataset.axis !== axisSel)); });
  axes.appendChild(c);
}

// reactions: ins [label, frozen?], glyph, wave label or null, outs [label], status, title, rule, evidence
const R = [
 ['Copy along an axis', [['one unit', 0]], '×', null, ['N copies, new sizes'], 'works', 'Share one rule along an axis; the copies handle sizes and places never trained.', 'Life on bigger boards; legs 8/12; millipede 40 segments; 24 channels; unseen retina half; 400 Kenyon cells: all untrained. Speed never transferred.'],
 ['Transplant a general sub-skill', [['sub-skill', 1], ['new task', 0]], '⇢', 'new read-out', ['new skill'], 'works', 'Freeze a general sub-skill and give it only a new read-out.', 'Counter → HighLife perfect 3/6 (0/6 from scratch); memory lobes → wall world 9/9; dot brain → legs 9/9; cochlea → another species.'],
 ['Transplant a task-specific part', [['task part', 1], ['other task', 0]], '⇢', 'new read-out', ['no skill'], 'failed', 'Parts cut from a task-specific network are too narrow to reuse.', 'Frozen features from task nets didn\'t transfer; the eigen "birth" directions carry no birth (92–98% errors).'],
 ['Fine-tune from another', [['parent', 0]], '∂', 'training', ['child + parent\'s traps'], 'partial', 'Starting from another network\'s weights helps, but the child inherits its traps.', 'HighLife fine-tunes stay in the plain-Life trap.'],
 ['Superpose (offset 0)', [['A', 1], ['B', 1]], '⊕', 'healing', ['A ⊕ B'], 'failed', 'Adding two volumes in the same layers makes them interfere.', 'Healed overlays 11–14% error vs 2.8–7.3% for the better parent (3 pairs × 3 seeds).'],
 ['Side by side', [['A', 1], ['B', 1]], '∥', 'healing', ['A ∥ B'], 'works', 'Stack volumes without overlap, then re-balance the read-out.', 'All three families 1.16% vs joint training 0.55%; raw (no healing) does not compose: the confident "copy" dominates.'],
 ['Rebuild a whole from parts', [['still', 1], ['osc', 1], ['ship', 1]], 'Σ', 'healing', ['Life on soups?'], 'failed', 'Parts trained on special cases can\'t make the general rule.', 'Best composite 29.6% on soups vs 29.4% for "all dead"; a soup-trained volume gets 0.00%.'],
 ['Cut a cluster', [['volume', 1]], '✂', null, ['volume − cluster'], 'failed', 'Clusters of layers are not tools: cutting one hurts every family.', 'Selective in 0 of 12 clusters (3 seeds).'],
 ['Eigen dial', [['skill', 1]], 's', null, ['s = 0: off', 's = 0.5: less', 's = −1: mirror'], 'works', 'Scale a skill\'s eigen-direction: off, weaker, stronger or mirrored.', 'Tentacle curl (2 seeds): ×−1 curls purposefully to the unpractised side (a mirror, not a stretch); a random direction changes nothing.'],
 ['Blend with own mirror', [['cell', 1], ['mirror', 1]], '½', 'w', ['straight, aimless'], 'partial', 'Run a cell and its eigen mirror side by side, mixed by w.', 'w = 0.5 cancels the curl, but the arm stops aiming too; far reach better in 1 of 2 seeds. Symmetry brings stillness, not skill (law 6).'],
 ['Turn a unit over', [['cell', 1]], '↻', 'new pose', ['same skill'], 'works', 'A cell that reads only its own segment\'s frame does not care which way up it hangs.', 'Muscle cell trained hanging in air reaches on a floor arm in water: 18–33 cm, about as well.'],
 ['Imagine each other', [['arm A', 1], ['arm B', 1]], '◎', 'shared rule', ['coordinated pair'], 'works', 'Each arm predicts the other with its own rule and avoids it; no central brain needed.', 'Two arms 680 eaten vs 391 (one ball each) and 682 (central brain), 30 games each.'],
 ['Pair two halves', [['left', 0], ['right', 0]], '⇄', null, ['pair + link'], 'works', 'Mirror halves with a link between them turn "more of this" into a comparison.', 'Commissure 6/6 better; canal pairs for every gravity direction; hourglass compartments reinvent the pair 6/6.'],
 ['Learn B after A', [['A', 0], ['B lessons', 0]], '→', null, ['B, A erased'], 'failed', 'Learning a second rule after the first, without rehearsal, erases the first.', 'Life erased in every arm (3/3 each); keeping B in spare directions softens it (34% vs 50%). Learned together: both kept.'],
 ['Learn A and B together', [['A lessons', 0], ['B lessons', 0]], '+', null, ['A and B'], 'works', 'Joint training fits two rules in one volume, even in a few spare directions.', 'Life kept perfectly (0.00–0.01%) while Seeds was learned, every arm, 3 seeds.'],
 ['Add a cost after the skill', [['skill', 0]], '−E', 'cost, ramped', ['same skill, cheaper'], 'works', 'A cost added after a skill exists trims it; from the start it prevents it.', 'Memory kept 27/27 with less firing; energy from step 0, tiring and short reach all blocked learning.'],
 ['Make links symmetric', [['volume', 0]], '⇌', null, ['settles, can\'t compute'], 'failed', 'Symmetric links guarantee settling but can\'t route a result one way.', 'Long addition: 0 of 10 symmetric runs, even at the trained 8 bits.'],
 ['Blend outputs', [['unit 1', 1], ['unit 2', 1]], 'Σu', null, ['one turn'], 'partial', 'Add the units\' commands all the time. Works only when every unit is quiet outside its moment.', 'Brain lab, 27 worlds × 30 days: avoid + seek blend better 27/27; flee + seek worse 27/27 (flee always sees the spider). A flee that is quiet outside its moment rescues it: 1.2 → 14.0 points (switch 9.5).'],
 ['Broadcast instead of switch', [['skill 1', 1], ['skill 2', 1], ['skill 3', 1]], '∿', '4 transmitters', ['one body'], 'works', 'All skills run; a few broadcast signals set each one\'s gain.', 'Four transmitters beat the hand switch in 3 of 3 seeds (+4.3, +6.7, +2.8 on 60 shared worlds). Against a fixed three-skill set: ahead in 1 of 3.'],
 ['Add a been-here trace', [['rough direction', 1]], '+', 'fading trace', ['gets there'], 'works', 'A direction sense that is wrong in a few places circles for ever; a fading mark on places just walked breaks the circles.', 'Route rule on 32 × 32 mazes: gets there 30–98% plain, 98–100% with the trace, walking 1.0–1.45 × the shortest route (3 seeds).'],
 ['Turn the scale dial', [['rule (small sheet)', 1]], '→', 'step towards bigger', ['rule for bigger sheets'], 'partial', 'The step in weight space from "practised small" to "practised a little bigger" is a scale direction.', 'A short walk along it helps unseen sizes in 3 of 3 seeds (gets there 98 / 60 / 71% → 99 / 97 / 76%); the same walk towards "more practice" hurts. Pushing to 2× helps in 1 of 3 and then breaks.'],
 ['Choose between units', [['skill 1', 1], ['skill 2', 1], ['skill 3', 1]], '?', 'chooser', ['one body'], 'partial', 'Skills compose when something chooses who drives; choosing well is hard.', 'Learned hub 6.8–9.9 vs hand switch 7.5; three skills with the hand switch 10.4.'],
];
function fey(r) {
  const [, ins, glyph, wave, outs] = r; const W = 384, H = 132, vx = 168, vy = 70;
  const ys = n => n === 1 ? [vy] : Array.from({length: n}, (_, i) => 24 + i * (H - 48) / (n - 1));
  let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${ins.map(i => i[0]).join(' and ')} meet at ${glyph}, giving ${outs.join(', ')}">`;
  const arrowAt = (x1, y1, x2, y2) => { const mx = (x1 + x2) / 2, my = (y1 + y2) / 2, a = Math.atan2(y2 - y1, x2 - x1) * 180 / Math.PI; return `<path class="arrow" transform="translate(${mx} ${my}) rotate(${a})" d="M5 0 L-4 -4 L-4 4 Z"/>`; };
  ys(ins.length).forEach((y, i) => { const [lab, frozen] = ins[i];
    s += `<line class="fl${frozen ? ' frozen' : ''}" x1="92" y1="${y}" x2="${vx - 16}" y2="${vy + (y - vy) * 0.12}"/>` + arrowAt(92, y, vx - 16, vy + (y - vy) * 0.12) + `<circle class="dot" cx="92" cy="${y}" r="2.6"/><text class="tl" x="86" y="${y}" text-anchor="end" dominant-baseline="central">${lab}</text>`; });
  ys(outs.length).forEach((y, i) => { s += `<line class="fl" x1="${vx + 16}" y1="${vy + (y - vy) * 0.12}" x2="${W - 150}" y2="${y}"/>` + arrowAt(vx + 16, vy + (y - vy) * 0.12, W - 150, y) + `<circle class="dot" cx="${W - 150}" cy="${y}" r="2.6"/><text class="tl" x="${W - 143}" y="${y}" dominant-baseline="central">${outs[i]}</text>`; });
  if (wave) { let d = `M${vx} 6`; for (let k = 0; k < 8; k++) d += ` q${k % 2 ? -6 : 6} 3.4 0 6.8`; s += `<path class="fl wave" d="${d}"/><text class="tl m" x="${vx + 10}" y="12">${wave}</text>`; }
  s += `<circle class="vx" cx="${vx}" cy="${vy}" r="16"/><text class="vg" x="${vx}" y="${vy}">${glyph}</text></svg>`; return s;
}
const rx = document.getElementById('rx');
for (const r of R) {
  const [title, , , , , st, rule, ev] = r; const c = document.createElement('article'); c.className = 'card';
  c.innerHTML = `<h3>${title}<span class="badge b-${st}">${STATUS[st][0]} ${STATUS[st][1]}</span></h3>${fey(r)}<p class="rule">${rule}</p><p class="ev">${ev}</p>`;
  rx.appendChild(c);
}
</script>
</body>
</html>
