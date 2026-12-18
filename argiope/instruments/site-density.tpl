<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Why trained parts failed at half density, and the fix: even port rings and parts that are continuous fields, sampled afresh at any density.">
<link rel="stylesheet" href="../style/pyro.css">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#a4471c,#e0874f)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-bottom:8px}
p{margin:.5em 0;max-width:72ch}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:70ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:stretch}
.fig{position:relative;min-height:470px;background:var(--panel);border:1px solid var(--line);border-radius:10px}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center}
button,select{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
input[type=range]{accent-color:var(--ember);width:220px}
.readout{border-top:1px solid var(--line);padding-top:8px;font-size:16px}
.big{font-family:Alegreya,Georgia,serif;font-size:28px;line-height:1.1}
.note{font-size:14px;color:var(--dim)}
.scroll,pre{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
td.n,th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
li{margin:.3em 0;max-width:72ch}
#shelftab td{font-size:14px}#shelftab td.n,#shelftab th.n{white-space:normal;text-align:left;font-size:13px;min-width:70px}#shelftab td:first-child{min-width:210px}#shelftab td:nth-child(2){min-width:110px}#shelftab tr.ok td:nth-child(2){background:rgba(110,130,70,.16)}#shelftab tr.mix td:nth-child(2){background:rgba(190,150,60,.18)}#shelftab tr.fail td:nth-child(2){background:rgba(170,70,40,.18)}#shelftab tr.mute{opacity:.72}.small{font-size:13px}.mute{opacity:.75}
li.fail::marker{content:'✗  '}li.mix::marker{content:'~  '}li.ok::marker{content:'✓  '}
@media(max-width:860px){.stage{grid-template-columns:minmax(0,1fr)}.fig{min-height:400px}}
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
  <div class="stage">
    <div class="fig"><canvas id="cv" aria-label="Two arrow adders, each drawn as three rings of points (arrow a, the part, arrow b), with their output arrow against the true sum"></canvas></div>
    <div class="side">
      <div><b>Steer the sum</b>
        <p class="note">@@AG:fields:p-2@@</p>
        <div class="row"><input type="range" min="-180" max="180" value="@@AG:initial:aim@@" aria-label="Direction of both arrows" id="aim"><output id="angle" for="aim">Free</output></div>
        <div class="row"><button id="reverse">@@AG:fields:button@@</button><button id="release">@@AG:fields:button-2@@</button></div>
      </div>
      <div><b>Density</b> <span id="mlab" class="big">½×</span><br>
        <input id="dens" type="range" min="0" max="6" step="1" value="@@AG:initial:dens@@" aria-label="point density"><br>
        <span class="note">¼× · ½× · ¾× · 1× · 1½× · 2× · 3× (16 points per ring = 1×)</span></div>
      <div class="row"><label>@@AG:fields:label@@ <select id="seed"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option></select></label>
        <button id="resample">@@AG:fields:button-3@@</button><button id="pause">@@AG:fields:button-4@@</button></div>
      <div class="readout">
        <div>Shelf · error <span id="e0" class="big">–</span> · dent <b id="dent0">0%</b></div>
        <div>Field · error <span id="e1" class="big">–</span> · dent <b id="dent1">0%</b></div>
        <p class="note">@@AG:fields:p-3@@</p>
        <p class="note">@@AG:fields:p-4@@ <code>sum_avg_s*</code>, field <code>fsum_L1H3_s*</code>. Faint circles on the shelf ring are
        neurons the thinning deleted. Frozen replay against Python on load: <span id="replay">…</span></p>
        <p class="note">@@AG:fields:p-5@@ <a href="../memory/">memory rings</a>.</p>
      </div>
    </div>
  </div>
 </div>
</section>

<section class="band"><div class="wrap" style="max-width:900px">
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-6@@<code>library/lowdens.py</code>), four kinds of part, 3 seeds and 3 clouds each (log 2026-12-09 10:39). Mean error (lower is better):</p>
<div class="scroll"><table>
<tr><th>cloud</th><th class="n">relay</th><th class="n">wave</th><th class="n">adder</th><th class="n">seek</th></tr>
<tr><td>1× (jittered)</td><td class="n">.167</td><td class="n">.151</td><td class="n">.058</td><td class="n">.152</td></tr>
<tr><td>2× / 3× (copies)</td><td class="n">.174 / .185</td><td class="n">.127 / .128</td><td class="n">.060 / .065</td><td class="n">.135 / .132</td></tr>
<tr><td><b>½× (random 8 of 16)</b></td><td class="n">.218</td><td class="n">.225</td><td class="n">.193</td><td class="n">.256</td></tr>
<tr><td>½× field rings only</td><td class="n">.168</td><td class="n">.146</td><td class="n">.158</td><td class="n">.222</td></tr>
<tr><td>½× field rings, at EVEN angles</td><td class="n">.165</td><td class="n">.150</td><td class="n">.067</td><td class="n">.155</td></tr>
<tr><td>8 neurons ×2 (1× density, half the neurons)</td><td class="n">.246</td><td class="n">.197</td><td class="n">.111</td><td class="n">.187</td></tr>
<tr><td>8 neurons ×6 (3× density, half the neurons)</td><td class="n">.301</td><td class="n">.218</td><td class="n">.111</td><td class="n">.172</td></tr>
</table></div>
<ol>
<li><b>Port aliasing.</b> A port ring with 8 points at random places writes and reads an arrow through an uneven ring, so the arrow comes out tilted
and scaled by where the gaps fall. The same 8 points at even angles cost nothing. Cells (adder, seek) lose half their accuracy here; chains don't.</li>
<li><b>Lost neurons.</b> Each of a part's 16 points has its own learned place and drive. Keeping 8 of them fails even at full density
(8 neurons ×2) and gets no better at 3×. It isn't "too few points to average"; it's missing neurons. Copies work because nothing is lost.</li>
</ol>
<p>@@AG:fields:p-7@@</p>
</div></section>

<section class="band"><div class="wrap" style="max-width:900px">
<h2>@@AG:fields:h2-2@@</h2>
<p><b>1. A port ring is even at any density.</b> A field slice at density m holds round(16m) points at even angles. This is now the default in
<code>library/density.py</code> and <code>library/calib.py</code>. It needs no retraining: the shelf seek cell at ½× goes from .256 to .14–.19.</p>
<p><b>2. A part is a field.</b> In a <code>FieldPart</code> (<code>library/fieldpart.py</code>), a point's place (r, z) and drive are smooth
functions of its angle (3 harmonics), so the part has no fixed neurons. Every cloud samples it afresh at even angles, and thinning just samples the
same field more coarsely. A school (<code>FIELD=1</code> in <code>library/school.py</code>) trains any shelf job this way at mixed density.</p>
<p>@@AG:fields:p-8@@</p>
<div class="scroll"><table id="restab">
<tr><th>part (3 seeds)</th><th class="n">¼×</th><th class="n">½×</th><th class="n">¾×</th><th class="n">1×</th><th class="n">2×</th><th class="n">3×</th></tr>
<tr><td>adder, shelf (error)</td><td class="n">.22–.32</td><td class="n">.10–.15</td><td class="n">.07–.10</td><td class="n">.05–.08</td><td class="n">.05–.06</td><td class="n">.05–.06</td></tr>
<tr><td>adder, 16 free points in the same school (control)</td><td class="n">.24–.38</td><td class="n">.09–.13</td><td class="n">.06–.10</td><td class="n">.04–.06</td><td class="n">.04–.05</td><td class="n">.04–.05</td></tr>
<tr><td><b>adder, field part</b></td><td class="n">.26–.31</td><td class="n"><b>.05–.08</b></td><td class="n">.03–.04</td><td class="n">.03–.04</td><td class="n">.03–.04</td><td class="n">.03</td></tr>
<tr><td>wave body, shelf (slices followed, 12)</td><td class="n">25–33%</td><td class="n">50–56%</td><td class="n">61–100%</td><td class="n">94–100%</td><td class="n">100%</td><td class="n">100%</td></tr>
<tr><td><b>wave body, field part</b></td><td class="n">6%</td><td class="n"><b>94–100%</b></td><td class="n">100%</td><td class="n">100%</td><td class="n">100%</td><td class="n">100%</td></tr>
<tr><td>relay, shelf (slices followed, 12)</td><td class="n">19–53%</td><td class="n">61–83%</td><td class="n">67–92%</td><td class="n">72–100%</td><td class="n">92–100%</td><td class="n">92–100%</td></tr>
<tr><td>relay, field part (4 seeds)</td><td class="n">6–31%</td><td class="n">42–100%</td><td class="n">64–100%</td><td class="n">83–100%</td><td class="n">83–100%</td><td class="n">83–100%</td></tr>
<tr><td>seek, shelf (error)</td><td class="n">.22–.36</td><td class="n">.14–.19</td><td class="n">.18–.19</td><td class="n">.14–.15</td><td class="n">.13–.14</td><td class="n">.12–.14</td></tr>
<tr><td>seek, field part</td><td class="n">.36–.70</td><td class="n">.20–.21</td><td class="n">.17–.22</td><td class="n">.18–.20</td><td class="n">.16–.20</td><td class="n">.18</td></tr>
</table></div>
<h3>@@AG:fields:h3@@</h3>
<ul>
<li class="ok">The adder (3/3 seeds) and the wave body (3/3) as field parts hold at ½× with no loss at 1×–3×. They also beat the shelf part at every density from ½× up.</li>
<li class="ok">The control with 16 free points in the same school is between the two, so the field form itself matters, not only the school.</li>
<li class="mix">Relay: 3 of 4 seeds (s1, s3, s4) beat the shelf at ½×; seed 2 learned badly at every density. (Seed 4 at &frac12;&times;: 86% of 12 slices, 76% of 24.)</li>
<li class="fail">Seek: the field form is <i>less</i> precise (.18–.20 at 1× against .14). Its fix is the even port ring alone (½× .26 → .14–.19). Two sheets or 6,000 steps didn't help.</li>
<li class="fail">¼× (4 points per ring) fails for every part. Schooling with ¼× in the mix lifts the wave to 58% at ¼× but costs it elsewhere, and 1 harmonic is no better than 3, so this isn't the simple Nyquist limit I predicted.</li>
</ul>
<h3>@@AG:fields:h3-2@@</h3>
<p>@@AG:fields:p-9@@ &times; @@AG:fields:p-10@@</p>
<div class="scroll"><table>
<tr><th>adders</th><th class="n">&frac12;&times;</th><th class="n">1&times;</th></tr>
<tr><td>shelf, old random port rings</td><td class="n">8.5&ndash;12.8 (4 crashes)</td><td class="n">22.8&ndash;25.8</td></tr>
<tr><td>shelf, even port rings</td><td class="n">15.2&ndash;23.8 (3 crashes)</td><td class="n">22.8&ndash;25.8</td></tr>
<tr><td><b>field adders</b></td><td class="n"><b>21.5&ndash;24.0</b> (0 crashes)</td><td class="n">23.2&ndash;24.2</td></tr>
</table></div>
<p>@@AG:fields:p-11@@&times; @@AG:fields:p-12@@ &frac12;&times; @@AG:fields:p-13@@</p>
<h3 id="bug">@@AG:fields:h3-3@@</h3>
<p>@@AG:fields:p-14@@&times; @@AG:fields:p-15@@<code>library/bug_density.py</code>):</p>
<div class="scroll"><table>
<tr><th>module off 1&times; (A / C / B)</th><th class="n">&frac12;&times;</th><th class="n">2&times;</th><th class="n">3&times;</th></tr>
<tr><td>none (exact 1&times;)</td><td class="n" colspan="3">13.3 / 11.9 / 8.6</td></tr>
<tr class="fail"><td>clock ring (wave invert)</td><td class="n">4.6 / 5.9 / 2.0</td><td class="n">0.2 / 0.0 / 0.0</td><td class="n">0.2 / 0.9 / 0.0</td></tr>
<tr class="fail"><td>legs</td><td class="n">1.4 / 0.3 / 0.7</td><td class="n">4.8 / 3.4 / 2.8</td><td class="n">5.7 / 2.2 / 3.5</td></tr>
<tr class="mix"><td>wave chain</td><td class="n">6.9 / 4.8 / 4.3</td><td class="n">12.4 / 11.7 / 8.4</td><td class="n">12.8 / 12.1 / 8.7</td></tr>
<tr class="mix"><td>twist (angle)</td><td class="n">8.6 / 8.3 / 7.0</td><td class="n">13.5 / 10.1 / 8.7</td><td class="n">13.6 / 10.6 / 8.3</td></tr>
<tr class="mix"><td>cord (relay)</td><td class="n">11.1 / 8.9 / 7.5</td><td class="n">10.2 / 10.3 / 5.8</td><td class="n">9.8 / 8.5 / 4.5</td></tr>
<tr class="ok"><td>seek</td><td class="n">9.8 / 10.1 / 8.9</td><td class="n">11.2 / 9.8 / 9.1</td><td class="n">11.2 / 10.5 / 9.1</td></tr>
</table></div>
<p>@@AG:fields:p-16@@&times; @@AG:fields:p-17@@&ndash;@@AG:fields:p-18@@&times; @@AG:fields:p-19@@&times; @@AG:fields:p-20@@</p>
<ul>
<li class="fail">The <b>clock</b> was the surprise. Its wave-invert part passes its chain test at 2&times;, but closed on itself as a ring it falls into a
period 2&ndash;5 chatter at 2&times; and 3&times; in 20 of 20 clouds (design period 16). The field wave invert keeps period 16&ndash;17 from &frac12;&times; to 3&times;
(19 of 20 clouds for seeds 2 and 3), and the bug then eats 8.4&ndash;11.2 (A, C) at every density, but only 9.5 / 9.2 / 6.0 at exact 1&times;. Not swapped yet.</li>
<li class="mix">The <b>legs</b> (13 December): field leg schools failed their own bar alone, so I schooled them in generations, each one
starting from the last best leg with more &frac12;&times; in its density mix. On new worlds the fourth-generation leg (<code>leg_field_half2_s3</code>, a lead)
eats 11.6 / 12.4 / 8.8 at 1&times; (shelf legs 13.3 / 11.3 / 9.4) and 6.5&ndash;11.3 at 2&times;&ndash;3&times;, where the shelf legs eat 2.9&ndash;6.6.
&frac12;&times; rose from 0&ndash;0.9 to 3.5&ndash;5.9, still about half of 1&times;. It holds 1&times;&ndash;3&times;; it does not hold &frac12;&times;.</li>
<li class="mix" id="why-half"><b>Why the leg fails below 1&times;</b> (13 December). A link between two points is a sum of bumps in their distance, and the narrowest
bump is 0.3 wide. On a ring of 16 points the points sit 0.24 apart, inside that bump; on a ring of 8 they sit 0.47 apart, outside it. So below 1&times; each
link is read at a place where the curve changes faster than the points are spaced, and every placement of the points is a slightly different leg: turning only
the ring moves the bug's food from 4 to 14 (retrofit trace), while at 1&times; every turn gives 11&ndash;12. The test: keep the same 8 points per ring, but let each
point stand for its arc (a link is summed over the arc instead of read at one spot). Two of three leg checkpoints then eat at &frac12;&times; as much as at 1&times;
(10.4&ndash;11.6 against 5&ndash;6, 10 worlds each, two world sets for one of them). Removing jitter does not help (6.8 / 6.1). The neurons were enough; the links
between them were not the field's. Two limits: at &frac14;&times; (4 points) nothing helps, because a ring that small folds the state's finer pattern into
the arrow it reports; and arc links break a field relay that learned point links, so they explain the failure but are not yet a fix.</li>
<li class="mix" id="elastic"><b>Links that settle to the points they got</b> (13 December). A &frac12;&times; leg cloud replays recorded movements offline and
adjusts one loudness per point so that it answers like the same leg at 1&times; (no task, no teacher). In the bug it then eats 9.6 / 10.2 instead of 5.3 / 5.9
(1&times;: 11.6 / 11.0; 10 worlds). One loudness for the whole leg does nothing (5.3 / 6.4), and neither does setting each point's loudness from geometry
(5.7 / 6.0): the leg lost a per-point setting particular to its sample, not information. Schooling legs from scratch with arc links did not make them
placement-proof (one seed flat but low, one still fails &frac12;&times;).</li>
<li class="mix" id="sorting"><b>Sorting parts by how they fail</b> (13 December, 14 parts, one checkpoint each, 3 clouds). Two measures taken before any
result: how <i>linear</i> a part runs, and how <i>fine</i> its pattern is around a ring (how much an 8-point ring cannot carry). Fineness predicts which parts lose
at &frac12;&times; better than linearity. Then each sparse sample settled its own links offline to answer like itself at 1&times;: that brought back 10 of the 12
parts that lost. Wave-carrying chains needed one number or none, some parts one per point, the cells one per link; the two old summed 16-point parts
(seek, leg) came back with nothing. So the useful labels are fineness and how many settings a sample needs, not linear vs nonlinear. Two checks: settling towards the wrong answers
(shuffled) breaks every part, so it is not spare capacity; and for the leg and most cells, settling only <i>how the answer is read</i> from the 8 points does
as well (leg in the bug 9.2 / 9.6). Below 1&times; the thinned leg still works out its answer; it loses the ability to read it.</li>
<li class="ok" id="settled-bug"><b>A whole bug that settles</b> (13 December, 10 worlds per cell, bugs A / C). With every part resampled, the bug starves at
every density, even on a jittered 1&times; cloud (0&ndash;3 food; the exact bug eats 11.6 / 12.4). Now the bug first lives one remembered day at full density;
then, before each new day, every part's sample adjusts its links so that it answers those remembered inputs like its own full-density self. Settled, it eats
9.0 / 9.3 at &frac12;&times;, 11.3 / 10.7 at jittered 1&times;, 8.6 / 9.7 at 2&times; and 9.0 / 10.8 at 3&times;. No part was re-schooled. Settled bugs also wander
much farther for their food, which is not explained yet.</li>
<li class="mix"><b>Why the leg fails at &frac12;&times;</b> (13 December, traced inside the bug): each &frac12;&times; cloud makes a <i>different</i> leg that stays the same all day.
Across 6 clouds &times; 6 worlds the cloud sets the food (cloud means 0 to 12.2), the world hardly does. Without any jitter, just turning where the 8 points sit on the ring
moves the food from 4 to 14 (at 1&times; every turn eats 11&ndash;12). Bad samples walk slower, turn less for the same steer, pull to one side, or lift their legs too little or too much.
One good turn eats 14.0 / 14.9 on fresh worlds (bugs A / C), more than at 1&times;. So &frac12;&times; is not beyond this leg: below 1&times; it stops behaving like its field
and starts behaving like its particular sample, and most samples are bad. <a href="https://github.com/trbremm/creepy-crawlers/blob/550ecb5cb28acad7a628f1be423c45f1d7ea7c06/log/2026-12-13/1038-why-the-field-leg-fails-at-half-density-inside.md">Log</a>.</li>
<li class="fail">The field <b>seek</b> loses in the body too (&frac12;&times; 10.4 / 8.8 / 5.9 against 9.8 / 10.1 / 8.9).</li>
<li class="mix"><b>Swapped into the toy (lead):</b> the field relay (cord) and the field angle (twist), baked at 1&times; for the browser. On 10 held-out worlds the
bugs eat the same at 1&times; (14.2 / 12.3 / 9.5 against 13.8 / 13.2 / 8.8), and with those modules at &frac12;&times;&ndash;3&times; they eat 12.5&ndash;15.4 / 12.3&ndash;13.0 / 9.3&ndash;9.6
where the old parts ate 9.2&ndash;11.2 / 5.0&ndash;10.0 / 3.6&ndash;4.6. The page replays Python to 10<sup>&minus;5</sup>.
This holds for the bug that turns with its legs (the toy's <i>Turn: legs</i>). In the default <i>Turn: bend</i> the legs hear no steer, so the cord
and the twist barely act there. A lead: it waits for a second agent's check in the verification pool.</li>
</ul>
</div></section>

<section class="band" id="shelf"><div class="wrap" style="max-width:1000px">
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-21@@ <b>Averaged 16-point parts hold 1×–3× but still fail ½×</b> (relay .58–.92 of 12 slices followed, number to angle .26–.29 error against .04 at 1×): thinning deletes some of their 16 distinct points, and even rings cannot bring them back. The known fix, a field part, worked again on every part I tried: number to angle, angle, wave invert, hold and override (3 seeds each) now hold ½× on unseen clouds. Most of the BOLT, pillbug and tree-router schools from 10 to 12 December did sweep density; their results just never reached the datasheets. Four parts were never run off their built density (the BOLT helical ear, the BOLT shared-light predictor, the tentacle twist and the old vision steer cell), the BOLT motor volume fails off 1× (34/54 at ½×, 38/54 at 2× against 53/54), and a few learned parts are fixed graphs or scalar fits where density has no meaning.</p>
<!-- status:begin (generated by python library/density_status.py --site) -->
<div class="scroll"><table id="shelftab">
<tr><th>part</th><th>verdict</th><th class="n">½×</th><th class="n">1×</th><th class="n">2×</th><th class="n">3×</th><th>seeds / note</th></tr>
<tr class="ok"><td>Body wave, field part <span class="mute small">(5 ready of 5)</span></td><td>holds ½×–3×</td><td class="n">.94-1.00 (12 slices)</td><td class="n">1.00</td><td class="n">1.00</td><td class="n">1.00</td><td class="small">3 seeds x 3 clouds</td></tr>
<tr class="ok"><td>Wave invert, averaged (good seeds) <span class="mute small">(0 ready of 2)</span></td><td>holds ½×–3×</td><td class="n">.83-1.00 (avg_s3 1.00 in 3/3 clouds)</td><td class="n">1.00</td><td class="n">.83-1.00</td><td class="n">1.00</td><td class="small">2 parts x 3 fresh clouds</td></tr>
<tr class="ok"><td>Steer to angle, field part (12-12) <span class="mute small">(2 ready of 3)</span></td><td>holds ½×–3×</td><td class="n">.08-.16 gain RMSE (shelf averaged .06-.41)</td><td class="n">.07-.10</td><td class="n">.08-.10</td><td class="n">.07-.10</td><td class="small">3 seeds x 3 fresh clouds (s2, s3 meet the .10 bar at 1x)</td></tr>
<tr class="ok"><td>Number to angle, field part (12-12) <span class="mute small">(0 ready of 3)</span></td><td>holds ½×–3×</td><td class="n">.05-.09 cos RMSE (shelf nangle_avg3x_s2 .26-.29)</td><td class="n">.04-.06</td><td class="n">.04-.06</td><td class="n">.04-.06</td><td class="small">3 seeds x 3 fresh clouds</td></tr>
<tr class="ok"><td>Wave invert, field part (12-12) <span class="mute small">(3 ready of 3)</span></td><td>holds ½×–3×</td><td class="n">.67-1.00 slices followed (s2, s3 1.00 in 3/3 clouds)</td><td class="n">1.00</td><td class="n">1.00</td><td class="n">1.00</td><td class="small">3 seeds x 3 fresh clouds</td></tr>
<tr class="ok"><td>Relay, field part (12-09) <span class="mute small">(0 ready of 2)</span></td><td>holds ½×–3×</td><td class="n">.92-1.00 (12 slices); 24 slices .46-1.00</td><td class="n">1.00</td><td class="n">1.00</td><td class="n">1.00</td><td class="small">2 of 4 seeds x 3 fresh clouds</td></tr>
<tr class="ok"><td>Hold, field part (12-12) <span class="mute small">(3 ready of 3)</span></td><td>holds ½×–3×</td><td class="n">.089-.094 RMSE (shelf .27)</td><td class="n">.074-.098</td><td class="n">.075-.086</td><td class="n">.072-.083</td><td class="small">3 seeds x 2 unseen clouds per density</td></tr>
<tr class="ok"><td>Override, field part (12-12) <span class="mute small">(2 ready of 2)</span></td><td>holds ½×–3×</td><td class="n">.095-.102 RMSE (shelf .29)</td><td class="n">.084</td><td class="n">.085-.087</td><td class="n">.086-.087</td><td class="small">2 of 3 seeds x 2 unseen clouds per density</td></tr>
<tr class="ok"><td>Arrow adder, field part <span class="mute small">(2 ready of 2)</span></td><td>holds ½×–3×</td><td class="n">.05-.08</td><td class="n">.03-.04</td><td class="n">.03-.04</td><td class="n">.03-.04</td><td class="small">3 seeds x 3 clouds (s2 misses 0.5x by .004)</td></tr>
<tr class="ok"><td>Effort low-pass (field part) <span class="mute small">(2 ready of 2)</span></td><td>holds ½×–3×</td><td class="n">.032-.046</td><td class="n">.023-.027</td><td class="n">.022-.027</td><td class="n">.024-.026</td><td class="small">3 seeds (s2 misses 0.5x)</td></tr>
<tr class="ok"><td>Fin cell, field part (teacher stage) <span class="mute small">(3 ready of 3)</span></td><td>holds ½×–3×</td><td class="n">.039-.044</td><td class="n">.031-.047</td><td class="n">.031-.047</td><td class="n">.031-.047</td><td class="small">3 seeds</td></tr>
<tr class="ok"><td>Fin cell, field part (ES stage) <span class="mute small">(0 ready of 3)</span></td><td>holds ½×–3×</td><td class="n">4.28-4.45 m/s</td><td class="n">4.36-4.49</td><td class="n"></td><td class="n"></td><td class="small">3 seeds</td></tr>
<tr class="ok"><td>Leaky follower (FOLLOW) <span class="mute small">(1 ready of 1)</span></td><td>holds ½×–3×</td><td class="n">.085-.107 RMSE; board 15.1/14.7 food</td><td class="n">.069; board 17.6/16.3</td><td class="n">board 17.2/16.3</td><td class="n">board 15.9/15.9</td><td class="small">1 ready seed of 3</td></tr>
<tr class="ok"><td>Habituating touch ring <span class="mute small">(6 ready of 6)</span></td><td>holds ½×–3×</td><td class="n">in the pooled probe</td><td class="n">10th touch .16-.19 of first</td><td class="n">pooled</td><td class="n">pooled</td><td class="small">3 seeds, 24 runs per setting, N 12/16/24 x 0.5-3x pooled</td></tr>
<tr class="ok"><td>Habituation schooled by consequences <span class="mute small">(6 ready of 6)</span></td><td>holds ½×–3×</td><td class="n">cost within .01 of 1x (bitten more)</td><td class="n">home cost</td><td class="n"></td><td class="n">cost within .01 of 1x</td><td class="small">3 seeds per world</td></tr>
<tr class="ok"><td>reference: greater-than and equality <span class="mute small">(outside the shelf)</span></td><td>holds ½×–3×</td><td class="n">strict: clean 3468/3468, fine 1020/1020; chains 240/240</td><td class="n">same</td><td class="n">same</td><td class="n">same</td><td class="small">3 shelf adder seeds x 2 jittered clouds (sigma .05)</td></tr>
<tr class="ok"><td>BOLT light trust <span class="mute small">(outside the shelf)</span></td><td>holds ½×–3×</td><td class="n">96-97% vote agreement</td><td class="n">99-100%</td><td class="n">97-98%</td><td class="n">97-98%</td><td class="small">3 seeds (41-43)</td></tr>
<tr class="ok"><td>Pillbug ports (seek, roll, shell, drive, leg, avoid) <span class="mute small">(outside the shelf)</span></td><td>holds ½×–3×</td><td class="n">RMSE 10-35% above 1x (shell .13-.20)</td><td class="n">seek .02-.03, shell .12-.15</td><td class="n">within 3% of 1x</td><td class="n">within 3% of 1x</td><td class="small">3 seeds, 8/16/32/48 points per ring, jitter .05</td></tr>
<tr class="ok"><td>Tree router (shared gate, hyperbolic) <span class="mute small">(outside the shelf)</span></td><td>holds ½×–3×</td><td class="n">8/32/128 leaves all exact</td><td class="n">exact</td><td class="n">exact</td><td class="n">exact</td><td class="small">3 seeds x 3 sizes; flat control 0 at every density</td></tr>
<tr class="ok"><td>Inverse cell G <span class="mute small">(outside the shelf)</span></td><td>holds ½×–3×</td><td class="n">pooled: corr .67-.88 over cells 0.5x-3x</td><td class="n">pooled</td><td class="n">pooled</td><td class="n">pooled</td><td class="small">3 seeds</td></tr>
<tr class="mix"><td>Relay, averaged <span class="mute small">(1 ready of 5)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">.33-1.00 slices followed (avg_s2 .67-.92, avg_s3 .58-.67, dens_norm .33-1.00)</td><td class="n">1.00</td><td class="n">1.00</td><td class="n">1.00</td><td class="small">5 parts x 3 fresh clouds</td></tr>
<tr class="mix"><td>Body wave, averaged <span class="mute small">(1 ready of 3)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">.33-.92 slices followed</td><td class="n">1.00</td><td class="n">1.00</td><td class="n">1.00</td><td class="small">3 parts x 3 fresh clouds</td></tr>
<tr class="mix"><td>Wave invert, averaged (seed 2) <span class="mute small">(0 ready of 1)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">.67-.92</td><td class="n">1.00</td><td class="n">1.00</td><td class="n">1.00</td><td class="small">3 fresh clouds</td></tr>
<tr class="mix"><td>Steer to angle, averaged <span class="mute small">(0 ready of 4)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">.06-.41 gain RMSE</td><td class="n">.06-.10</td><td class="n">.07-.11</td><td class="n">.06-.12</td><td class="small">4 parts x 3 fresh clouds</td></tr>
<tr class="mix"><td>Number to angle, averaged (on the shelf) <span class="mute small">(1 ready of 1)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">.26-.29 cos RMSE</td><td class="n">.04</td><td class="n">.04-.05</td><td class="n">.04</td><td class="small">3 fresh clouds</td></tr>
<tr class="mix"><td>Arrow adder, averaged <span class="mute small">(2 ready of 2)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">.09-.19 RMSE</td><td class="n">.025-.045</td><td class="n">.043-.066</td><td class="n">.043-.066</td><td class="small">3 seeds</td></tr>
<tr class="mix"><td>Fin cell, averaged 16-point <span class="mute small">(6 ready of 6)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">sup .14-.27; ES 3.71-4.06 m/s (hand 3.29)</td><td class="n">sup .013-.043; ES 4.51-4.56</td><td class="n">ES 4.26-4.44</td><td class="n">ES 4.22-4.49</td><td class="small">3 seeds</td></tr>
<tr class="mix"><td>Hold (fading max) <span class="mute small">(2 ready of 2)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">.27 RMSE</td><td class="n">.087</td><td class="n">.087</td><td class="n">.088</td><td class="small">per-part metadata</td></tr>
<tr class="mix"><td>Override <span class="mute small">(3 ready of 3)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">.29 RMSE</td><td class="n">.079</td><td class="n">.082</td><td class="n">.088</td><td class="small">3 seeds</td></tr>
<tr class="mix"><td>Keep a spacing (KEEP) <span class="mute small">(1 ready of 1)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">3/10 good webs</td><td class="n">10/10</td><td class="n">9/10</td><td class="n">7/10</td><td class="small">1 ready seed; 10 fresh frames</td></tr>
<tr class="mix"><td>Gear + ruler <span class="mute small">(2 ready of 2)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">label acc .58-.69</td><td class="n">.72-.79</td><td class="n">.69-.77 (crevice 15/24 vs 21/24 at 1x)</td><td class="n">.71-.75</td><td class="small">2 ready seeds of 8</td></tr>
<tr class="mix"><td>Gate cells, flee and rest <span class="mute small">(10 ready of 10)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">flee RMSE .45-.48 (school); board fails for seed 2</td><td class="n">RMSE .03-.04; meadow 5.5-8.9</td><td class="n">RMSE .05</td><td class="n">RMSE .06</td><td class="small">4 seeds</td></tr>
<tr class="mix"><td>Ring bit <span class="mute small">(1 ready of 1)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">70-98% sign right</td><td class="n">95-97%</td><td class="n">94-97%</td><td class="n">95-97%</td><td class="small">1 ready lineage</td></tr>
<tr class="mix"><td>BOLT light recognition <span class="mute small">(outside the shelf)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">92-100%</td><td class="n">92-96%</td><td class="n">83-86%</td><td class="n">77-80%</td><td class="small">3 seeds (31-33), jittered sample density</td></tr>
<tr class="mix"><td>Efference copy forward cell F <span class="mute small">(outside the shelf)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">prediction size drifts</td><td class="n">corr .73-.83</td><td class="n">.73-.83</td><td class="n">.73-.83</td><td class="small">3 seeds</td></tr>
<tr class="mix"><td>Eye bearing, mirror pair <span class="mute small">(outside the shelf)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">7-17 deg</td><td class="n">2-6 deg</td><td class="n">2-6</td><td class="n">2-6</td><td class="small">3 seeds</td></tr>
<tr class="mix"><td>Eye lamina <span class="mute small">(outside the shelf)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">corr .67-.92</td><td class="n">.93-.96</td><td class="n">.94-.97</td><td class="n">.94-.97</td><td class="small">3 seeds</td></tr>
<tr class="mix"><td>Eye medulla <span class="mute small">(outside the shelf)</span></td><td>holds 1×–3×, fails ½×</td><td class="n">chance</td><td class="n">.75-.88</td><td class="n">.89-.95</td><td class="n">.92-.93</td><td class="small">4 seeds</td></tr>
<tr class="fail"><td>Wave invert, summed (kept on the shelf 12-08) <span class="mute small">(2 ready of 2)</span></td><td>1× only</td><td class="n">0-.42</td><td class="n">1.00</td><td class="n">.58-.92</td><td class="n">.42-.58</td><td class="small">2 parts x 3 fresh clouds</td></tr>
<tr class="fail"><td>Seek v3, summed (kept on the shelf: averaged cost the bug a third of its food) <span class="mute small">(3 ready of 3)</span></td><td>1× only</td><td class="n">.17-.54 RMSE</td><td class="n">.08-.09</td><td class="n">.12-.16</td><td class="n">.12-.16</td><td class="small">3 parts x 3 fresh clouds</td></tr>
<tr class="fail"><td>Steer to angle, summed (kept on the shelf 12-08) <span class="mute small">(2 ready of 2)</span></td><td>1× only</td><td class="n">.24-.70</td><td class="n">.05</td><td class="n">.07-.18</td><td class="n">.07-.14</td><td class="small">2 parts x 3 fresh clouds</td></tr>
<tr class="fail"><td>Leg, summed (kept on the shelf 12-08) <span class="mute small">(1 ready of 1)</span></td><td>1× only</td><td class="n">.01-.05 walk ratio</td><td class="n">1.08</td><td class="n">.07-.55</td><td class="n">.17-.25</td><td class="small">3 fresh clouds</td></tr>
<tr class="fail"><td>BOLT motor volume (two rings) <span class="mute small">(outside the shelf)</span></td><td>1× only</td><td class="n">34/54 strict completions</td><td class="n">53/54</td><td class="n">38/54</td><td class="n">untested</td><td class="small">3 seeds (11, 29, 47), recurrent arm</td></tr>
<tr class="fail"><td>Relay, field part, weak seeds <span class="mute small">(0 ready of 2)</span></td><td>misses its own bar</td><td class="n">.25-1.00</td><td class="n">.42-1.00</td><td class="n">.67-1.00</td><td class="n">.83-1.00</td><td class="small">2 seeds x 3 fresh clouds</td></tr>
<tr class="fail"><td>Seek, field part <span class="mute small">(0 ready of 6)</span></td><td>misses its own bar</td><td class="n">.16-.26 RMSE</td><td class="n">.15-.17</td><td class="n">.15-.20</td><td class="n">.16-.22</td><td class="small">3 seeds x 3 fresh clouds</td></tr>
<tr class="fail"><td>Override, field part, seed 2 <span class="mute small">(0 ready of 1)</span></td><td>misses its own bar</td><td class="n">.096</td><td class="n">.115</td><td class="n">.097</td><td class="n">.091</td><td class="small">2 unseen clouds per density</td></tr>
<tr class="fail"><td>BOLT motion field (velocity school) <span class="mute small">(outside the shelf)</span></td><td>misses its own bar</td><td class="n">46-50/70 routes</td><td class="n">42-50/70</td><td class="n">43-50/70</td><td class="n">42-49/70</td><td class="small">3 seeds x 70 fresh routes; 8/16/32/48 points per ring</td></tr>
<tr class="fail"><td>Biped vestibular field (pilot) <span class="mute small">(outside the shelf)</span></td><td>misses its own bar</td><td class="n">.12-.15 rad</td><td class="n">.12-.13</td><td class="n">.12-.14</td><td class="n">.13-.16</td><td class="small">3 seeds</td></tr>
<tr class="fail"><td>Biped fractional residual (pilot) <span class="mute small">(outside the shelf)</span></td><td>misses its own bar</td><td class="n">.24-.25</td><td class="n">.24</td><td class="n">.24</td><td class="n">.24</td><td class="small">3 seeds</td></tr>
<tr class="fail"><td>Tentacle self-touch predictor <span class="mute small">(outside the shelf)</span></td><td>misses its own bar</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small">per-segment cells on the physical tentacle; segment count would be its density</td></tr>
<tr class="mute"><td>Relay, summed (pre-rule) <span class="mute small">(3 ready of 3)</span></td><td>superseded</td><td class="n">.08-.33</td><td class="n">1.00</td><td class="n">.08-.83</td><td class="n">.17-.58</td><td class="small">3 parts x 3 fresh clouds</td></tr>
<tr class="mute"><td>Body wave, summed (pre-rule) <span class="mute small">(3 ready of 3)</span></td><td>superseded</td><td class="n">0-.50</td><td class="n">1.00</td><td class="n">.50-1.00</td><td class="n">.42-.67</td><td class="small">3 parts x 3 fresh clouds</td></tr>
<tr class="mute"><td>Seek v1/v2 (pre-rule) <span class="mute small">(4 ready of 4)</span></td><td>superseded</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small"></td></tr>
<tr class="mute"><td>Number to angle, summed (pre-rule) <span class="mute small">(5 ready of 5)</span></td><td>superseded</td><td class="n">.11-.75</td><td class="n">.03-.04</td><td class="n">.06-.18</td><td class="n">.06-.10</td><td class="small">5 parts x 3 fresh clouds</td></tr>
<tr class="mute"><td>Bearing eye cell (pre-rule) <span class="mute small">(3 ready of 3)</span></td><td>superseded</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small"></td></tr>
<tr class="mute"><td>Tentacle touch and bend cells <span class="mute small">(9 ready of 9)</span></td><td>not a point cloud</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small">per-segment cells (walk/tentfield.py) reading a 16-point field-port ring of fixed, even angles; the cell is a small net, not a point cloud. Segment count is their density: tested at 8 segments only</td></tr>
<tr class="mute"><td>reference: paired actuator response calibration <span class="mute small">(outside the shelf)</span></td><td>not a point cloud</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small">two scalar estimates updated by a supplied local rule; no point cloud</td></tr>
<tr class="mute"><td>reference: capacitor <span class="mute small">(outside the shelf)</span></td><td>not a point cloud</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small">exact compiled descriptor; density applies once a point-cloud realization exists</td></tr>
<tr class="mute"><td>reference: streamed curve fitters <span class="mute small">(outside the shelf)</span></td><td>not a point cloud</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small">exact compiled descriptor; density applies once a point-cloud realization exists</td></tr>
<tr class="mute"><td>reference: local reflex with acceptance <span class="mute small">(outside the shelf)</span></td><td>not a point cloud</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small">three GRU sites on a fixed 3-node graph with averaged neighbour messages; no point cloud to thin or thicken. A cloud version would have to be schooled first</td></tr>
<tr class="mute"><td>BOLT experience, energy pace, axis schools <span class="mute small">(outside the shelf)</span></td><td>not a point cloud</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small">a handful of scalar constants fitted by a school (time, offset, decay, rate)</td></tr>
<tr class="fail"><td>Bearing to steer (vision, pre-rule) <span class="mute small">(3 ready of 3)</span></td><td>gap: never tested</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small"></td></tr>
<tr class="fail"><td>reference: BOLT helical pickup <span class="mute small">(outside the shelf)</span></td><td>gap: never tested</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small">shape on regular discrete geometry (pins on rails, 24 sleeves). No run at other pin or sleeve counts.</td></tr>
<tr class="fail"><td>BOLT shared light prediction <span class="mute small">(outside the shelf)</span></td><td>gap: never tested</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small">mean-pooled strip over a fixed 8 samples per room; no run at other sample counts</td></tr>
<tr class="fail"><td>Tentacle twist part <span class="mute small">(outside the shelf)</span></td><td>gap: never tested</td><td class="n"></td><td class="n"></td><td class="n"></td><td class="n"></td><td class="small">fitted from sum_avg_s2 at 1x; never run at another density</td></tr>
</table></div>
<!-- status:end -->
<p class="small">@@AG:fields:p-22@@ <code>library/density_registry.json</code> by <code>python library/density_status.py --site</code>. Each verdict is also written into the part's own metadata (<code>"density"</code> block), which the shelf index and the compiler read. <code>python library/density_status.py --check</code> runs in CI and fails when a ready part has no density line.</p>
</div></section>

<section class="band"><div class="wrap" style="max-width:900px">
<h2>@@AG:fields:h2-4@@</h2>
<pre><code>python library/lowdens.py relay|wave|sum|seek          # the controls
JOB=sum SEED=1 python library/field_school.py           # field adder (JOB=relay too; FREE=1 = control)
FIELD=1 JOB=wave_body SEED=1 python library/school.py   # any shelf job as a field part
python library/field_school.py test sum fsum_L1H3_s1 sum_avg_s1   # the density test
python library/export_density.py                        # this page's parts + replay</code></pre>
</div></section>

<script src="../style/pyro.js"></script>
<script src="density_parts.js"></script>
<script src="../style/hyper-slice.js"></script>
<script src="engine.js"></script>
<script>
(function () {
  const D = window.DENSITY_PARTS, E = window.DensityEngine, MS = [0.25, 0.5, 0.75, 1, 1.5, 2, 3], LAB = ['¼×', '½×', '¾×', '1×', '1½×', '2×', '3×'];
  const cv = document.getElementById('cv'), ctx = cv.getContext('2d'); let P = null, W = 0, H = 0;
  const rp = E.replayCheck(D); document.getElementById('replay').textContent = `shelf ${rp.shelf.toExponential(1)}, field ${rp.field.toExponential(1)} (max arrow difference)`;
  let m = 0.5, seed = 1, cloudSeed = 1, running = true, rows = [], src, srcB, tick = 0;
  let held = null, dial = 0;
  const aim = document.getElementById('aim'), angle = document.getElementById('angle');
  function point(degrees) {
    held = Math.round(degrees);
    aim.value = held;
    angle.textContent = held + '°';
  }
  aim.oninput = () => point(+aim.value);
  document.getElementById('reverse').onclick = () => {
    const a = held ?? Math.atan2(rows[0].prev[1], rows[0].prev[0])*180/Math.PI;
    point(a > 0 ? a-180 : a+180);
  };
  document.getElementById('release').onclick = () => {
    held = null;
    angle.textContent = 'Free';
  };
  cv.style.touchAction = 'none';
  cv.onpointerdown = cv.onpointermove = e => {
    const box = cv.getBoundingClientRect();
    const x = e.clientX-box.left, y = e.clientY-box.top;
    if (e.type === 'pointerdown') {
      if (x < .65*W) return;
      cv.setPointerCapture(e.pointerId);
      dial = y < H/2 ? 0 : 1;
    }
    if (cv.hasPointerCapture(e.pointerId)) {
      point(Math.atan2(H/2*(dial+.55)-y, x-.84*W)*180/Math.PI);
    }
  };
  function build() {
    tick = 0;
    rows = ['shelf', 'field'].map((kind, k) => {
      const part = D[kind][seed]; const pts = E.cloud(kind, part, m, 1000 * cloudSeed + 7 * k + seed, D.consts.K);
      const st = new E.Strip(pts, part, D.consts);
      st.attach(HyperSlice);
      return { kind, part, st, err: [], prev: [0, 0], trail: [] };
    });
    src = new E.ArrowSource(31 + cloudSeed, 0.5); srcB = new E.ArrowSource(77 + cloudSeed, 0.5);
  }
  function size() { const r = cv.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1); W = r.width; H = r.height; cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); P = Pyro.kit(ctx); }
  function step() {
    const rad = held*Math.PI/180;
    const a = held === null ? src.next() : [.5*Math.cos(rad), .5*Math.sin(rad)];
    const b = held === null ? srcB.next() : a;
    for (const R of rows) {
      const o = R.st.step(a, b); const e = (o[0] - R.prev[0]) ** 2 + (o[1] - R.prev[1]) ** 2;
      if (tick > 10) { R.err.push(e); if (R.err.length > 300) R.err.shift(); }
      R.target = R.prev;
      R.prev = [a[0] + b[0], a[1] + b[1]]; R.out = o; R.a = a; R.b = b; R.trail.push(o); if (R.trail.length > 24) R.trail.shift();
    }
    tick++;
  }
  function draw() {
    P.ground(W, H, 3); const rowH = H / 2, ringR = Math.min(W * 0.085, rowH * 0.3);
    rows.forEach((R, k) => {
      const cy = rowH * (k + 0.55), names = ['arrow a', R.kind === 'shelf' ? 'shelf part' : 'field part', 'arrow b'];
      P.label(k ? 'Sampled field' : 'Shelf points', 14, rowH * k + 22, { size: 15, bold: true });
      for (let s = 0; s < 3; s++) {
        const cx = W * (0.12 + 0.2 * s);
        P.circle(cx, cy, ringR * 1.15, { ry: ringR * 0.55, a: 0.35, seed: 10 * k + s });
        P.label(names[s], cx, cy + ringR * 0.9, { align: 'center', size: 12 });
        if (R.kind === 'shelf' && s === 1) for (let i = 0; i < 16; i++) {          // ghosts of the 16 learned neurons
          const x = R.part.r[i] * Math.cos(R.part.th[i]), y = R.part.r[i] * Math.sin(R.part.th[i]);
          P.circle(cx + x * ringR, cy + y * ringR * 0.5 - (R.part.z[i] - 0.5) * ringR * 0.5, 3.2, { a: 0.25, seed: i });
        }
        R.st.pts.forEach((q, i) => {
          if (q.s !== s) return; const hv = R.st.h[i]; const x = cx + q.x * ringR, y = cy + q.y * ringR * 0.5 - (q.z - s - 0.5) * ringR * 0.5;
          if (s === 1) {
            const dent = Math.abs(R.st.layer.rest[i-R.st.cnt[0]])/.35;
            if (dent > .02) P.circle(x,y,4+7*dent,{a:.3+.6*dent,seed:i+70,w:1.2});
          }
          P.ball(x, y, 3.6, { wash: Pyro.tint(hv > 0 ? 'ember' : 'sea', Math.min(0.85, Math.abs(hv) * 1.4)), seed: i, sa: 0.3 });
        });
        if (s !== 1) { const v = s === 0 ? R.a : R.b; if (v) P.arrow(cx, cy, cx + v[0] * ringR * 1.6, cy - v[1] * ringR * 1.6, { w: 1.6, head: 6 }); }
      }
      // dial: true sum (faint) and the part's arrow
      const dx = W * 0.84, dr = Math.min(W * 0.12, rowH * 0.36);
      P.circle(dx, cy, dr, { a: 0.3, seed: 50 + k }); P.seg(dx - dr, cy, dx + dr, cy, { a: 0.15, w: 0.8 }); P.seg(dx, cy - dr, dx, cy + dr, { a: 0.15, w: 0.8 });
      if (R.out) {
        P.arrow(dx, cy, dx + R.target[0] * dr, cy - R.target[1] * dr, { a: 0.3, w: 3, head: 8 });
        P.trail(R.trail.map(o => [dx + o[0] * dr, cy - o[1] * dr]), { tint: R.kind === 'shelf' ? 'rust' : 'moss' });
        P.arrow(dx, cy, dx + R.out[0] * dr, cy - R.out[1] * dr, { w: 1.8, head: 8 });
      }
      const rest = R.st.layer.rest;
      const mean = rest.reduce((sum,v) => sum+Math.abs(v),0)/rest.length;
      document.getElementById('dent'+k).textContent = Math.round(100*mean/.35)+'%';
      P.label(W < 540 ? 'Sum' : 'Drag to steer', dx, cy + dr + 16, { align: 'center', size: 12 });
      const e = R.err.length ? Math.sqrt(R.err.reduce((x, y) => x + y, 0) / R.err.length) : NaN;
      document.getElementById('e' + k).textContent = isNaN(e) ? '–' : e.toFixed(3);
    });
    P.thread([10, rowH], [W - 10, rowH], { a: 0.3 });
  }
  function loop() { if (running) { step(); step(); } draw(); requestAnimationFrame(loop); }
  const ds = document.getElementById('dens');
  ds.oninput = () => { m = MS[+ds.value]; document.getElementById('mlab').textContent = LAB[+ds.value]; build(); };
  document.getElementById('seed').onchange = e => { seed = +e.target.value; build(); };
  document.getElementById('resample').onclick = () => { cloudSeed++; build(); };
  document.getElementById('pause').onclick = e => { running = !running; e.target.textContent = running ? 'Pause' : 'Run'; e.target.classList.toggle('on', !running); };
  window.addEventListener('resize', size); size(); build(); loop();
})();
</script>
<script src="../style/pin.js" data-pin=".stage .fig"></script>
</body>
</html>
