<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="The project's first creature, a two-legged walker, tried again with the tools built since: every control law is a copy of the shelf's trained arrow adder, and only the wiring gains are schooled.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya:wght@500;700&family=Alegreya+Sans:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#f0e2c6,#1a120c);--panel:light-dark(#f7ecd6,#241911);--ink:light-dark(#3a2415,#f1dfc0);--dim:light-dark(#7b5a3e,#bfa17e);--line:light-dark(#d6bf99,#4a3626);--ember:light-dark(#c2410c,#ff8a4c);--ash:light-dark(#2f5f8a,#86b6e3);--ok:light-dark(#4d6b1f,#a9cf6a)}
*{box-sizing:border-box;min-width:0}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 "Alegreya Sans",system-ui,sans-serif;font-variant-numeric:lining-nums;overflow-x:clip}
h1,h2,h3{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.01em;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,4.4vw,48px)}
h2{font-size:clamp(24px,2.6vw,30px);margin-top:18px}
p{margin:.5em 0;max-width:72ch}
a{color:inherit}
code{font:15px/1.4 ui-monospace,Menlo,Consolas,monospace}
.band{padding:clamp(22px,3.5vw,48px) max(4vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.lede{max-width:72ch;font-size:17px;color:var(--dim);margin-top:10px}
.stage{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:clamp(16px,2.5vw,32px);margin-top:20px;align-items:start}
.fig{position:relative;aspect-ratio:4/3;max-height:80vh;background:#ead6ab;border:1px solid var(--line);border-radius:10px;overflow:hidden;touch-action:none;cursor:grab}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,input:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
input[type=range]{accent-color:var(--ember);width:100%}
.anatomy-figure{width:min(100%,106.66vh)}
.anatomy-controls{gap:14px}
.anatomy-controls label{font-weight:700}
.anatomy-controls select{width:100%;margin-top:4px;padding:6px 12px;min-height:44px;font:inherit;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px}
.anatomy-controls select:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
.anatomy-controls input[type=range]{display:block;min-height:32px;margin:0}
.anatomy-controls output{color:var(--dim);font-size:14px}
.readout{border-top:1px solid var(--line);padding-top:8px}
.big{font-family:Alegreya,Georgia,serif;font-size:28px;line-height:1.1}
.note{font-size:14px;color:var(--dim)}
#meter{width:100%;height:auto;display:block;background:#ead6ab;border:1px solid var(--line);border-radius:10px}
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
  <p class="note"><a href="#spatial-anatomy">Explore the spatial human anatomy</a></p>
  <div class="stage">
    <div class="fig" id="stageBox"><canvas id="cv" aria-label="The biped on a floating ledge, seen at an angle; drag to turn the view"></canvas></div>
    <div class="side">
<div data-material="Balance sample">Try loading twice, waiting and reversing.</div><div data-receiver="Lean, speed and foot placement relative to the chart ranges."></div>
      <div class="row" id="scen" style="display:none"></div>
      <div class="row"><span>Speed</span><button data-v="1" class="on">@@AG:fields:button@@</button><button data-v="0.25">@@AG:fields:button-2@@</button><button data-v="2">@@AG:fields:button-3@@</button><button id="pause">@@AG:fields:button-4@@</button></div>
      <input type="range" id="scrub" min="0" max="1000" value="@@AG:initial:scrub@@" aria-label="Time">
      <div class="readout"><div class="big" id="r1"></div><div class="note" id="r2"></div></div>
      <canvas id="meter" style="display:none" width="520" height="220" aria-label="Torso lean, speed and the foot-placement law over time"></canvas>
      <p class="note">@@AG:fields:p-2@@</p>
    </div>
  </div>
</div>
</section>
<section class="band" id="body-or-mind"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2@@</h2>
  <p>@@AG:fields:p-3@@ <b>perfect knowledge</b>: the simulator's own record of where the body's weight is and how fast it moves. If the body then succeeds, the body was never the problem; knowing was.</p>
  <div class="scroll"><table>
    <tr><th>Task</th><th>What the creature has</th><th>With perfect knowledge</th></tr>
    <tr><td>Kneeling toddler lifts a third palm (20 fresh starts)</td><td>Best timed script: 6 pass</td><td><b>19 pass</b>, if told its sideways drift <i>during the pause before</i> the lift; told only at the lift, none are saved</td></tr>
    <tr><td>Standing toddler to adult shifts, lifts a foot and puts it down (144 trials, 3 gain sets)</td><td>True weight position, no speed: 0. Plan from a perfect first look, then no feedback: 0</td><td><b>144</b>. Knowledge 20 ms old: 140. 60 ms old: 54, and the toddler fails every time</td></tr>
  </table></div>
  <p>@@AG:fields:p-4@@</p>
  <h3 id="felt-drift">@@AG:fields:h3@@</h3>
  <p>@@AG:fields:p-5@@ <i>harder</i>, for about a tenth of a second, before the weight moves away. For a moment, its own push feels backwards. Correcting slowly, building the push up over seconds instead, works as well as perfect knowledge: <b>19 of 20 fresh starts</b> (the timed script: 6), using touch alone.</p>
  <p>@@AG:fields:p-6@@ <i>want</i> its weight between the feet does the toddler move onto the new foot (16 of 16 with one set of gains, 10 of 16 with another). Walking needs a goal, not just knowledge.</p>
  <p class="note">@@AG:fields:p-7@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1510-felt-pressure-carries-the-palm-toddler-s-drift.md">Numbers and method</a>.</p>
  <p class="note">@@AG:fields:p-8@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1217-biped-mechanics-or-cognition-perfect-knowledge.md">The full ledger and numbers</a>.</p>
</div></section>
<section class="band" id="spatial-anatomy">
<div class="wrap">
  <h2>@@AG:fields:h2-2@@</h2>
  <p class="lede" id="anatomy-caption">@@AG:fields:p-9@@ <a href="#grow">growing from a toddler</a> and live physics: the toddler, then the grown adult with the same frozen gains, shifting its weight and lifting a foot. Walking is not shown here yet.</p>
  <div class="stage">
    <div class="fig anatomy-figure"><canvas id="anatomy-canvas" width="800" height="600" role="img" aria-label="Articulated human with a pelvis, segmented spine, neck, shoulders, elbows, hands, knees and feet" aria-describedby="anatomy-caption anatomy-cue"></canvas></div>
    <div class="side anatomy-controls">
      <label>@@AG:fields:label@@
        <select id="anatomy-motion" disabled></select>
      </label>
      <div>
        <div class="row"><button id="anatomy-play" type="button" disabled>@@AG:fields:button-5@@</button><label for="anatomy-frame">@@AG:fields:label-2@@</label><output id="anatomy-count"></output></div>
        <input id="anatomy-frame" type="range" min="0" max="0" value="@@AG:initial:anatomy-frame@@" disabled>
      </div>
      <label>@@AG:fields:label-3@@
        <select id="anatomy-view" disabled>
          <option value="oblique">@@AG:fields:option@@</option>
          <option value="front">@@AG:fields:option-2@@</option>
          <option value="right">@@AG:fields:option-3@@</option>
          <option value="left">@@AG:fields:option-4@@</option>
          <option value="custom" hidden>@@AG:fields:option-5@@</option>
        </select>
      </label>
      <p class="note" id="anatomy-cue">@@AG:fields:p-10@@</p>
      <p class="note" id="anatomy-status" role="status">@@AG:fields:p-11@@</p>
      <noscript><p class="note">@@AG:fields:p-12@@</p></noscript>
    </div>
  </div>
</div>
</section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2 id="spatial-turn-cue">@@AG:fields:h2-3@@</h2>
  <div class="stage">
    <div class="fig" id="turn-board" style="aspect-ratio:2/1;cursor:default"><canvas id="turn-view" aria-label="Two arrows compare the goal measured from the head and the pelvis"></canvas></div>
    <div class="side">
      <label for="head-swivel">@@AG:fields:label-4@@ <output id="swivel-value"></output></label>
      <input id="head-swivel" type="range" min="-30" max="30" value="@@AG:initial:head-swivel@@">
      <label><input id="turn-mirror" type="checkbox"> Reflect the scene</label>
      <output id="turn-readings" class="readout" aria-live="polite"></output>
      <p>@@AG:fields:p-13@@</p>
      <p class="note">@@AG:fields:p-14@@</p>
    </div>
  </div>
  <details><summary>@@AG:fields:summary@@</summary>
  <h2>@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-15@@ <b>balance, not rhythm, was the bottleneck</b>.</p>
  <p>@@AG:fields:p-16@@ <b>backward</b> from the torso line (its range is −150° to 0° about an axis that points that way). A foot could land ahead of the body only if the torso leaned back first. This biped is the same body with one change: the hip swings 120° forward and 45° back, as a leg should.</p>
  <h2>@@AG:fields:h2-5@@</h2>
  <p>@@AG:fields:p-17@@</p>
  <ul>
    <li><b>Stand</b> (3 adders): the ankles keep the centre of mass over the middle of the feet; a torso servo keeps it upright and the hips deliver its torque; the knees stay straight.</li>
    <li><b>Walk</b> (4 adders), a gait in the style of SIMBICON (Yin, Loken and van de Panne, 2007): <b>where to put the swing foot</b> = A0 + CD × (how far the body is ahead of the stance foot) + CV × (speed − commanded speed). One adder. The swing hip steers to that angle, the knee lifts and then straightens, the stance hip holds the torso and cancels the swing hip's kick (a seam).</li>
    <li><b>Walk to a mark</b> (one more adder): commanded speed = gain × (mark − position), capped. It slows as it arrives, and steps in place on the mark.</li>
    <li><b>Hand rules left</b> (scaffolding): which leg is the stance leg, and when they swap (the swing foot touches down after a minimum time, or a maximum time passes). The joint motors are physics, as the fly's wing hinge is.</li>
  </ul>
  <h2 id="layers">@@AG:fields:h2-6@@</h2>
  <p>@@AG:fields:p-18@@ <b>joints</b> (every 2 ms), <b>legs</b> (every 10 ms), <b>body</b> (balance and foot placement, the adders above) and <b>goal</b> (speed, the mark). Each layer talks only to its neighbours.</p>
  <p>@@AG:fields:p-19@@</p>
  <ul>
    <li><b>Rules without a clock fail.</b> Insect-style rules on position only ("land when my foot is ahead of the other") fall within 1–2 s in nearly every run (4 of 72 lasted). A balancing biped needs the step's timing.</li>
    <li><b>The shelf's hold cell is not a clock.</b> Set by a pulse, it should fade 3% per tick; it peaks at 0.1–0.3 and is gone in ~20 ticks (3 seeds).</li>
    <li><b>A new timer school failed</b> (0 of 3 seeds): a slow ramp over 30–60 ticks is beyond these small cells.</li>
    <li><b>The shape answer works.</b> Each leg's clock is the shelf's relay chain (34 slices), the swing flag running down it as a travelling front; the time since lift-off is how far the front has got, read like a ruler. Walking to a mark on fresh worlds (body gains s3, 3 adder seeds × 2 worlds × 7 tests): up 98% / 95% / 98% at 1× / 2× / 3× against 100% / 95% / 100% with the hand timer; mark miss at 1× 0.11 m against 0.25 m. One threshold (when the knee straightens) was set by a grid on two other worlds. With the other body gains (s1) it walks slower than told.</li>
  </ul>
  <h2 id="joints">@@AG:fields:h2-7@@</h2>
  <p>@@AG:fields:p-20@@ <b>target angles only</b>, never torques, and every joint runs the same small servo: torque = size × (K × (target − angle) − D × turning speed). K and D are shared by all joints; each kind of joint (hip, knee, ankle) has only its own muscle size. The stance hip now holds the torso by itself (its target is the thigh's angle plus a lean), so the old cross-term between the two hips is gone. The ankle got a push-off reflex.</p>
  <ul>
    <li><b>One servo form is enough, and better.</b> The same school with K and D per joint kind kept the biped up less often (63% against 82% of fresh worlds on shelf adders, 3 seeds each). The three shared schools agree on K (0.74–1.06) and D (0.07–0.10).</li>
    <li><b>But the layered board does not yet beat the first board.</b> Shared servos are up in 75–87% of fresh worlds at 1×–3× (first board: 96–98%), and they follow speed worse: told 0.8 m/s they walk 0.3–0.4. At ½× they hold better than the first board (64–79% against 17%), and better still with field adders (57–90%).</li>
    <li><b>Push-off stayed off</b>: the school left the reflex at zero in 6 of 6 runs.</li>
    <li><b>Arms</b> (owner, 12-09: "also add arms to the biped, for balance"): two 0.5 m arms of 2 kg each, driven by two more servos of the same form. The body layer sends their target: swing against the leg, plus terms for speed error and lean. The first school barely moved the arm gains (its step was ten times too small for them). A probe showed arms can catch shoves, and a second school with a larger step found it in 3 of 3 seeds.</li>
    <li><b>Arms catch backward shoves.</b> Told to stand, a 100–150 N shove backward is the case the first board always lost. On fresh worlds with shelf adders: 43% of runs stay up with arms against 12% without (3 gain seeds × 3 adder seeds × 4 densities × 2 worlds × 2 shoves each). Shoves while walking: 53–72% against 39–53% at 1×–3×. The price is speed: the arm boards follow the speed command even less (0.06–0.26 m/s when told 0.8), and the seeds disagree on which way the arms should counter-swing.</li>
  </ul>
  <h2 id="human">@@AG:fields:h2-8@@</h2>
  <p>@@AG:fields:p-21@@</p>
  <ul>
    <li><b>Standing</b>: every 100–150 N shove is held at 1×–3×, backward too (robot body: 0% backward, 88% forward). The heel behind the ankle gives the foot a lever. ½×: 81–85%.</li>
    <li><b>Walking</b> (layered board, same 11 tests as above): up in 99% of fresh runs at 1×–3× (robot body 62%), 83% at ½×. Told to stand, a backward shove of 150 N is held 98% of the time without arms.</li>
    <li><b>Speed obeys</b>: told 0.8 m/s it walks 0.69–0.84 (robot body 0.14–0.33); the median miss of a mark at 1× is 0.10–0.60 m. Much of the old "speed is compressed" problem was the body, not the board.</li>
    <li><b>Still weak</b>: a sudden stop from 1.1 m/s can fell it (2 of 3 gain seeds in one toy world). The human schools started from the robot's gains, so they had more generations in all.</li>
    <li><b>Arms matter less on this body</b> (3.5 kg arms on a 41 kg trunk, against 2 kg on 4 kg): with arms re-schooled too, 90% of fresh runs stay up against 95% without; backward shoves while standing are held either way (100% vs 98%); speed and marks are a little better (0.82–0.86 m/s when told 0.8, mark miss 0.07–0.18 m), plain walking a little worse in 2 of 3 seeds. The seeds disagree on how the arms should swing.</li>
  </ul>
  <h2 id="spatial-first-lift">@@AG:fields:h2-9@@</h2>
  <p>@@AG:fields:p-22@@</p>
  <p>@@AG:fields:p-23@@</p>
  <h2 id="grow">@@AG:fields:h2-10@@</h2>
  <p>@@AG:fields:p-24@@&rsquo;@@AG:fields:p-25@@ <code>biped/growth.py</code> grows the spatial human from a 0.86 m, 12 kg toddler (head 18% of the mass, legs 44% of the height, wide hips) to the 1.75 m, 70 kg adult, segment by segment, with the same named joints, so any controller runs on every size. Strength grows with size cubed (muscle), joint damping and inertia by dynamic similarity.</p>
  <ul>
    <li><b>The toddler is the harder body, not the easier one.</b> Standing for 30 body-times under a kick, 16 fresh starts per size: a servo whose gains are scaled to body weight &times; height stands the adult 16/16 and the toddler 0/16. Its big head and long trunk load the lower spine twice as much and the neck four times as much as the adult&rsquo;s, in body units, and it folds backward over its short heel.</li>
    <li><b>The growth rule that carries: gains set by each joint&rsquo;s own load.</b> Each joint&rsquo;s stiffness is a multiple of the gravity load it carries, computed from the body. Toddler 10/16, adult 16/16, every middle size 12&ndash;16/16. The 12-11 servo stood 0/16 at every size.</li>
    <li><b>A support skill schooled on the toddler works at every size with no retuning.</b> A stand-in support reaction (shift weight over one foot, lift the other by 5&ndash;10% of leg length, put it down, shift back) has nine gains in body units. Schooled on the toddler (3 seeds, 30 generations), frozen, and tested on fresh worlds at five sizes from toddler to adult: 16/16 lifted and recovered at every size for every seed (240 runs). Gains schooled on the adult instead do not always carry down: on the toddler, 2 of 3 adult seeds recover only 8/16 and 10/16 (the third 16/16). School the hardest body first, then grow.</li>
  </ul>
  <div class="honest"><b>What this does not show yet.</b> The support reaction is a handwritten scaffold that reads ideal signals (centre of mass, pelvis tilt, solver sole loads), and only its gains were schooled; no volume part is in the loop, so there is no density result. The lift is a forced lift, not a step, and there is no gait. Because the frozen toddler gains already passed everywhere, the grow-while-learning and jump-to-adult arms had nothing to fix and were stopped. Growth bites once a sensed cue replaces an ideal one (below). Logs 2026-12-12 20:29&ndash;21:08.</div>
  <h3 id="sense">@@AG:fields:h3-2@@</h3>
  <p>@@AG:fields:p-26@@ <b>body sense</b>: one linear map from 31 felt angles (29 joints and the pelvis tilt) to where its weight sits over each foot, in hip heights. It learns the map from the pressure under its soles, by recursive least squares, while it practises with the scaffold holding it, like a parent&rsquo;s hand (<code>biped/growth_sense.py</code>).</p>
  <ul>
    <li><b>Practise slowly.</b> The pressure centre is the weight minus its acceleration times height over g. In a sway every 8 body-times that term is in step with the sway and about 60% of it, so a map fitted to it is no better than its mean. With a 30&ndash;50 body-time sway the teacher is within 0.5% of hip height.</li>
    <li><b>Practise the move you will make.</b> A map learned on two feet is exact on two feet and 11% of hip height off with one leg up; the toddler using it recovered 0/16. With slow lifts in the practice (the standing sole is then the teacher) it is 0.7&ndash;1.3% off, and the toddler using it recovers <b>16/16 for each of 3 seeds</b>, the same as with the ideal signal.</li>
    <li><b>The sense does not grow by design; it has to be re-learned.</b> The gains carried from toddler to adult unchanged. The frozen toddler map does not: 0&ndash;7 of 16 at half size, 0/16 as an adult, every seed. One jump to the adult with 240 body-times of practice brings back 12, 0, 10 of 16. <b>Growing in four steps</b> (a quarter of the way each time, plasticity reopened and 240 body-times of practice at each size) gives 16/16 at every size for two seeds and 16, 14, 8, 10 for the third: adult 42/48 against 22/48 for the jump.</li>
  </ul>
  <p id="live"><b>Grown with live tuning, on its own senses</b> (13 December, night). The owner&rsquo;s original idea, end to end. Start from a toddler that balances on its own felt weight position and a velocity felt through its soles. Then grow it a quarter of the way at a time. At each size the body sense re-learns from the soles while the scaffold holds the child like a parent&rsquo;s hand, and the nine gains keep schooling for a few generations on the new senses. As an adult it lifts a foot and recovers on its own senses <b>15, 8 and 16 of 16</b> for the 3 seeds. With the previous size&rsquo;s sense the same gains manage 0, 0 and 8. One seed never learned on the toddler (0/16) and learned while growing (8, 12, 16, 16): for a school that cannot crack the hardest body, the slightly bigger ones were the way in. Lead, log 2026-12-13.</p>
  <p id="two-palms"><a href="two-palms.html"><b>Two hands in turn.</b></a> Try the knee check at 4.348 seconds. One degree of shoulder offset during the first landing changes whether a knee stays loaded before the second lift. This separate kneeling experiment uses a timed joint servo.</p>
  <p id="live-parts"><b>Growing up with the same arithmetic.</b> What happens if the toddler practises balance with the same frozen adders it will use later? At half density, the first toddler recovered 16 times in 16 attempts. With gains tuned on hand sums, it recovered 3 times in the original run and twice in a repeat. The learned map of the body was identical.</p>
  <p>@@AG:fields:p-27@@&frac12;&times;@@AG:fields:p-28@@&times;@@AG:fields:p-29@@&times;@@AG:fields:p-30@@&times;@@AG:fields:p-31@@ <b>15 or 16 times out of 16 per density</b> at every size. Across densities that came to 64, 64, 63, 64 and 63 out of 64 as it grew. Seed 2 dipped to 17 at quarter growth. Seed 3 started at 9 and reached 57 as an adult.</p>
  <p>@@AG:fields:p-32@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/0521-count-toddler-recoveries-per-density-and-per.md">Trial counts and replay</a></p>
  <p id="live-keep"><b>One foot&rsquo;s sense.</b> Seed 2 grown to quarter, half and adult size recovered only 8 of 16 times, and every miss came while it stood on its left foot. Its gains were not the problem. After each size, the school also tested every gain set so far on held-out worlds and kept the best. It kept the newly schooled set 11 of 12 times, so the gains had not drifted. While the toddler stood on one foot, the re-learned sense placed its weight 4.7% of a leg too far sideways (seed 1: 0.7%). Swapping in only the left-foot rows of seed 1&rsquo;s map made the right lift recover 8 of 8 at half size and adult, up from 0. Getting up after a fall and practising on did not fix it: the error stayed. What helped was pausing learning while the pelvis tilted more than about 6&deg;. While the body tips, the soles no longer say where the weight is. The error dropped to 1.5% and the right lift recovered 8 of 8 (one practice seed, a lead). <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/0525-seed-2-s-dips-are-the-school-drifting-not-the.md">Log</a></p>
  <p id="sole-swap"><b>The right foot rose every time.</b> The trouble came afterwards. At half growth and again as an adult, seed 2 fell after all eight right-foot lifts. We kept its balance gains and borrowed just one calculation from seed 1 at the same size, the estimate of how far sideways the weight sits over the left foot. The body recovered eight times out of eight at each size.</p>
  <p>@@AG:fields:p-33@@&rsquo;@@AG:fields:p-34@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/0720-which-foot-carries-the-missed-lift.md">See the six comparisons</a>.</p>
  <p id="live-tilt"><b>Learn only while upright.</b> Pausing learning whenever the pelvis tilts more than about 6&deg; became part of practice. Then the toddler was grown again, 3 seeds, toddler to adult. Seed 2 now recovers 14, 16, 16 and 9 of 16 from quarter to adult size, up from 8, 8, 16 and 8. On the shelf adders it reaches 62, 63, 62 and 50 of 64, up from 32, 32, 61 and 31. Its right lift holds at every size. The adult still falls three times in practice, and now misses on the left foot (1 of 8). Seeds 1 and 3 keep their adult results (16/16 each). A lead: the pause helps, but the adult&rsquo;s practice falls still teach it something wrong.</p>
  <p id="trust"><b>When to trust the soles.</b> The toddler learns where its weight is from the pressure under its feet. That teacher is only right while the body is still: when the body tips, the pressure runs ahead of the weight. So how does a learner know when to doubt its teacher? Six answers were tried, with 3 seeds each and the balance gains frozen. Out of 192 recoveries over four sizes:</p>
  <ul>
    <li>Never doubt: 102.</li>
    <li>Doubt when the head turns: 91. When the head accelerates: 95. When the pressure under the soles shifts quickly: 92. These are worse than never doubting, even for a seed that never fell. The moments when the body moves are exactly the ones that teach it about moving.</li>
    <li>Doubt when the soles disagree with what the toddler expected (surprise): <b>122</b>, the best.</li>
    <li>A hand rule that reads the pelvis&rsquo;s true tilt: 101 overall, but the best adult (41 of 48), and the only one that rescued the seed that falls in practice.</li>
  </ul>
  <p>@@AG:fields:p-35@@ <i>why</i> the soles mislead (the body&rsquo;s acceleration) did not help, even with the true acceleration: 102. Doubting poses the sense had rarely seen did worse: 88. A control settled what can be read from all this. With no doubting and only the practice changed, the total came out at 102 three times out of three. But a single seed&rsquo;s adult score swung from 8 to 16. So the totals are evidence, and stories about one seed are not.</p>
  <p>@@AG:fields:p-36@@ <b>the toddler&rsquo;s own surprise is the only felt doubt that helps</b> (122 against 102). Doubting motion hurts, because the moments when the body moves are the ones that teach it about moving. The hand rule on the true tilt still helps the adult, but a body cannot read its true tilt. This rests on 3 seeds, so it is a lead. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1100-prediction-explain-the-soles-lie-instead-of.md">Log</a></p>
  <div class="honest"><b>Still scaffolds.</b> The centre-of-mass <i>velocity</i> read from the same map (through joint rates, or the smoothed change of the sensed position) makes the light toddler foot roll within a quarter of a body-time and the toddler falls, in every variant tried, including a trunk-frame body schema. The map reads a rolling foot as the weight moving, and the support answers with more roll: a loop with no inertia in it. So the velocity stays ideal for now. A second try (13 December, night) felt the velocity through the pressure: the weight runs away from where the feet press. With gains re-schooled around it, one toddler seed recovers 16/16 on its own senses alone, another 11/16, and the third does not learn. All lose growth (0/16 at half size and adult). Even an oracle-fitted mix of every felt cue (pressure, head accelerometer, joint rates) explains only about 88% of the lateral velocity. The toddler feels where its weight is, to a millimetre, but not how fast it moves (log 2026-12-13 02:45). The pelvis tilt, the sole loads and the support law itself are also still scaffolds. The support law&rsquo;s sums run on the shelf&rsquo;s field adders once the adders get arrows of the size they were schooled on: at input scale 2 the frozen toddler gains recover 191, 191 and 186 of 192 fresh starts from toddler to adult at &frac12;&times;&ndash;3&times; (the earlier scale left them running cold; I had blamed pulls that nearly cancel; found by the energy thread, verified here). The sense is a plain tensor, not a volume, so it has no density line. Leads, 3 seeds; logs 2026-12-12 22:04&ndash;22:50 and 2026-12-13 01:26.</div>
  <h2 id="results">@@AG:fields:h2-11@@</h2>
  <div id="resultsBody">
  <p>@@AG:fields:p-37@@</p>
  <div class="scroll"><table>
  <tr><th>Test</th><th>Exact sums</th><th>Shelf adders 1×</th><th>2×</th><th>3×</th><th>½×</th></tr>
  <tr><td>Standing, no push (3 gain seeds × 3 worlds)</td><td class="n">100%</td><td class="n" colspan="3">100% at every density 1×–3×</td><td class="n">74%</td></tr>
  <tr><td>Standing, 100–150 N shove forward</td><td class="n">100%</td><td class="n" colspan="3">86–90%</td><td class="n">11–33%</td></tr>
  <tr><td>Standing, 100–150 N shove backward</td><td class="n">0%</td><td class="n" colspan="3">0%: the ankle is at the heel, a planted foot cannot stop a backward fall</td><td class="n">0%</td></tr>
  <tr><td>Walking 10 s (commands 0, 0.4, 0.8 m/s, ±100 N shoves, marks; 3 gain seeds × 2 worlds × 7 tests)</td><td class="n">95%</td><td class="n">98%</td><td class="n">96%</td><td class="n">96%</td><td class="n">17%</td></tr>
  <tr><td>Steps alternate left, right, left</td><td class="n">always</td><td class="n" colspan="3">always (alternation 1.00)</td><td class="n">&nbsp;</td></tr>
  <tr><td>Walk to a mark 2 or 4 m away: median miss</td><td class="n">0.15 m</td><td class="n">0.38 m</td><td class="n">0.56 m</td><td class="n">0.57 m</td><td class="n">falls</td></tr>
  </table></div>
  <p><b>Against the first attempt.</b> On 12-01 no learned controller walked with alternating steps: the oscillator volume fell after 2–3 s in 3 of 3 seeds, and the net hopped or limped. Here every board stays up and alternates every step, on parts that were trained for the fruit fly and never saw a leg.</p>
  <p id="field"><b>Field adders</b> (9 December, run "field adders &frac12;x" above). The arrow adder as a field part (each adder a smooth field of points, resampled at any density) keeps the walker up at &frac12;&times;: 95&ndash;100% of fresh worlds against 19&ndash;71% for the shelf adder, and it stops nearer the mark at 2&times;&ndash;3&times; (median 0.10&ndash;0.15 m against 0.37&ndash;0.38). At 1&times; it falls a little more (5 of 105 runs against 1) and misses the mark by more (0.42 m against 0.08 on one set of worlds). The gains were tuned on the old adder, so the default stays; a gain school with field adders is the next step. (Gains s3, leg clocks, adder seeds 1&ndash;3, 2 + 3 worlds &times; 7 tests per cell; log 2026-12-09 11:29.)</p>
  <p id="effort"><b>Effort: slopes and loads</b> (9 December, runs "ramp 5°" and "down 8°" above). On a ramp the old board stalls: asked for 0.6 m/s it reaches the foot of a 3–6° ramp and marks time there (0.00–0.13 m/s), and down an 8° ramp it runs away at 1.2 m/s. A new body-layer level, the <b>effort</b> E, fixes most of that. It is a slow memory (time constant about 0.8 s) of two cues: the slope the body feels (gravity against the floor under its feet) and the speed it lacks. Uphill E rises and the board leans into the hill and steps shorter; downhill E goes negative and it leans back and steps longer, a brake. The memory is a <b>trained field cell</b> (a unit-gain low-pass, schooled alone at &frac12;&times;&ndash;3&times; density; 2 of 3 seeds meet the bar at every density, the third at 1&times;&ndash;3&times;), read through a one-number calibration probe. On fresh worlds with every adder a shelf part at 1&times;&ndash;3&times;: up 3°, 5°, 6° at 0.40&ndash;0.60, 0.44&ndash;0.57, 0.39&ndash;0.47 m/s (no effort: 0.08&ndash;0.13, 0.01, 0.00); down 8° at 0.82&ndash;0.90 m/s (no effort 1.18&ndash;1.23); falls over all ramps 31 of 432 runs against 41 with no effort (4 worlds &times; 2 loads &times; 3 seeds per cell; log 2026-12-09 effort). An 8 kg backpack (a third of the body) does not slow it: the walker gets faster with weight, and the loaded descents are where it still falls (as without effort). Steeper than about 7° is out of reach of these hips: they already push at full torque a third of the time.</p>
  <div class="honest"><b>What does not work yet.</b> Speed obeys only roughly: commanded 0, 0.4, 0.8 m/s gives about 0.07, 0.27, 0.47 m/s on 1× adders (median of 18 worlds), and the top speed is about 0.6 m/s. Some adder and density pairs carry a bias that makes the walker drift backward at every command (adder seed 3 at 2×), so it misses the mark by 2–5 m. Half density falls more often (19&ndash;71% still up, depending on the worlds and on the even port rings of 9 December). A backward shove on a standing biped needs a step it cannot yet decide to take. And the swap of stance and swing legs is still a hand rule.</div>
  <h2 id="ankle-opposition">@@AG:fields:h2-12@@</h2>
  <p>@@AG:fields:p-38@@</p>
  <p>@@AG:fields:p-39@@ <code>log/2026-12-09/</code> (biped entries), files in <code>biped/results/</code>.</p>
  </div>
</details>
</div></section>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script src="human-spatial.js"></script>
<script src="turn-reference.js"></script>
<script src="runs.js"></script>
<script>{ const t = location.hash && document.querySelector(location.hash), d = t && t.closest('details'); if (d) { d.open = true; t.scrollIntoView(); } }</script>
<script>
{
const RUNS = window.BIPED_RUNS || {}, NAMES = Object.keys(RUNS);
const cv = document.getElementById('cv'), ctx = cv.getContext('2d'), mt = document.getElementById('meter'), mx = mt.getContext('2d');
const PY = Pyro.kit(ctx), PM = Pyro.kit(mx), INK = Pyro.ink;
let cur = NAMES[0], t = 0, rate = 1, paused = false, yaw = -0.32, last = null, drag = null, camx = 0;
const sc = document.getElementById('scen');
for (const n of NAMES) { const b = document.createElement('button'); b.textContent = RUNS[n].label; b.dataset.s = n; if (n === cur) b.className = 'on'; sc.appendChild(b); }
sc.onclick = e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.s; t = 0; camx = 0; for (const x of sc.children) x.classList.toggle('on', x === b); drawMeterBg(); };
document.querySelectorAll('[data-v]').forEach(b => b.onclick = () => { rate = +b.dataset.v; document.querySelectorAll('[data-v]').forEach(x => x.classList.toggle('on', x === b)); });
document.getElementById('pause').onclick = e => { paused = !paused; e.target.classList.toggle('on', paused); };
const scrub = document.getElementById('scrub'); scrub.oninput = () => { const R = RUNS[cur]; t = scrub.value / 1000 * R.T; };
const box = document.getElementById('stageBox');
box.onpointerdown = e => { drag = [e.clientX, yaw]; box.setPointerCapture(e.pointerId); box.style.cursor = 'grabbing'; };
box.onpointermove = e => { if (drag) yaw = drag[1] + (e.clientX - drag[0]) * 0.006; };
box.onpointerup = () => { drag = null; box.style.cursor = 'grab'; };
function size(c) { const r = c.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, 2); if (c.width !== Math.round(r.width * d)) { c.width = Math.round(r.width * d); c.height = Math.round(r.height * d); } return d; }
// frame layout: 0 t, 1 comx, 2-3 top, 4-5 hip, 6-13 right knee/ankle/heel/toe (x, z), 14-21 left, 22 touchR, 23 touchL, 24 stance leg, 25 pitch, 26 v, 27 place
function fr(R, i) { const f = R.F[Math.max(0, Math.min(R.F.length - 1, i))]; return f; }
function at(R, tt) { const i = tt / R.dt, i0 = Math.floor(i), a = i - i0, f0 = fr(R, i0), f1 = fr(R, i0 + 1); return f0.map((v, k) => k >= 22 && k <= 24 ? f0[k] : v + (f1[k] - v) * a); }
function draw() {
  const R = RUNS[cur]; if (!R) return; const d = size(cv), W = cv.width, H = cv.height, f = at(R, t);
  camx += ((f[1]) - camx) * 0.08; if (t === 0) camx = f[1];
  HyperReceiver.sample(()=>[f[25]/.5,f[26]/1.6,f[27]]);
  const s = Math.min(W, H) * (R.body === 'human' ? 0.34 : 0.40), cy = Math.cos(yaw), sy = Math.sin(yaw), ox = W * 0.5, oy = H * (R.body === 'human' ? 0.72 : 0.66);
  // ramp runs: the floor bends up (or down) at R.ramp[0] by R.ramp[1] rad; the body's floor-frame points bend with it (log 2026-12-09 effort)
  const rx0 = R.ramp ? R.ramp[0] : 1e9, rth = R.ramp ? R.ramp[1] : 0, rc = Math.cos(rth), rs = Math.sin(rth);
  const bend = (x, z) => x <= rx0 ? [x, z] : [rx0 + (x - rx0) * rc - z * rs, (x - rx0) * rs + z * rc];
  const camw = bend(camx, 0);
  const P0 = (x, y, z) => [ox + ((x - camw[0]) * cy - y * sy) * s, oy + ((x - camw[0]) * sy + y * cy) * s * 0.42 - (z - camw[1]) * s];
  const P = (x, y, z) => { const b = bend(x, z); return P0(b[0], y, b[1]); };
  PY.ground(W, H, 7);
  // the floating ledge: a long slab with a crumbling, root-hung underside
  const x0 = R.x0 ?? -3, x1 = R.x1 ?? 12, wd = 0.4, th = 0.3, fz = cy > 0 ? 1 : -1;
  const pieces = R.ramp ? [[x0, rx0], [rx0, x1]] : [[x0, x1]];
  for (const [xa, xb] of pieces) {                      // one slab per piece of floor (flat, then the ramp)
    const top = [P(xa, -wd, 0), P(xb, -wd, 0), P(xb, wd, 0), P(xa, wd, 0)];
    const sideF = [P(xa, fz * wd, 0), P(xb, fz * wd, 0), P(xb, fz * wd, -th), P(xa, fz * wd, -th)];
    PY.wash(g => { sideF.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); }, 'clay', 0.28);
    for (let x = Math.ceil(xa * 4) / 4; x < xb; x += 0.25) { const h = 0.08 + 0.25 * Pyro.hn(Math.round(x * 40) + 3); const a = P(x, fz * wd, -th), b = P(x + 0.07, fz * wd, -th - h); PY.thread(a, b, { a: 0.35, sag: 2, seed: Math.round(x * 13) }); }
    PY.line([...sideF, sideF[0]], { w: 1.3, a: 0.7, seed: 31, ends: false });
    PY.wash(g => { top.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); }, R.ramp && xa === rx0 ? 'ochre' : 'moss', 0.22);
    PY.line([...top, top[0]], { w: 1.4, a: 0.8, seed: 32, ends: false });
  }
  if (R.ramp) { const q = P(rx0 + 1.2, wd + 0.1, 0); PY.label((rth > 0 ? 'up ' : 'down ') + Math.abs(rth * 180 / Math.PI).toFixed(0) + '°', q[0], q[1] + 26 * d, { size: 12 * d, a: 0.7, align: 'center' }); }
  if (R.load) { const q = P(f[2], 0, f[3]); PY.label('+' + R.load + ' kg', q[0] + 14 * d, q[1] + 6 * d, { size: 12 * d, a: 0.8 }); }
  for (let x = Math.ceil(x0); x <= x1; x++) { PY.thread(P(x, -wd, 0), P(x, wd, 0), { a: 0.22, sag: 0, seed: x + 50 }); const q = P(x, wd + 0.06, 0); if (x % 2 === 0) PY.label(x + ' m', q[0], q[1] + 14 * d, { size: 11 * d, a: 0.5, align: 'center' }); }
  // the body: far leg first, lighter
  const leg = (k, y) => { const o = 6 + 8 * k; return [[f[4], f[5]], [f[o], f[o + 1]], [f[o + 2], f[o + 3]], [f[o + 4], f[o + 5]], [f[o + 6], f[o + 7]]].map(p => P(p[0], y, p[1])); };
  const yR = -0.13, yL = 0.13, farFirst = cy * 1 > 0 ? [[0, yR], [1, yL]] : [[1, yL], [0, yR]];
  const sh = P(f[1], 0, 0); PY.smudge(sh[0], sh[1], 0.35 * s, 0.08 * s, { a: 0.25 });
  const order = (Math.cos(yaw) > 0) ? [[0, yR], [1, yL]] : [[1, yL], [0, yR]];
  const drawLeg = ([k, y], far) => { const p = leg(k, y), st = f[24] === k, touch = f[22 + k] > 0.5;
    PY.leg([p[0], p[1], p[2]], (R.body === 'human' ? 0.06 : 0.045) * s, { seed: 200 + k, a: far ? 0.55 : 0.92, wash: st ? Pyro.tint('ember', 0.35) : null });
    PY.tube([p[3], p[4]], 0.03 * s, { seed: 210 + k, a: far ? 0.6 : 0.95, knots: false, cap: false, wash: touch ? Pyro.ink(0.55) : null });
    PY.knot(p[2][0], p[2][1], 2.2 * d); };
  const arm = (r, far) => { if (f.length < 36) return; const o = 28 + 4 * r, y = r ? yL : yR, p = [P(f[o], y + (r ? 0.05 : -0.05), f[o + 1]), P(f[o + 2], y + (r ? 0.05 : -0.05), f[o + 3])];
    PY.leg(p, (R.body === 'human' ? 0.04 : 0.03) * s, { seed: 250 + r, a: far ? 0.55 : 0.92 }); PY.knot(p[1][0], p[1][1], 2.4 * d); };
  const farArm = order[0][0], nearArm = order[1][0];
  drawLeg(order[0], true); arm(farArm, true);
  const tp = P(f[2], 0, f[3]), hp = P(f[4], 0, f[5]);
  const HB = R.body === 'human' ? [0.13, 0.2, 0.1] : [0.06, 0.09, 0.075];        // torso half-width, head offset above the torso top, head radius (m)
  PY.tube([hp, tp], HB[0] * s, { seed: 220, wash: Pyro.tint('ochre', 0.3) });
  const dx = tp[0] - hp[0], dy = tp[1] - hp[1], L = Math.hypot(dx, dy) || 1; PY.ball(tp[0] + dx / L * HB[1] * s, tp[1] + dy / L * HB[1] * s, HB[2] * s, { seed: 230 });
  drawLeg(order[1], false); arm(nearArm, false);
  if (R.target != null) { const b = P(R.target, 0, 0), tp = P(R.target, 0, 0.5); PY.seg(b[0], b[1], tp[0], tp[1], { w: 1.6 * d, a: 0.9, seed: 61 }); PY.wash(g => { g.moveTo(tp[0], tp[1]); g.lineTo(tp[0] + 22 * d, tp[1] + 7 * d); g.lineTo(tp[0], tp[1] + 14 * d); g.closePath(); }, 'ember', 0.6); PY.label('mark', tp[0] + 4 * d, tp[1] - 6 * d, { size: 12 * d }); }
  if (R.push && t >= R.push[0] && t < R.push[0] + 0.35) { const m = (tp[0] + hp[0]) / 2, n = (tp[1] + hp[1]) / 2, sg = Math.sign(R.push[1]) * Math.sign(cy || 1); PY.arrow(m - sg * 0.55 * s, n, m - sg * 0.12 * s, n, { w: 2.4 * d, head: 10 * d, seed: 240 }); PY.label(Math.abs(R.push[1]) + ' N', m - sg * 0.55 * s, n - 8 * d, { size: 13 * d, align: 'center' }); }
  if (R.fellAt != null && t >= R.fellAt) PY.label('fell', tp[0], tp[1] - 22 * d, { size: 18 * d, bold: true, align: 'center' });
  document.getElementById('r1').textContent = R.label + ': ' + t.toFixed(1) + ' s, ' + (f[1] - R.F[0][1]).toFixed(2) + ' m';
  document.getElementById('r2').textContent = R.desc;
  drawMeter(R, t);
  scrub.value = Math.round(t / R.T * 1000);
}
let meterBg = null;
function drawMeterBg() { meterBg = null; }
function drawMeter(R, tt) {
  const W = mt.width, H = mt.height; PM.ground(W, H, 3);
  const X = s => 30 + (W - 40) * s / R.T, rows = [['torso lean', 25, 0.5], ['speed m/s', 26, 1.6], ['foot place (rad)', 27, 1.0]];
  if ((R.effort || R.ramp) && R.ie != null) rows.push(['effort E (up +, brake −)', R.ie + 1, 0.5]);
  const nr = rows.length;
  rows.forEach(([lab, k, rng], j) => {
    const y0 = 12 + j * (H - 18) / nr, hh = (H - 24) / nr - 6, Y = v => y0 + hh / 2 - v / rng * hh / 2;
    PM.thread([30, Y(0)], [W - 10, Y(0)], { a: 0.25, sag: 0 }); PM.label(lab, 34, y0 + 11, { size: 12, a: 0.7 });
    const pts = []; for (let i = 0; i < R.F.length; i += 2) { const f = R.F[i]; if (f[0] > tt) break; pts.push([X(f[0]), Y(Math.max(-rng, Math.min(rng, f[k])))]); }
    if (pts.length > 1) PM.line(pts, { w: 1.3, a: 0.85, seed: 70 + j, ends: false, wob: 0.3 });
    if (k === 26 && R.cmdline) { const c = []; for (let i = 0; i < R.F.length; i += 6) { const f = R.F[i]; c.push([X(f[0]), Y(Math.max(-rng, Math.min(rng, R.cmdline[Math.min(R.cmdline.length - 1, Math.round(f[0] / R.dt / 6))])))]); }
      mx.setLineDash([4, 4]); PM.line(c, { w: 1, a: 0.5, seed: 77, ends: false, wob: 0.2 }); mx.setLineDash([]); }
  });
  PM.seg(X(tt), 6, X(tt), H - 6, { w: 1, a: 0.4, seed: 90 });
}
function loop(ts) {
  const R = RUNS[cur];
  if (last != null && R && !paused) { t += Math.min(0.05, (ts - last) / 1000) * rate; if (t > R.T + 1.0) { t = 0; camx = R.F[0][1]; } }
  last = ts; if (R) { const tt = t; t = Math.min(t, R.T); draw(); t = tt; } requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
if (window.BIPED_RESULTS) document.getElementById('resultsBody').innerHTML = window.BIPED_RESULTS;
}
</script>
<script src="../style/pin.js" data-pin="#stageBox, .anatomy-figure, #turn-board"></script>
</body>
</html>
