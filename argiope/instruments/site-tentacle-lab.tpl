<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
/* VOICE: field notes; short labels. IDEA: a tentacle hanging from a cave roof, run live in MuJoCo, feeding on drifting objects; drawn like the owner's pyrography board (burnt lines, stipple, hatching), pinned at the top while the settings scroll.
   PICTURE: sepia ink on cream; the tentacle tapered, suckers as rust dots. COLOUR: paper, ink, one rust accent, one moss for prey.
   TYPE: Georgia title, system text. LAYOUT: drawing, dashboard row, ladder, controls, notes. */
:root{color-scheme:light dark;--bg:light-dark(#f3efe6,#16130f);--panel:light-dark(#fbf8f1,#211c16);--ink:light-dark(#2b1d12,#efe4d2);--mute:light-dark(#54432f,#d3c3aa);--line:light-dark(#ddd2bf,#3a3128);--acc:light-dark(#a4431c,#e08a5c)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
*{box-sizing:border-box;min-width:0}
html,body{height:100%;overflow:hidden}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;overflow-x:clip}
.wrap{max-width:980px;margin:0 auto;height:100dvh;display:flex;flex-direction:column;padding:clamp(8px,2vw,16px) max(3vw,10px) 0}
.stage{flex:0 0 auto}
.dash{flex:1 1 auto;overflow-y:auto;overscroll-behavior:contain;-webkit-overflow-scrolling:touch;padding:8px 0 28px;border-top:1px solid var(--line)}
.tankwrap{width:min(100%,calc(58dvh * 1.6));margin:0 auto}
#status{font-size:14px;margin:4px 0 6px}
h1{font:600 clamp(20px,3vw,28px)/1.1 Georgia,serif;margin:0 0 6px}
h2{font:600 18px Georgia,serif;margin:16px 0 4px}
p{margin:0 0 10px;max-width:72ch}.mute{color:var(--mute)}
#cave{display:block;width:100%;aspect-ratio:16/10;border-radius:10px;border:1px solid var(--line);background:#ead6ab;touch-action:none;cursor:grab}
.hud{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:8px 0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:6px 8px;min-height:78px;font-size:12px;color:var(--mute)}
.card .ct{display:block;color:var(--ink);opacity:.85;font:600 11px system-ui;letter-spacing:.06em;text-transform:uppercase}
.card b{display:block;font-size:20px;color:var(--ink);font-variant-numeric:tabular-nums}
@media(max-width:560px){.hud{grid-template-columns:repeat(2,minmax(0,1fr))}}
.ladder{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;margin:4px 0 8px}
.rung{border:1px solid var(--line);border-radius:10px;padding:5px 8px;font-size:13px;background:var(--panel);color:var(--mute)}
.rung b{display:block;color:var(--ink);font-size:14px}
.rung.on{border-color:var(--acc);box-shadow:inset 0 0 0 2px var(--acc)}
.rung .who{font-size:11px}
.dream{border:1px dashed var(--acc);border-radius:10px;padding:6px 10px;margin:0 0 6px;font-size:14px;color:var(--mute)}.dream b{color:var(--ink)}
.row{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0}
button{font:600 15px system-ui;min-height:44px;padding:0 14px;border-radius:22px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}
button[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
button:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.lab{font-size:13px;color:var(--mute);margin-right:4px;min-width:64px}
table{border-collapse:collapse;font-size:14px;margin:6px 0 12px;width:100%}td,th{border-bottom:1px solid var(--line);padding:4px 6px;text-align:right}td:first-child,th:first-child{text-align:left}
th{font-weight:600}
.scroll{overflow-x:auto}
details{margin-top:10px}summary{cursor:pointer;min-height:44px;display:flex;align-items:center}
.bad{color:light-dark(#a4431c,#f0997b)!important}
.train{border:1px dashed var(--acc);border-radius:10px;padding:8px 10px;margin:4px 0 8px;font-size:14px;color:var(--mute)}.train b{color:var(--ink)}
#bend-replay{display:block;width:100%;height:auto;max-height:34dvh;object-fit:contain;position:sticky;top:0;border-radius:10px;z-index:1}
#loaded-patch-plot{display:block;width:100%;height:auto;border-radius:10px}
#spark{display:block;width:100%;height:70px;margin-top:6px}
.knobs td,.knobs th{font-variant-numeric:tabular-nums}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>

<style>html,body{height:auto;overflow:auto}main{max-width:800px;margin:auto;padding:20px}canvas{max-width:100%}</style>
<main> <a href="./">Play Ink tentacle</a>
<h1>@@AG:fields:h1@@</h1><p>@@AG:fields:p@@</p>
  <details id="bend-completion">
    <summary>@@AG:fields:summary@@</summary>
    <p>@@AG:fields:p-2@@</p>
    <div class="row"><label for="bend-fixture">@@AG:fields:label@@</label>
      <select id="bend-fixture"><option value="clear">@@AG:fields:option@@</option><option value="wall">@@AG:fields:option-2@@</option></select>
      <label for="bend-time">@@AG:fields:label-2@@</label><input id="bend-time" type="range" min="0" max="147" value="@@AG:initial:bend-time@@">
      <button id="bend-play" type="button">@@AG:fields:button@@</button>
    </div>
    <canvas id="bend-replay" width="720" height="300" aria-label="Two matched tentacle bend recordings, rolling history on the left and held completion on the right"></canvas>
    <p class="mute" id="bend-reading" aria-live="polite"></p>
  </details>
  <h2 id="buffered-wrap">@@AG:fields:h2@@</h2>
  <p>@@AG:fields:p-3@@ <a href="#capsule-feeding">deformable capsule comparison</a> shows how contact changes in the spatial feeding game.</p>
  <section id="loaded-patch">
    <h3>@@AG:fields:h3@@</h3>
    <p>@@AG:fields:p-4@@</p>
    <p>@@AG:fields:p-5@@</p>
    <fieldset id="loaded-patch-controls" disabled>
      <legend>Compare a matched pair</legend>
      <div class="row"><label for="loaded-patch-pair">@@AG:fields:label-3@@</label><select id="loaded-patch-pair"></select></div>
      <div class="row"><label for="loaded-patch-tick">@@AG:fields:label-4@@</label>
        <input id="loaded-patch-tick" type="range" min="0" max="0" value="@@AG:initial:loaded-patch-tick@@">
        <button id="loaded-patch-first" type="button">@@AG:fields:button-2@@</button>
        <button id="loaded-patch-peak" type="button">@@AG:fields:button-3@@</button>
      </div>
    </fieldset>
    <p>@@AG:fields:p-6@@</p>
    <canvas id="loaded-patch-plot" width="640" height="306" role="img" aria-label="Applied history, signed touch field and signed bend command" aria-describedby="loaded-patch-sample"></canvas>
    <p id="loaded-patch-sample" role="status">@@AG:fields:p-7@@</p>
    <div class="scroll"><table>
      <caption id="loaded-patch-demand">First free patch payments and final hold</caption>
      <thead><tr><th scope="col">History placed at</th><th scope="col">Loaded patch grant</th><th scope="col">Quiet patch grant</th><th scope="col">Final outcome</th></tr></thead>
      <tbody id="loaded-patch-outcomes"></tbody>
    </table></div>
    <p><a href="../energy/results/bolt_loaded_patch.json.gz">Download the full loaded-patch traces</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/886d8f3a1e64b9b28fda329b2f5002f5fc603a8a/log/2026-12-11/2353-conditioning-the-loaded-patch-changes-bend-and.md">Loaded-patch experiment notes</a></p>
    <p><strong>Separate contact-loss replay.</strong> On fixed inputs from 12 archived spatial slips, the native touch cue requested a regrasp 20 ms sooner than the existing scaffold. Zero slips offered a qualifying window of three consecutive samples within 20 mm, even when the scorer started at physical loss. <a href="https://github.com/trbremm/creepy-crawlers/blob/42a24daac4ced41bc00eb283015b4105172e6de8/log/2026-12-12/0042-native-touch-saved-one-regrasp-tick-without.md">Contact-loss study</a></p>
    <p id="fish-wrap-renewal"><strong>Pressure moving along a live fish grip.</strong> In 36 matched one-fish worlds with four spatial arms, the local pressure rule requested renewal during four of five maintained grips and gave no advance warning of the two stock contact gaps. Giving the bend cell a fresh skin reading changed the live outcome from five mouth deliveries to four and from four carry timeouts to five, despite adding 300 contact ticks. On fixed pressure inputs, one contact-loss window matched a maintained grip at similar pressure and acquisition age. Neither requested renewal in that window. The two gaps occurred on the same fish.</p>
  </section>
  <h2 id="spatial-feeding">@@AG:fields:h2-2@@</h2>
  <p>@@AG:fields:p-8@@ <b>Nudge arms</b> to perturb the joints and <b>Planar body</b> to compare with the earlier mechanics.</p>
  <p>@@AG:fields:p-9@@</p>
  <p>@@AG:fields:p-10@@</p>
  <p>@@AG:fields:p-11@@</p>
  <h3 id="twist-school">@@AG:fields:h3-2@@</h3>
  <p>@@AG:fields:p-12@@</p>
  <p>@@AG:fields:p-13@@ <b>Track prey bearing</b> under <b>Twist muscles</b>. The marks show the radial face of each outer section. A darker mark shows which section is tracking a held object. The existing suckers still act through the original MuJoCo adhesion model.</p>
  <p>@@AG:fields:p-14@@</p>
  <h3 id="shear-compliance">@@AG:fields:h3-3@@</h3>
  <p>@@AG:fields:p-15@@ <b>Joint compliance → Compliant sections</b> to let the outer sections shift sideways under load. Two damped springs at each outer joint bring the sections back into line. Peak joint shift shows the largest sideways displacement measured in the game. Each capsule keeps its shape. The <a href="capsule-shear.html">volume-preserving capsule shear bench</a> lets you deform a capsule itself.</p>
  <p>@@AG:fields:p-16@@</p>
  <h3 id="capsule-feeding">@@AG:fields:h3-4@@</h3>
  <p>@@AG:fields:p-17@@ <b>Capsule shear → Volume-preserving shear</b> to deform the outer capsules under contact load. The bands in the 3-D view follow the material as it shears. MuJoCo uses a rounded collision proxy with the same volume and a centreline that follows the deformation. The existing suckers grip through contacts with that proxy.</p>
  <p>@@AG:fields:p-18@@<sup>−16</sup>.</p>
  <table>
    <caption>Three matched 24-second games per mode</caption>
    <thead><tr><th scope="col">Body and controller</th><th scope="col">Between-arm contact</th><th scope="col">Reflex pulses</th><th scope="col">Deliveries</th></tr></thead>
    <tbody>
      <tr><th scope="row">Planar</th><td>69.86 s</td><td>0</td><td>14 / 24</td></tr>
      <tr><th scope="row">Spatial, depth servo</th><td>5.50 s</td><td>0</td><td>5 / 24</td></tr>
      <tr><th scope="row">Spatial, schooled reflex</th><td>11.84 s</td><td>834</td><td>1 / 24</td></tr>
      <tr><th scope="row">Spatial, capacitor and reflex</th><td>8.46 s</td><td>500</td><td>6 / 24</td></tr>
    </tbody>
  </table>
  <section id="another-way-replay">
    <h2>@@AG:fields:h2-3@@</h2>
    <p>@@AG:fields:p-19@@</p>
    <p>@@AG:fields:p-20@@</p>
    <label>@@AG:fields:label-5@@ <select data-case></select></label>
    <label>@@AG:fields:label-6@@ <input data-time type="range" min="0" max="0" value="@@AG:initial:range@@" step="1"></label>
    <p><output data-reading aria-live="polite">Loading recordings…</output></p>
    <p>@@AG:fields:p-21@@ <a href="../bolt/senses.html#bolt-evidence">Compare BOLT evidence memories</a>.</p>
  </section>
  <h2 id="tissue-topology">@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-22@@</p>
  <div class="row"><label for="tissue-event">@@AG:fields:label-7@@</label>
    <select id="tissue-event"><option value="self_object">@@AG:fields:option-3@@</option><option value="between_object">@@AG:fields:option-4@@</option></select>
    <label for="tissue-time">@@AG:fields:label-8@@</label><input id="tissue-time" type="range" min="1" max="64" value="@@AG:initial:tissue-time@@">
  </div>
  <canvas id="tissue-plot" width="716" height="322" role="img" aria-label="Three tissue response maps by arm and patch, comparing continuous, seamed and rewired tissue"></canvas>
  <p id="tissue-reading" aria-live="polite">@@AG:fields:p-23@@</p>
  <h3 id="tissue-feedback">@@AG:fields:h3-5@@</h3>
  <p>@@AG:fields:p-24@@</p>
  <h3 id="reflex-cascade">@@AG:fields:h3-6@@</h3>
  <p>@@AG:fields:p-25@@</p>
  <div class="row"><label for="cascade-scene">@@AG:fields:label-9@@</label><select id="cascade-scene"></select>
    <label for="cascade-layout">@@AG:fields:label-10@@</label><select id="cascade-layout"><option value="cascade_stock">@@AG:fields:option-5@@</option><option value="cascade_local">@@AG:fields:option-6@@</option><option value="cascade_rewired">@@AG:fields:option-7@@</option></select>
    <label for="cascade-tick">@@AG:fields:label-11@@</label><input id="cascade-tick" type="range" min="0" max="63" value="@@AG:initial:cascade-tick@@">
    <button id="cascade-play" type="button" disabled>@@AG:fields:button-4@@</button>
    <button id="cascade-next" type="button" disabled>@@AG:fields:button-5@@</button>
  </div>
  <canvas id="cascade-plot" width="716" height="216" role="img" aria-label="Contact force and recruitment over time"></canvas>
  <p id="cascade-reading" aria-live="polite">@@AG:fields:p-26@@</p>
  <ul id="cascade-events"></ul>
  <h2 id="arm-collisions">@@AG:fields:h2-5@@</h2>
  <p>@@AG:fields:p-27@@</p>
  <table>
    <caption>Fish delivered across six worlds per fixture and mode</caption>
    <thead><tr><th scope="col">Contact</th><th scope="col">Four arms, regular</th><th scope="col">Eight arms, crowded and disturbed</th></tr></thead>
    <tbody>
      <tr><th scope="row">Neither</th><td>87 / 90</td><td>133 / 174</td></tr>
      <tr><th scope="row">Self only</th><td>87 / 90</td><td>144 / 174</td></tr>
      <tr><th scope="row">Between arms only</th><td>69 / 90</td><td>29 / 174</td></tr>
      <tr><th scope="row">Both</th><td>68 / 90</td><td>27 / 174</td></tr>
    </tbody>
  </table>
  <p>@@AG:fields:p-28@@</p>
  <h2 id="self-touch-training">@@AG:fields:h2-6@@</h2>
  <p>@@AG:fields:p-29@@</p>

</main>
<script src="../style/pyro.js"></script>
<script src="completion.js"></script>
<script type="module" src="tissue-view.mjs"></script>
<script src="../style/pin.js" data-pin="#loaded-patch-plot, #tissue-plot, #cascade-plot"></script>
<script type="module" src="cascade-view.mjs"></script>
<script src="another-way-replay.js"></script>
<script type="module" src="loaded-patch-view.js"></script>
</body>
</html>
