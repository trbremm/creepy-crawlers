<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Links that read and write in one act: a fast schooled weight plus a slow trace written by the link's own traffic. First test: habituation on a touch ring. Live ring from the trained part.">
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
  <p class="lede">@@AG:fields:p@@ <b>reads</b>: activity flows through a frozen weight, and anything to remember is written by a separate piece (the memory bit, the counter, the Turing machine's write beat).</p>
<details class="cc-fold"><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-2@@ <b>fast</b> part the school trained (frozen) times a <b>slow trace</b> that the link's own traffic writes and that fades back. The rule is five numbers, and those are schooled too. First test: <b>habituation</b>, rung 2 of the cognition backlog: stop startling at a harmless touch that keeps coming, still startle at a new one, and recover after a rest.</p></details>
  <div class="stage">
    <div class="fig" id="stageBox"><canvas id="cv" aria-label="The trained habituating ring seen from above: 16 columns of points at their learned places, two bead rings outside showing the strength of each column's input links for the two kinds of touch, a finger arrow where the touch lands, each column's startle as a burnt tick inside, and a bar chart of the startle per tap along the bottom."></canvas></div>
    <div class="side">
      <div data-material="Touch ring">Try a repeated puff, then a prod.</div>
      <h3>@@AG:fields:h3@@</h3>
      <p class="note">@@AG:fields:p-3@@</p>
      <div class="row"><span>Kind</span><button data-k="0" class="on">@@AG:fields:button@@</button><button data-k="1">@@AG:fields:button-2@@</button></div>
      <div class="row"><button id="keep" class="on">@@AG:fields:button-3@@</button><button id="once">@@AG:fields:button-4@@</button><button id="move">@@AG:fields:button-5@@</button><button id="reset">@@AG:fields:button-6@@</button></div>
      <div class="row"><span>Gap</span><button data-g="4">@@AG:fields:button-7@@</button><button data-g="7" class="on">@@AG:fields:button-8@@</button><button data-g="14">@@AG:fields:button-9@@</button></div>
      <div class="row"><span>Rule</span><button data-r="hand curve" class="on">@@AG:fields:button-10@@</button><button data-r="short twigs">@@AG:fields:button-11@@</button><button data-r="long twigs">@@AG:fields:button-12@@</button></div>
      <div class="row"><span>Density</span><button data-d="0" class="on">@@AG:fields:button-13@@</button><button data-d="1">@@AG:fields:button-14@@</button></div>
      <div class="row"><span>Speed</span><button data-v="1" class="on">@@AG:fields:button-15@@</button><button data-v="0.25">@@AG:fields:button-16@@</button><button data-v="4">@@AG:fields:button-17@@</button><button id="pause">@@AG:fields:button-18@@</button></div>
      <div class="readout"><div class="big" id="r1"></div><div class="note" id="r2"></div></div>
      <p class="note">@@AG:fields:p-4@@ <code>habit_links_on_startle_s3_s3</code> rebuilt in JavaScript from its exported numbers; it matches Python's run to 1.4·10⁻⁶.</p>
    </div>
  </div>
</div>
</section>
<section class="band"><div class="wrap" style="max-width:900px">
  <h2>@@AG:fields:h2@@</h2>
  <p><code>w_eff = w · (1 + tanh s)</code>, where <code>w</code> is the schooled weight (frozen on the shelf) and <code>s</code> the trace. After every tick each link writes its own trace from what it carried (<i>pre</i>) and how its listener fired (<i>post</i>):</p>
  <p><code>s ← (1 − λ) s + η (a·pre·post + b·pre + c·post)</code></p>
  <p>@@AG:fields:p-5@@ <b>a</b> Hebbian (+) or anti-Hebbian (−), <b>b</b> use alone (− = depression, + = facilitation), <b>c</b> listener alone, <b>η</b> how fast it writes, <b>λ</b> how fast it forgets. A link sees only its own pre and post, so the rule is local; and the trace multiplies a link that is already averaged over density, so copies of a point carry the same trace at any density. For habituation the rule sits on the <b>input links</b> (sensor → point), as in the sea slug's gill reflex, where the sensory synapse tires with use. The same rule can sit on the links between points (<code>RecTrace</code> in <code>neurons/plastic.py</code>) for association, the "tired of this action" switch and a head that marks where it has been.</p>
  <h2 id="results">@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-6@@<code>neurons/habit_school.py</code>): a ring of columns with two kinds of touch (puff, prod). A stream of 3-tick touches of 2–3 stimuli (kind, place), the main one most often, sometimes a 40–80 tick rest. Teacher: each (kind, place) keeps a count that grows by one per touch and fades over 50 ticks; the target startle is exp(−count/2). Two schools that stack: <b>startle</b> (the part learns to report any touch, height 1, no plasticity; frozen), then <b>rule</b> (only the plasticity constants learn). Density ½×–3× with jitter, rings of 12 and 16 columns.</p>
  <p>@@AG:fields:p-7@@</p>
  <div class="scroll"><table id="restab">
  <tr><th>Ring (seeds)</th><th class="n">10th / 1st</th><th class="n">other kind</th><th class="n">other place</th><th class="n">after rest</th><th class="n">probes passed</th></tr>
  <tr><td>frozen startle part, no plasticity (3)</td><td class="n">0.99–1.01</td><td class="n">0.99–1.00</td><td class="n">0.98–1.03</td><td class="n">1.00</td><td class="n">0/24</td></tr>
<tr><td><b>startle part frozen + plastic input links</b> (5 schooled numbers) (3)</td><td class="n">0.16–0.19</td><td class="n">0.90–0.94</td><td class="n">0.89–0.97</td><td class="n">0.71–0.75</td><td class="n">24/24</td></tr>
<tr><td>startle part frozen + adapting points (3 schooled numbers) (3)</td><td class="n">0.96–0.99</td><td class="n">0.97–1.00</td><td class="n">0.96–1.02</td><td class="n">0.97–1.00</td><td class="n">0/24</td></tr>
<tr><td>… taught one kind only (1)</td><td class="n">0.96–0.97</td><td class="n">0.97–0.97</td><td class="n">0.96–1.01</td><td class="n">0.97–0.98</td><td class="n">0/8</td></tr>
<tr><td>part + plastic links trained together (3)</td><td class="n">0.16–0.21</td><td class="n">0.92–0.96</td><td class="n">0.92–0.96</td><td class="n">0.70–0.77</td><td class="n">24/24</td></tr>
<tr><td>part + adapting points trained together (1)</td><td class="n">0.94–0.95</td><td class="n">0.94–0.96</td><td class="n">0.91–1.08</td><td class="n">0.96–0.97</td><td class="n">0/8</td></tr>
  <tr><td>startle part + hand-set adapting points, η 0.05, g 2 (2 parts; a third goes negative)</td><td class="n">0.20–0.26</td><td class="n">0.25–0.32</td><td class="n">0.39–0.50</td><td class="n">0.38–0.50</td><td class="n">0/2</td></tr>
  </table></div>
  <p class="note">@@AG:fields:p-8@@</p>
<div class="honest"><b>What holds and what does not.</b> Plastic input links habituate in every run: 6 of 6 (3 stacked on the frozen startle part, 3 trained together with the part), at every density from ½× to 3× and at 24 columns (trained on 12 and 16), 48 of 48 probe settings. All six runs learned nearly the same rule: use-dependent depression (b −0.8 to −1.3) plus anti-Hebbian depression (a −0.2 to −1.6), almost no listener term (c ≈ −0.05), and a recovery time of 52–62 ticks (the teacher's is 50). Stacking costs nothing: the five numbers learn in 600 steps on top of a frozen part.<br><br>
The control did not fail the way I predicted. I expected adapting points (a neuron that tires) to habituate but to tire for both kinds of touch. Schooled, they do not habituate at all (0 of 32 probe settings, 5 runs): the school turns the fatigue nearly off. Hand-set fatigue strong enough to habituate (10th touch 0.20–0.26) also kills the startle to the <i>other</i> kind (0.25–0.32) and spreads: other places (0.39–0.50) and recovery (0.38–0.50) suffer too, because points that rest above silence tire as well. So a tired neuron cannot tell which input tired it; a tired link can. That is the reason for putting the memory in the link.<br><br>
Caveats: this is the easiest place for the rule (sensor links, where depression alone is enough), and the teacher's curve is hand-written. Nothing here yet tests links between points, association, or a real creature.</div>
  <h2 id="world">@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-9@@<code>neurons/habit_world.py</code>). Touches come from two hidden kinds of source: <b>twigs</b>, harmless, which sit at one place for a while and touch again and again, and <b>predators</b>, which touch once at a fresh place and bite unless the bug startles. The only teacher is the price of mistakes: a bite costs 6, a startle at a twig costs 1 (scored as a proper scoring rule, so the best startle is the chance that this touch is a predator). The same frozen startle part; only the five rule numbers learn. Two worlds: twigs that stay about 30 ticks, and twigs that stay about 300.</p>
  <div class="scroll"><table>
  <tr><th>Who decides how much to startle</th><th class="n">cost per touch, short-twig world</th><th class="n">cost per touch, long-twig world</th><th class="n">predators missed (short / long)</th></tr>
  <tr><td>always startle</td><td class="n">0.87–0.89</td><td class="n">0.87–0.88</td><td class="n">0.00 / 0.00</td></tr>
<tr><td>never startle</td><td class="n">0.65–0.76</td><td class="n">0.72–0.78</td><td class="n">1.00 / 1.00</td></tr>
<tr><td>frozen part, no plasticity</td><td class="n">0.76–0.81</td><td class="n">0.75–0.82</td><td class="n">0.00 / 0.00</td></tr>
<tr><td>rule from the hand curve (rung 2)</td><td class="n">0.39–0.42</td><td class="n">0.26–0.28</td><td class="n">0.02 / 0.04–0.07</td></tr>
<tr><td><b>rule schooled in the short-twig world</b></td><td class="n">0.28–0.29</td><td class="n">0.20–0.24</td><td class="n">0.08–0.11 / 0.10–0.18</td></tr>
<tr><td><b>rule schooled in the long-twig world</b></td><td class="n">0.32–0.36</td><td class="n">0.15–0.18</td><td class="n">0.10–0.16 / 0.09–0.16</td></tr>
<tr><td>rule schooled with bites priced like startles (round 1)</td><td class="n">0.65–0.75</td><td class="n">0.71–0.78</td><td class="n">1.00 / 1.00</td></tr>
</table></div>
  <p class="note">@@AG:fields:p-10@@</p>
  <ul>
  <li><b>The rule follows the world.</b> Schooled where twigs stay 30 ticks, the links recover in 18–20 ticks (3 seeds); where twigs stay 300, in 58–72 ticks (3 seeds). Nobody wrote either number.</li>
  <li><b>Each rule is cheapest at home</b>, in 3 of 3 seeds, and both beat the hand-curve rule there by 30–40%.</li>
  <li><b>It follows the prices.</b> Bites at 3×, 6×, 12× the price of a startle (short twigs, 1 seed each at 3× and 12×): predators missed 56%, 8–11%, 4%.</li>
  <li>The rule changed shape: the same use-dependent depression, but faster (η 0.20–0.29), and the listener term turned positive. After the ring has habituated, a new kind or place now gets a <i>bigger</i> startle than the first touch (1.1–1.5×): something like sensitisation, which nobody asked for.</li>
  </ul>
  <div class="honest"><b>What failed first.</b> With bites priced like startles, all 4 runs learned to switch the startle off: predators were only 13% of touches, so never startling was nearly cheapest, and the school found that corner. A bite must cost about as much as all the startles it is worth (here 6×) before habituating pays. The prices are still a choice made by hand; the curve no longer is. The toy's "Rule" buttons switch between the hand-curve rule and the two world rules (seed 3, same frozen part).</div>
  <h2>@@AG:fields:h2-4@@</h2>
  <ul>
  <li>Put the same rule on links between points: association (cue then food, rung 5), the "tired of this action" switch for the reverse thread, a head that marks where it has been.</li>
  <li>The reverse thread now reuses the habit part for its "tired of this action" switch.</li>
  <li>Harmful versus harmless: a second drive (a modulatory point) that turns depression into facilitation (sensitisation).</li>
  <li>Use it in a creature: a bug that stops flinching at a twig that keeps brushing its antenna, but still flinches at a new one.</li>
  </ul>
</div></section>
<script src="../style/pyro.js"></script>
<script src="engine.js"></script>
<script src="ring.js"></script>
<script src="habit.js"></script>
<script src="../style/pin.js" data-pin="#stageBox"></script>
</body>
</html>
