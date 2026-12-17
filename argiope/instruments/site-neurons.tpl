<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Typed points for the volumes: inhibitory points that only quieten, a ring-wide inhibitory pool, slow inhibition. First test: a chooser ring that picks one of several near-equal options and holds it. Live ring from the trained part.">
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
.fig{position:relative;aspect-ratio:10/9;max-height:80vh;background:#ead6ab;border:1px solid var(--line);border-radius:10px;overflow:hidden}
.fig>canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.side{display:flex;flex-direction:column;gap:10px}
.row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}
button{font:inherit;font-size:16px;color:var(--ink);background:var(--panel);border:1.5px solid var(--ink);border-radius:8px;min-height:44px;padding:6px 14px;cursor:pointer}
button:hover{background:var(--bg)}
button:focus-visible,input:focus-visible{outline:3px solid var(--ember);outline-offset:2px}
button.on{background:var(--ink);color:var(--bg)}
input[type=range]{accent-color:var(--ember);width:100%}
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
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-bench.js"></script>
</head>
<body>
<section class="band">
<div class="wrap">
  <h1>@@AG:fields:h1@@</h1>
  <p class="lede">@@AG:fields:p@@ <b>tag</b> some of its points with a type, and the school still learns everything else. Untyped points stay the default; a type stays only where it earns its place. The first type is <b>inhibition</b>, and its first job is the skill no school had made: <b>choosing</b> one of several near-equal options.</p>
  <div class="stage">
    <div class="fig" id="stageBox"><canvas id="cv" aria-label="The trained chooser ring seen from above: 16 columns of points at their learned places (small washes = excitatory points, ringed plum dots = inhibitory points), the options as a wavy thread outside, each column's read-out as a burnt tick inside, and the ring's arrow from the centre."></canvas></div>
    <div class="side">
      <div data-material="Chooser ring">Hold two options steady, then release them.</div>
      <h3>@@AG:fields:h3@@</h3>
      <div class="row"><button id="sTwo">@@AG:fields:button@@</button><button id="sThree">@@AG:fields:button-2@@</button><button id="sRand">@@AG:fields:button-3@@</button><button id="rel">@@AG:fields:button-4@@</button></div>
      <div class="row"><button id="flick" class="on">@@AG:fields:button-5@@</button><button id="noise">@@AG:fields:button-6@@</button><button id="auto" class="on">@@AG:fields:button-7@@</button></div>
      <div class="row"><span>Density</span><button data-d="0" class="on">@@AG:fields:button-8@@</button><button data-d="1">@@AG:fields:button-9@@</button></div>
      <div class="row"><span>Speed</span><button data-v="1" class="on">@@AG:fields:button-10@@</button><button data-v="0.25">@@AG:fields:button-11@@</button><button data-v="4">@@AG:fields:button-12@@</button><button id="pause">@@AG:fields:button-13@@</button></div>
      <div class="readout"><div class="big" id="r1"></div><div class="note" id="r2"></div></div>
      <p class="note">@@AG:fields:p-2@@ <b>flicker</b> on, every option's height is redrawn within ±8% every 4 ticks, as in school, so near-equal options keep swapping first place. Inside, every point of the volume sits at its learned place: small washes are excitatory points (ember = up, ash = down), ringed plum dots are inhibitory points, darker when firing. The burnt ticks are each column's read-out and the arrow is the ring's answer. "Pool" is the ring-wide inhibition. This is part <code>chooser_i4pool_colsum_wta_s1_cont_cont_set4_cont_more</code>, the best of the runs (picks 0.88 of tie scenes, holds 0.51), rebuilt in JavaScript from its exported numbers; it matches Python's run to 3·10⁻⁵.</p>
    </div>
  </div>
</div>
</section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2@@</h2>
  <ul>
    <li><b>Inhibitory sign.</b> 4 of a part's 16 points are inhibitory. Their rate is never negative, and what they send never excites (Dale's law). They reach the rest in one of two ways: <b>local</b>, a learned bump of distance, negated, averaged like every link; or <b>pool</b>, a ring-wide inhibitory net that every point hears, scaled by its own learned gain.</li>
    <li><b>Slow time constant.</b> Inhibitory points can leak three times slower than the rest (hysteresis, in theory).</li>
    <li><b>Density-safe.</b> The pool is the sum over columns of each column's <i>mean</i> inhibitory rate: the same at any density, and it counts how many options are lit, at any ring size. Every link is still divided by density (the owner's rule).</li>
  </ul>
  <h2 id="results">@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-3@@<code>neurons/chooser_school.py</code>): 3 scenes of 30 ticks of options then 10 ticks of nothing. 1–5 options; in 60% of scenes the top 2–3 are within 5%, and every height flickers ±8% every 4 ticks. Target: from tick 8, a bump on any one of the best options, the <i>same one</i> to the end; nothing after release. Rings of 12–20 columns, density ½×–3×, 3,000 steps. Scored on 288 fresh scenes (130 with ties) at 16 columns.</p>
  <div class="scroll"><table>
  <tr><th>Ring (seeds)</th><th class="n">Picks one, on ties</th><th class="n">Holds it every tick from 8, on ties</th></tr>
  <tr><td>copy the field (reference)</td><td class="n">0.26</td><td class="n">0.16</td></tr>
  <tr><td>argmax every tick (reference)</td><td class="n">0.67</td><td class="n">0.22</td></tr>
  <tr><td>argmax with hysteresis (the hand rule)</td><td class="n">1.00</td><td class="n">0.97</td></tr>
  <tr><td>untyped ring (1); the old CHOOSE rings (4, an easier school with no flicker)</td><td class="n">0.01; 0.17–0.29</td><td class="n">0.00; –</td></tr>
  <tr><td>inhibitory, local / pool / slow pool, from a random start (7 runs over two versions)</td><td class="n">0.25–0.29</td><td class="n">0.13–0.20</td></tr>
  <tr><td>untyped, from the hand winner-take-all start (1)</td><td class="n">0.23</td><td class="n">0.17</td></tr>
  <tr><td>inhibitory pool, hand winner-take-all start, untrained</td><td class="n">0.34</td><td class="n">0.14</td></tr>
  <tr><td><b>inhibitory pool, from that start, trained</b> (3)</td><td class="n"><b>0.74</b>, 0.28, 0.24</td><td class="n">0.33, 0.22, 0.20</td></tr>
  <tr><td>… best seed trained 3,000 steps more</td><td class="n"><b>0.82</b></td><td class="n">0.35</td></tr>
  <tr><td>… slow inhibition (3)</td><td class="n">0.55, 0.51, 0.25</td><td class="n">0.17, 0.15, 0.20</td></tr>
  <tr><td>… smaller learning rate (3)</td><td class="n">0.28, 0.21, 0.27</td><td class="n">0.12, 0.20, 0.09</td></tr>
  <tr><td>… flicker grown in over 1,500 steps (pick first, then hold) (3)</td><td class="n">0.67, 0.67, 0.31</td><td class="n">0.28, 0.26, 0.08</td></tr>
  <tr><td>… its seed 2 trained 3,000 steps more</td><td class="n"><b>0.83</b></td><td class="n">0.35</td></tr>
  <tr><td>both lineages trained again, scored from tick 4 (test still from tick 8)</td><td class="n">0.85, 0.85</td><td class="n">0.45, 0.46</td></tr>
  <tr><td>… and 3,000 steps more</td><td class="n"><b>0.88</b>, 0.86</td><td class="n"><b>0.51</b>, 0.45</td></tr>
  <tr><td>fresh seeds 4, 5 with the flicker curriculum, scored from tick 4</td><td class="n">0.25, 0.65</td><td class="n">0.18, 0.30</td></tr>
  </table></div>
  <p class="note">@@AG:fields:p-4@@</p>
  <div class="honest"><b>What holds and what does not.</b> Inhibitory points are needed: the same start without them fails (0.23), and every untyped ring failed. But the school does not find the chooser from a random start (0 of 4 arms); it needs a hand-set winner-take-all start (strong self-excitation, the pool), and then 1 of 3 seeds keeps it. Growing the flicker in slowly (pick first, then hold) makes it 2 of 3, and continuing the good seed of each recipe gives two lineages at 0.82–0.83. The <b>hold bar (0.8) is missed by every run</b>. The reason is speed, not switching: half the tie scenes have not settled by tick 8; counted from tick 20 the best part holds 0.75 of them. That count was made after seeing the results.</div>
  <h2 id="dial">@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-5@@ <i>which</i> option is chosen (the option nearest the answer), a measure chosen after the results above, because the dial rests on a 30° grid and because it is what holding a choice means. Tie scenes only (130), ±8% flicker every 4 ticks:</p>
  <div class="scroll"><table>
  <tr><th>Who answers</th><th class="n">Keeps the same option from tick 12 (30-tick holds)</th><th class="n">from tick 16, 120-tick holds</th></tr>
  <tr><td><b>chooser alone</b> (2 lineages; ½× / 1× / 2× / 3×)</td><td class="n"><b>0.83–0.89</b></td><td class="n"><b>0.83–0.91</b></td></tr>
  <tr><td>chooser → dial</td><td class="n">0.45–0.58</td><td class="n">0.54–0.63</td></tr>
  </table></div>
  <div class="honest"><b>What this changes.</b> The strict hold above (the arrow within half a column on every tick from tick 8) is still missed. But the ring keeps the <i>same option</i> through the flicker in 83–91% of tie scenes once it has settled, for four times the trained hold, at ½×–3×: the strict test was mostly measuring the arrow's wobble inside its option. The dial makes it worse here: it turns one slice per tick and its coarse grid sits between close options. It suits a few fixed, far-apart options, as in the decision meadow.</div>
  <h2 id="spider">@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-6@@</p>
  <div class="scroll"><table>
  <tr><th>Who picks the next radius</th><th class="n">Radii (median, 1× / 2×)</th><th class="n">Gap unevenness (median cv)</th></tr>
  <tr><td>hand rule</td><td class="n">16</td><td class="n">0.07</td></tr>
  <tr><td>gap ring + a plain argmax (reference)</td><td class="n">17 / 17</td><td class="n">0.27 / 0.29</td></tr>
  <tr><td>gap ring alone</td><td class="n">31 / 34</td><td class="n">0.71 / 0.91</td></tr>
  <tr><td>gap ring + chooser (two lineages)</td><td class="n">37–42 / 30–34</td><td class="n">0.89–0.99 / 0.72–0.89</td></tr>
  <tr><td>gap ring + chooser taught wide and faint options (two lineages)</td><td class="n">29–31 / 27–30</td><td class="n">0.81–0.82 / 0.74–0.76</td></tr>
  </table></div>
  <div class="honest"><b>The chooser does not help the spider yet.</b> The gap ring's field is fine: a plain argmax on it builds almost the hand web. The chooser fails for three reasons found here: the spider's options are wide (a 90° gap spans four columns) and faint late in the web (narrow gaps), neither of which the school showed it; and it picks a lesser option in 10–15% of scenes, which a web of 16 radii in a row cannot absorb. Teaching wide and faint options helped on its own test (ties 0.70–0.74, the hand hysteresis rule 0.74) and a little in the web, but cost the narrow test and ½× density.</div>
  <h2>@@AG:fields:h2-5@@</h2>
  <p>@@AG:fields:p-7@@</p>
  <p>@@AG:fields:p-8@@ <i>weaker</i>. Inhibitory points now hear <b>rates</b> (a quiet point is silent, not negative), and the pool sums over columns rather than averaging over the ring (one winner among 32 columns would otherwise be a 32nd of the inhibition).</p>
  <h2>@@AG:fields:h2-6@@</h2>
  <ul><li><b>Hold</b>: the strict measure reached 0.51 (bar 0.8); by which option is kept, 0.83–0.91 once settled.</li>
  <li><b>Pick the best, not any good one</b>: for the spider the chooser must be as sure as an argmax when one option is clearly widest, and handle wide, faint options at every density.</li>
  <li>Try the part where choosing is needed: the spider's gap pick and the antennae's commit; the decision thread's selector; the memory bit's set and reset.</li>
  <li>The next types: adaptation (release without a reset), pacemakers, modulatory gain (<a href="https://github.com/trbremm/creepy-crawlers/blob/main/neurons/PLAN.md">plan</a>).</li></ul>
</div></section>
<script src="../style/pyro.js"></script>
<script src="engine.js"></script>
<script src="ring.js"></script>
<script src="chooser.js"></script>
<script src="../style/pin.js" data-pin="#stageBox"></script>
</body>
</html>
