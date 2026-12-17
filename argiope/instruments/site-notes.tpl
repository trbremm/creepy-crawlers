<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="How the project developed, chapter by chapter: small shared local rules that walk, sense, choose and remember, trained in isolated schools and put together into a creature.">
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
<p class="lede">@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@ <em>see</em> what emerges, not to beat other methods. Every result says how many independent runs (seeds) it rests on, because single runs have misled us before. Where a part was built by hand rather than learned, the notes say so.</p>

<p class="small"><a href="../method/">The method, briefly</a> · <a href="../journal/">the journal, day by day</a> · <a href="../timeline/">The painted cave</a></p>


<section id="map" style="margin:28px 0 0">
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-4@@</p>
<div class="schem" role="img" aria-label="Schematic: seven senses, each wired to its own skill brain; the skill brains' turn commands go to a hand-written chooser, which also hears a learned memory lobe and the body's hunger and cold; the chooser sends one turn command to six legs that all run the same learned rule and are coupled to their neighbours.">
<svg viewBox="0 0 900 600" xmlns="http://www.w3.org/2000/svg" font-family="system-ui,-apple-system,Segoe UI,sans-serif">
  <defs>
    <marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="s-arrowhead"/></marker>
  </defs>
  <!-- column headings -->
  <text x="85" y="26" class="s-h" text-anchor="middle">Senses</text>
  <text x="355" y="26" class="s-h" text-anchor="middle">Skill brains</text>
  <text x="625" y="26" class="s-h" text-anchor="middle">Choosing and memory</text>
  <text x="810" y="26" class="s-h" text-anchor="middle">Legs</text>
  <text x="355" y="44" class="s-note" text-anchor="middle">each sees only its own sense</text>

  <!-- senses -> skills, one row each -->
  <g class="s-wire">
    <line x1="150" y1="80" x2="253" y2="80" marker-end="url(#ah)"/><line x1="150" y1="138" x2="253" y2="138" marker-end="url(#ah)"/>
    <line x1="150" y1="196" x2="253" y2="196" marker-end="url(#ah)"/><line x1="150" y1="254" x2="253" y2="254" marker-end="url(#ah)"/>
    <line x1="150" y1="312" x2="253" y2="312" marker-end="url(#ah)"/><line x1="150" y1="370" x2="253" y2="370" marker-end="url(#ah)"/>
    <line x1="150" y1="428" x2="166" y2="428"/><line x1="236" y1="428" x2="253" y2="428" marker-end="url(#ah)"/>
  </g>
  <g class="s-box-sense">
    <rect x="20" y="58" width="130" height="44" rx="7"/><rect x="20" y="116" width="130" height="44" rx="7"/><rect x="20" y="174" width="130" height="44" rx="7"/>
    <rect x="20" y="232" width="130" height="44" rx="7"/><rect x="20" y="290" width="130" height="44" rx="7"/><rect x="20" y="348" width="130" height="44" rx="7"/>
    <rect x="20" y="406" width="130" height="44" rx="7"/>
  </g>
  <g class="s-t" text-anchor="middle">
    <text x="85" y="85">eyes on food</text><text x="85" y="143">eyes on the spider</text><text x="85" y="201">5 antennae</text>
    <text x="85" y="259">scent (2 tips)</text><text x="85" y="317">2 ears</text><text x="85" y="375">warmth</text><text x="85" y="433">6 feet</text>
  </g>
  <!-- lag organ (hand-built) -->
  <rect x="166" y="410" width="70" height="36" rx="6" class="s-box-hand"/>
  <text x="201" y="425" class="s-small" text-anchor="middle">lag organ</text><text x="201" y="438" class="s-small" text-anchor="middle">(by hand)</text>

  <!-- skill brains (learned) -->
  <g class="s-box-learned">
    <rect x="255" y="58" width="200" height="44" rx="7"/><rect x="255" y="116" width="200" height="44" rx="7"/><rect x="255" y="174" width="200" height="44" rx="7"/>
    <rect x="255" y="232" width="200" height="44" rx="7"/><rect x="255" y="290" width="200" height="44" rx="7"/><rect x="255" y="348" width="200" height="44" rx="7"/>
    <rect x="255" y="406" width="200" height="44" rx="7"/>
  </g>
  <g class="s-t">
    <text x="268" y="78">seek food</text><text x="268" y="136">flee the spider</text><text x="268" y="194">dodge obstacles</text>
    <text x="268" y="259">follow a scent trail</text><text x="268" y="317">go to the chirping mate</text><text x="268" y="375">find the warm spot</text><text x="268" y="433">follow the drumming</text>
  </g>
  <g class="s-small"><text x="268" y="94">two mirror halves + link</text><text x="268" y="210">two mirror halves + link</text></g>
  <!-- the two halves icon -->
  <g class="s-half"><rect x="412" y="70" width="14" height="20" rx="3"/><rect x="432" y="70" width="14" height="20" rx="3"/><rect x="412" y="186" width="14" height="20" rx="3"/><rect x="432" y="186" width="14" height="20" rx="3"/></g>
  <g class="s-link"><line x1="426" y1="80" x2="432" y2="80"/><line x1="426" y1="196" x2="432" y2="196"/></g>

  <!-- skills -> chooser -->
  <g class="s-wire">
    <path d="M455,80 C495,80 500,215 538,215" fill="none" marker-end="url(#ah)"/><path d="M455,138 C495,138 500,240 538,240" fill="none" marker-end="url(#ah)"/>
    <path d="M455,196 C495,196 500,265 538,265" fill="none" marker-end="url(#ah)"/><path d="M455,254 C495,254 500,290 538,290" fill="none" marker-end="url(#ah)"/>
    <path d="M455,312 C495,312 500,315 538,315" fill="none" marker-end="url(#ah)"/><path d="M455,370 C495,370 500,340 538,340" fill="none" marker-end="url(#ah)"/>
    <path d="M455,428 C495,428 500,365 538,365" fill="none" marker-end="url(#ah)"/>
  </g>
  <text x="470" y="474" class="s-small" text-anchor="middle">7 turn commands</text>

  <!-- memory lobe (learned) -->
  <rect x="540" y="56" width="170" height="96" rx="8" class="s-box-learned"/>
  <text x="552" y="78" class="s-t">memory lobe</text>
  <text x="552" y="96" class="s-small">a ring of 24 units, one</text><text x="552" y="110" class="s-small">shared rule; learned in</text><text x="552" y="124" class="s-small">a school, used frozen:</text><text x="552" y="138" class="s-small">which way round a wall?</text>
  <g class="s-ring">
    <circle cx="688" cy="76" r="2.6"/><circle cx="694.9" cy="78.9" r="2.6"/><circle cx="697.8" cy="85.8" r="2.6"/><circle cx="694.9" cy="92.7" r="2.6"/><circle cx="688" cy="95.6" r="2.6"/><circle cx="681.1" cy="92.7" r="2.6"/><circle cx="678.2" cy="85.8" r="2.6"/><circle cx="681.1" cy="78.9" r="2.6"/>
  </g>
  <line x1="625" y1="152" x2="625" y2="186" class="s-wire-hand" marker-end="url(#ah)"/>
  <text x="632" y="172" class="s-small">wired by hand</text>

  <!-- chooser (hand-built) -->
  <rect x="540" y="190" width="170" height="196" rx="8" class="s-box-hand"/>
  <text x="552" y="212" class="s-t">chooser</text>
  <text x="552" y="228" class="s-small">a hand-written switch:</text>
  <g class="s-small">
    <text x="552" y="250">spider close → flee</text><text x="552" y="266">something ahead → dodge</text><text x="552" y="282">cold → warmth</text>
    <text x="552" y="298">scent → follow it</text><text x="552" y="314">fed → go to the mate</text><text x="552" y="330">(by ear or by feet)</text><text x="552" y="346">otherwise → food</text>
  </g>
  <text x="552" y="372" class="s-small s-mute">tried instead: a learned hub</text>

  <!-- body state -->
  <rect x="540" y="430" width="170" height="44" rx="7" class="s-box-hand"/>
  <text x="625" y="450" class="s-t" text-anchor="middle">body state</text><text x="625" y="465" class="s-small" text-anchor="middle">hunger, cold</text>
  <line x1="625" y1="430" x2="625" y2="390" class="s-wire-hand" marker-end="url(#ah)"/>

  <!-- chooser -> legs -->
  <line x1="710" y1="288" x2="748" y2="288" class="s-wire-strong" marker-end="url(#ah)"/>
  <text x="729" y="278" class="s-small" text-anchor="middle">turn</text>

  <!-- legs (learned) -->
  <rect x="750" y="150" width="140" height="280" rx="10" class="s-box-learned"/>
  <line x1="820" y1="188" x2="820" y2="392" class="s-body"/>
  <g class="s-leg">
    <line x1="820" y1="210" x2="776" y2="198"/><line x1="820" y1="210" x2="864" y2="198"/>
    <line x1="820" y1="290" x2="772" y2="290"/><line x1="820" y1="290" x2="868" y2="290"/>
    <line x1="820" y1="370" x2="776" y2="382"/><line x1="820" y1="370" x2="864" y2="382"/>
  </g>
  <g class="s-couple">
    <line x1="776" y1="206" x2="772" y2="282"/><line x1="772" y1="298" x2="776" y2="374"/>
    <line x1="864" y1="206" x2="868" y2="282"/><line x1="868" y1="298" x2="864" y2="374"/>
    <line x1="784" y1="198" x2="856" y2="198"/><line x1="780" y1="290" x2="860" y2="290"/><line x1="784" y1="382" x2="856" y2="382"/>
  </g>
  <g class="s-foot">
    <circle cx="776" cy="198" r="7"/><circle cx="864" cy="198" r="7"/><circle cx="772" cy="290" r="7"/><circle cx="868" cy="290" r="7"/><circle cx="776" cy="382" r="7"/><circle cx="864" cy="382" r="7"/>
  </g>
  <text x="820" y="170" class="s-small" text-anchor="middle">the same rule in every leg</text>
  <text x="820" y="414" class="s-small" text-anchor="middle">coupled to neighbours</text>
  <!-- feet back to the senses: the feet are also a sense -->
  <path d="M820,430 C820,560 85,560 85,452" fill="none" class="s-wire-faint" marker-end="url(#ah)"/>
  <text x="452" y="532" class="s-small s-mute" text-anchor="middle">the feet are also ears: they feel thumps through the ground</text>

  <!-- legend -->
  <g transform="translate(20,572)">
    <rect x="0" y="-11" width="26" height="14" rx="3" class="s-box-learned"/><text x="34" y="0" class="s-small">learned (trained, then frozen)</text>
    <rect x="230" y="-11" width="26" height="14" rx="3" class="s-box-hand"/><text x="264" y="0" class="s-small">built by hand</text>
    <rect x="370" y="-11" width="26" height="14" rx="3" class="s-box-sense"/><text x="404" y="0" class="s-small">sense</text>
    <rect x="470" y="-11" width="26" height="14" rx="3" class="s-half"/><text x="504" y="0" class="s-small">one half of a mirror pair (the line between = the link)</text>
  </g>
</svg>
</div>
<p class="small mute">@@AG:fields:p-5@@</p>
</section>

<nav class="toc" aria-label="Chapters">
<strong>Chapters</strong>
<ol>
  <li><a href="#map">The nervous system at a glance</a></li>
  <li><a href="#rule">One rule, every place</a></li>
  <li><a href="#legs">One rule per leg</a></li>
  <li><a href="#chain">Snake and worm from one rule</a></li>
  <li><a href="#transplant">A brain trained on a dot walks on legs</a></li>
  <li><a href="#school">The skill school</a></li>
  <li><a href="#halves">Two halves, crossed wires</a></li>
  <li><a href="#memory">Memory that grows in a school</a></li>
  <li><a href="#home">The way home</a></li>
  <li><a href="#busy">A busy world</a></li>
  <li><a href="#hub">The hub: a learned chooser</a></li>
  <li><a href="#ribbon">A volume with no ends</a></li>
  <li><a href="#failed">What did not work</a></li>
  <li><a href="#how">How it is built</a></li>
  <li><a href="#crossing">Why keep the middle?</a></li>
</ol>
</nav>

<section class="ch" id="rule">
<p class="num">@@AG:fields:p-6@@</p>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-7@@</p>
<p>@@AG:fields:p-8@@ <b>a small rule repeated across space beats a big network that has to learn the same thing many times over.</b></p>
<div class="honest"><b>Traps exist.</b> HighLife (Life plus "a dead cell with 6 neighbours is born") made every network learn plain Life and stay there. The only thing that escaped was a network first trained on a general sub-skill, counting neighbours, with a new read-out on top.</div>
</section>

<section class="ch" id="legs">
<p class="num">@@AG:fields:p-9@@</p>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-10@@ <b>26 numbers</b>: a phase oscillator coupled to the leg opposite, the leg in front and the leg behind. Nothing says which gait to use. The rule was trained by evolution on 6 legs, then put unchanged on other bodies.</p>
<div class="pair">
<figure><img src="../media/crawl_leg_6_2_mix_L6.gif" alt="Six-legged crawler walking with an alternating gait" loading="lazy"><figcaption>@@AG:fields:figcaption@@</figcaption></figure>
<figure><img src="../media/crawl_leg_6_2_mix_L12_dead3.gif" alt="Twelve-legged crawler walking with one leg removed" loading="lazy"><figcaption>@@AG:fields:figcaption-2@@</figcaption></figure>
</div>
<ul class="facts">
<li>Two gaits emerge, and the seed decides which one: <b>alternating</b> (about 30 m in 6 s; 4 of 6 runs) or <b>all legs together</b> (about 17 m; 2 of 6).</li>
<li><b>Bigger bodies are easier.</b> From scratch, 12, 16 and 24 legs all reach 35.0–35.6 m (9 of 9 runs), and the "together" trap that catches 6 legs caught none of the 12 runs on 8 or more legs (32.6–35.6 m). Big bodies find a different gait: each foot is down only about 30% of the time, stepping faster, with a wave running along each side.</li>
<li>Train small, deploy large: the 6-leg rule runs unchanged on 8–24 legs, about 11% short of a rule trained there. About 10 generations of fine-tuning close the gap.</li>
</ul>
<figure><img src="../media/scale_leg.png" alt="Learning curves of the leg rule for bodies of 4 to 24 legs" loading="lazy"><figcaption>@@AG:fields:figcaption-3@@</figcaption></figure>
<div class="honest"><b>Did not happen:</b> a rule that switches gait by itself when the body changes. Training on mixed bodies left every run committed to one gait (0 of 3), and giving each leg its neighbours' grip as a sense didn't change that. A variant whose links depend on the body's shape changed pattern in 1 of 3 seeds, too few to count as working.</div>
</section>

<section class="ch" id="chain">
<p class="num">@@AG:fields:p-11@@</p>
<h2>@@AG:fields:h2-4@@</h2>
<p>@@AG:fields:p-12@@ <b>20-number</b> segment rule. In a bendy body it should slither; in a stretchy body it should crawl like an earthworm.</p>
<div class="pair">
<figure><img src="../media/chain_seg_mix_12_2_snake_N24.gif" alt="A 24-link snake undulating" loading="lazy"><figcaption>@@AG:fields:figcaption-4@@</figcaption></figure>
<figure><img src="../media/chain_seg_mix_12_2_worm_N12.gif" alt="A 12-link worm crawling with a contraction wave" loading="lazy"><figcaption>@@AG:fields:figcaption-5@@</figcaption></figure>
</div>
<ul class="facts">
<li>In <b>2 of 3</b> seeds trained on both bodies, the same rule slithers as a snake (about 3 body lengths in 6 s) and crawls as a worm (about 2.9). Underneath, it's the same head-to-tail wave of phases.</li>
<li>The worm is learned every time (6 of 6). The snake is hard to find: 1 of 3 seeds trained on the snake alone.</li>
<li>As a worm trained at each length from 6 to 48 links (3 seeds each), the rule always lands on about <b>0.6 to 1 wave along the body</b>. A rule moved to a new length keeps its old wave spacing, and fine-tuning fixes exactly that one property in about 10 generations.</li>
</ul>
</section>

<section class="ch" id="transplant">
<p class="num">@@AG:fields:p-13@@</p>
<h2>@@AG:fields:h2-5@@</h2>
<p>@@AG:fields:p-14@@ <b>dot</b> that only imitates how the legged body turns and speeds up, and then put on real legs <b>unchanged</b>.</p>
<figure><img src="../media/brain_2_on_legs1_L6_s300008.gif" alt="A six-legged crawler steering around obstacles towards a target" loading="lazy"><figcaption>@@AG:fields:figcaption-6@@</figcaption></figure>
<ul class="facts">
<li>The transplant works for <b>9 of 9</b> brain and leg-set pairs, with no retraining: time spent touching obstacles is 0.6–3.2% on legs it never saw, against 15–16% with its antennae switched off.</li>
<li>It also works on 8 and 12 legs.</li>
<li>Later, a lobe trained to face a goal by spinning on the spot learned to drive legs that can turn in place (3 of 3).</li>
</ul>
<figure><img src="../media/show_face_and_go_2_s3.gif" alt="Crawler spinning on the spot to face a goal behind it, then walking" loading="lazy"><figcaption>@@AG:fields:figcaption-7@@</figcaption></figure>
</section>

<section class="ch" id="school">
<p class="num">@@AG:fields:p-15@@</p>
<h2>@@AG:fields:h2-6@@</h2>
<p>@@AG:fields:p-16@@ <b>isolate</b> one skill in its own little world, where it is the only way to score; <b>grade</b> the difficulty (for example, things first appear in front, then all around); then <b>transplant</b> the result. Each skill brain has 152 numbers and 22 senses (eyes, antennae, scent, touch, ears, warmth, gravity) and gives a turn and a claw grip.</p>
<ul class="facts">
<li><b>10 of 11 skills</b> learned in all 3 seeds: seek, avoid, flee, orbit, wall-hug, scent trail, hearing, warmth, climb, contour. Bump-without-antennae: 0 of 3.</li>
<li>All of them transplant to legs. A 30-generation fine-tune on legs makes the steering calmer.</li>
<li>Put together in one creature with a hand-written switch (spider close → run; something in front → dodge; cold → warmth; …), <b>the skills compose</b>. Showing each skill only its own senses turned out to be essential, and blending all skills at once interferes.</li>
</ul>
<figure><img src="../media/creature_b1_legs1_s300001_switch.gif" alt="A six-legged creature switching between foraging, dodging and fleeing" loading="lazy"><figcaption>@@AG:fields:figcaption-8@@</figcaption></figure>
<p>@@AG:fields:p-17@@</p>
<figure><img src="../media/show_thump_b3_legs1_s7.gif" alt="Crawler walking towards a thumping source, with rings spreading through the ground" loading="lazy"><figcaption>@@AG:fields:figcaption-9@@</figcaption></figure>
</section>

<section class="ch" id="halves">
<p class="num">@@AG:fields:p-18@@</p>
<h2>@@AG:fields:h2-7@@</h2>
<p>@@AG:fields:p-19@@ <b>written down before running</b>: if connections can only excite, crossed wiring learns to <em>seek</em> and uncrossed wiring learns to <em>avoid</em>; if connections can also inhibit, both wirings learn both tasks.</p>
<table>
<thead><tr><th>task</th><th>excite-only, crossed</th><th>excite-only, uncrossed</th><th>free signs</th></tr></thead>
<tbody>
<tr><td>seek</td><td class="r"><b>22.3–23.1 m</b></td><td class="r">−8.9 (does nothing)</td><td>both learn it</td></tr>
<tr><td>avoid</td><td class="r">20.6 (does nothing)</td><td class="r"><b>24.6–24.7</b></td><td>both learn it</td></tr>
</tbody>
</table>
<p>@@AG:fields:p-20@@</p>
<h3>@@AG:fields:h3@@</h3>
<p>@@AG:fields:p-21@@ <b>only the link's existence matters</b>: a one-step delay, no delay, and an inhibit-only link all give the same gain. Left free, the link learned to be mostly inhibiting on the seek task by itself (3 of 3).</p>
<figure><img src="../media/link.png" alt="Bar chart: seek and avoid scores with no link and three kinds of link" loading="lazy"><figcaption>@@AG:fields:figcaption-10@@</figcaption></figure>
<div class="honest"><b>The catch of symmetry:</b> a mirror-symmetric brain with no memory can't choose a side, so at a wall met head-on it presses against it. With the link it gets round, on either side equally, but only in 30–43% of worlds (3 of 3 seeds better than without).</div>
</section>

<section class="ch" id="memory">
<p class="num">@@AG:fields:p-22@@</p>
<h2>@@AG:fields:h2-8@@</h2>
<p>@@AG:fields:p-23@@</p>
<ul class="facts">
<li><b>Hold:</b> which side flashed, after a long silence.</li>
<li><b>Latest wins:</b> report the last of several flashes.</li>
<li><b>Which side is good today:</b> learn from the first try, then reuse it.</li>
</ul>
<p>@@AG:fields:p-24@@ <b>27 of 27</b> lobes (3 schools × 3 kinds of lobe × 3 seeds) scored 99–100%, still right after silences 8 times longer than any they trained on. Lobes with their memory disabled scored 49–52%. One of the three kinds is a <b>ring</b> of 24 units sharing one 5-weight neighbour rule.</p>
<figure><img src="../media/memory_rings.png" alt="Nine rings showing which stretches of units are essential to memory" loading="lazy"><figcaption>@@AG:fields:figcaption-11@@</figcaption></figure>
<p><b>The transplant:</b> frozen school lobes, wired into the wall world by hand, took the short side on <b>99–100%</b> of trips after the first, in 9 of 9 lobes, with nothing retrained. Wiping the memory before each trip dropped them back to always picking the same side (the same as no memory).</p>
<div class="honest"><b>Built by hand here:</b> the plumbing, meaning when the lobe is asked, how its answer steers, and what counts as a quick trip. <b>Not built by hand:</b> how the lobe holds and updates the fact.</div>
</section>

<section class="ch" id="home">
<p class="num">@@AG:fields:p-25@@</p>
<h2>@@AG:fields:h2-9@@</h2>
<p>@@AG:fields:p-26@@</p>
<figure><img src="../media/way_home.png" alt="Error pointing home against walk length for three kinds of lobe" loading="lazy"><figcaption>@@AG:fields:figcaption-12@@</figcaption></figure>
<ul class="facts">
<li>Twice the units (48), or no noise on the units, lifts the walks the lobes can earn from 11–17 s to 25–30 s (3 of 3 each). With both, all 3 lobes earned 60 s walks.</li>
<li>The best lobe is 10° off after 1 minute, 18° after 2 and 31° after 4. The other two are 12–21° off after 1 minute.</li>
<li>All of them drift: doubling the walk roughly doubles the error. Real insects drift too, but no lobe found a drift-free way to keep count.</li>
</ul>
</section>

<section class="ch" id="busy">
<p class="num">@@AG:fields:p-27@@</p>
<h2>@@AG:fields:h2-10@@</h2>
<p>@@AG:fields:p-28@@</p>
<figure><img src="../media/show_busy_listen_s200000_L2.gif" alt="Two panels: a creature walking to its chirping mate in a quiet world, and being lured to another chirper in a busy one" loading="lazy"><figcaption>@@AG:fields:figcaption-13@@</figcaption></figure>
<table>
<thead><tr><th>skill, untrained for clutter</th><th class="r">quiet</th><th class="r">level 1</th><th class="r">level 2</th><th class="r">level 4</th></tr></thead>
<tbody>
<tr><td>hearing</td><td class="r">21.6</td><td class="r">10.0</td><td class="r">1.6</td><td class="r">−0.4</td></tr>
<tr><td>orbit</td><td class="r">16.5</td><td class="r">8.3</td><td class="r">5.5</td><td class="r">1.7</td></tr>
<tr><td>warmth</td><td class="r">11.7</td><td class="r">7.7</td><td class="r">3.4</td><td class="r">2.6</td></tr>
<tr><td>seek</td><td class="r">26.2</td><td class="r">23.2</td><td class="r">20.1</td><td class="r">20.4</td></tr>
<tr><td>avoid</td><td class="r">27.4</td><td class="r">26.2</td><td class="r">25.4</td><td class="r">25.7</td></tr>
<tr><td>scent trail</td><td class="r">24.9</td><td class="r">24.5</td><td class="r">24.5</td><td class="r">23.1</td></tr>
</tbody>
</table>
<p class="small mute">@@AG:fields:p-29@@</p>
</section>

<section class="ch" id="hub">
<p class="num">@@AG:fields:p-30@@</p>
<h2>@@AG:fields:h2-11@@</h2>
<p>@@AG:fields:p-31@@</p>
<div class="pair">
<figure><img src="../media/hub.png" alt="Scores of hubs against the hand switch and other controls" loading="lazy"><figcaption>@@AG:fields:figcaption-14@@</figcaption></figure>
<figure><img src="../media/hub_lesion.png" alt="Lesion maps of three hubs" loading="lazy"><figcaption>@@AG:fields:figcaption-15@@</figcaption></figure>
</div>
<p>@@AG:fields:p-32@@ <b>three skills (seek, flee, avoid) under the hand switch scored best of all.</b></p>
</section>

<section class="ch" id="ribbon">
<p class="num">@@AG:fields:p-33@@</p>
<h2>@@AG:fields:h2-12@@</h2>
<p>@@AG:fields:p-34@@ <b>no wiring at all</b>. Each neuron is a point inside a solid cylinder. The strength between two points depends only on how far apart they are, through one curve shared by the whole volume, and training moves the points. The cylinder is cut into slices, each holding the same 16 points, so it can be made any length. In the looping version the axis closes on itself, like an endless ribbon, so nothing has an end. The control is the same cloud with open ends.</p>
<p>@@AG:fields:p-35@@ <b>addition with the carry wrapping round</b>: the carry out of the top bit is fed back into the bottom bit (one's-complement addition). On a loop that wrap is just the next neighbour. On an open cylinder it has to travel back down the whole length.</p>
<figure><img src="../media/ribbon_modadd.png" alt="Exact sums against number of bits for looping cylinder, bent torus and open cylinder" loading="lazy"><figcaption>@@AG:fields:figcaption-16@@</figcaption></figure>
<ul class="facts">
<li><b>The looping cylinder</b> learns it in 6 of 6 runs. With a second curve that also depends on direction along the axis, it stays <b>100% exact at 128 bits</b> (3 of 3). With distance alone it keeps 76–98%.</li>
<li><b>The same cloud with open ends never learns it</b>: about 40% exact at every length, in 6 of 6 runs.</li>
<li><b>A bent torus</b> (the same slices curved round a ring) learns 8 bits in 6 of 6 runs, but in 5 of them it falls to 0 by 32–64 bits. A short ring is strongly bent, and lengthening it straightens it, which changes every distance the rule relied on.</li>
</ul>
<p>@@AG:fields:p-36@@</p>
<div class="honest"><b>Where the loop does not help:</b> continuing smooth patterns (three overlaid waves) along the part of the ribbon that was not shown. With one number per point, the best run keeps about half the pattern even at the trained length. With four numbers per point it keeps 0.61–0.95 there and 0.60–0.81 at double length (with the axis curve), but nothing at 4× or 8×, looping or not (36 runs). Two spirals of opposite handedness keep almost nothing side by side (18 runs), and 0.19–0.40 when joined end to end into one closed path, with no gain from closing it (12 runs). The loop helped where the task itself wraps round, not where the task starts somewhere and runs away from it.</div>
</section>

<section class="ch" id="failed">
<p class="num">@@AG:fields:p-37@@</p>
<h2>@@AG:fields:h2-13@@</h2>
<ul class="facts">
<li><b>Map lobes by evolution</b> (6 runs) found a fixed habit, not a map. Part of the reason came out later: the navigator they sat on could only go round walls on one side.</li>
<li><b>Bump without antennae:</b> 0 of 3. <b>Walking backwards:</b> 1 of 3. <b>A learned chooser, first version:</b> collapsed to one skill (0 of 3).</li>
<li><b>Feet listening without the hand-built lag organ:</b> 0 of 9.</li>
<li><b>A gait that adapts to the body by itself:</b> 0 of 3 with mixed-body training; 1 of 3 with body-shape-dependent links.</li>
<li><b>A spine shared between up and down traffic:</b> 0 of 9 runs learned to use it, whatever the encoder. In a quiet world a spine with separate up and down lines does learn (2 of 3 seeds, with the hand-built lag organ), so having to share the lines really is the obstacle. Learned foot encoders failed even with separate lines (0 of 6). An extra 24 runs on this site's main line failed because I set the rain too heavy for any encoder: a hand-written stop-and-listen policy gains 13 m in quiet and nothing at that rain level.</li>
<li><b>The hub</b> (above): it can do the job, but not better than the hand rule.</li>
</ul>
</section>

<section class="ch" id="how">
<p class="num">@@AG:fields:p-38@@</p>
<h2>@@AG:fields:h2-14@@</h2>
<p>@@AG:fields:p-39@@</p>
<pre><code># one generation of evolution (from walk/hub.py)
eps  = rng.standard_normal((pop // 2, n))
cand = np.concatenate([theta + sigma * eps, theta - sigma * eps])
F    = np.array([score(th) for th in cand])
rk   = np.empty(pop); rk[np.argsort(F)] = np.arange(pop); rk = rk / (pop - 1) - 0.5
g    = (rk[:pop // 2] - rk[pop // 2:]) @ eps / (pop * sigma)
theta = theta + lr * adam(g)</code></pre>
<p>@@AG:fields:p-40@@</p>
<pre><code># one step of a ring volume (from walk/hub.py)
hp = np.concatenate([h[-2:], h, h[:2]])            # the ring wraps round
r  = k[0]*hp[:-4] + k[1]*hp[1:-3] + k[2]*hp[2:-2] + k[3]*hp[3:-1] + k[4]*hp[4:]
h  = h + sigmoid(leak) * (np.tanh(W @ x + b + r) - h)</code></pre>
<p>@@AG:fields:p-41@@</p>
<pre><code># from walk/crosswire.py
(dl, hl), (dr, hr) = half(theta, x[LEFT], pos, st[1]), half(theta, x[RIGHT], pos, st[0])
if wire == 'cross': dl, dr = dr, dl
turn = np.clip(dr - dl, -1, 1)</code></pre>
<p>@@AG:fields:p-42@@ <a href="https://github.com/trbremm/creepy-crawlers">github.com/trbremm/creepy-crawlers</a>. Start with <code>LOG.md</code> (today; earlier days in <code>log/</code>); the walking work is in <code>walk/</code>.</p>
</section>

<section class="ch" id="crossing">
<p class="num">@@AG:fields:p-43@@</p>
<h2>@@AG:fields:h2-15@@</h2>
<p>@@AG:fields:p-44@@ <a href="#halves">first crossed wires</a> experiment, we changed which legs each half of a crawler drove and watched where it went. A smaller puzzle came later. If two paths always take us to the same place, can we throw one away?</p>
<p>@@AG:fields:p-45@@</p>
<p>@@AG:fields:p-46@@</p>
<div class="honest"><b>Try to fool the test.</b> In <a href="../volume/relations.html">The hidden crossing</a>, choose <b>Flip</b> instead. Both paths switch sides. Does that mean a flip can never tell two matching paths apart?</div>
<p>@@AG:fields:p-47@@ <b>Zero first</b> and <b>Zero last</b>. Left alone, both paths always finish at zero. Flip after the signal reaches zero and it escapes to one. Flip before it gets there and the last join wipes out the change.</p>
<p>@@AG:fields:p-48@@ <b>Where will we want to touch it later?</b> The toy draws the short answer below the full path and keeps the joins in the saved tree. The <a href="../journal/#crossing">count for all 120 pairs</a> comes from checking both inputs by hand-coded rules. No training was involved.</p>
</section>

<footer>
<p>@@AG:fields:p-49@@</p>
<p>@@AG:fields:p-50@@</p>
</footer>
</div>
</body>
</html>
