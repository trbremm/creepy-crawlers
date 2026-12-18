<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@ &middot; @@AG:fields:title-2@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
#plate{width:100%;display:block;border-radius:12px}
#reply{font:1.28rem/1.35 Georgia,serif;padding:.65rem .25rem;min-height:3em}
#panel select{font:inherit;padding:.25rem .4rem;border-radius:.4rem}
#panel label{white-space:nowrap} #panel .cc-row{margin:.5rem 0}
#panel input{max-width:100%}
</style>
<link rel="stylesheet" href="../style/site.css">
<script defer src="../style/site.js"></script>
</head><body><main class="cc-wide">
<p class="cc-kicker">@@AG:fields:p@@ &middot; @@AG:fields:p-2@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-3@@</p>
<div class="cc-toy">
<div class="cc-stage"><canvas id="plate" width="880" height="510" aria-label="Two HighLife grids. Each dot is a live cell. The upper left square is the readout."></canvas>
<div id="reply" aria-live="polite"></div></div>
<div class="cc-side" id="panel">
<div class="cc-controls">
<div class="cc-row"><label>@@AG:fields:label@@ <select id="a"></select></label><label>@@AG:fields:label-2@@ <select id="b"></select></label>
<button class="cc-btn" id="store">@@AG:fields:button@@</button></div>
<div class="cc-row"><label>@@AG:fields:label-3@@ <select id="q"></select></label><button class="cc-btn" id="play">@@AG:fields:button-2@@</button></div>
<div class="cc-row"><label for="tick">@@AG:fields:label-4@@ <output id="time">96</output></label><input id="tick" type="range" min="0" max="192" value="@@AG:initial:tick@@"></div>
<div id="manual" class="cc-row"><button class="cc-btn" id="cut">@@AG:fields:button-3@@</button><button class="cc-btn" id="swap">@@AG:fields:button-4@@</button></div>
<div id="living" hidden>
<p><strong>Live tissue</strong> &middot; <output id="buds" aria-live="polite">No buds yet</output></p>
<meter id="meter" min="0" max="64" value="0" style="width:100%" aria-label="Living buds"></meter>
<div class="cc-row"><button class="cc-btn" id="wait">@@AG:fields:button-5@@</button><button class="cc-btn" id="long">@@AG:fields:button-6@@</button></div>
<label>@@AG:fields:label-5@@ <select id="duration"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option selected>@@AG:fields:option-3@@</option></select></label>
<label><input type="checkbox" id="alternate" checked> Alternate ports</label>
<label><input type="checkbox" id="block"> Cut sensory input</label>
<div class="cc-row"><button class="cc-btn" id="cycle">@@AG:fields:button-7@@</button></div>
<output id="sequence" aria-live="polite"></output>
<p>@@AG:fields:p-4@@</p>
</div>
<label><input id="mute" type="checkbox"> Disconnect the second readout</label>
</div>
<p>@@AG:fields:p-5@@ <b>4</b> after storing 1 and 2. The first ring answers 7. Now store <b>4 and 7</b> and try the same cue. Which ring changed?</p>
<div id="instructions"><p>@@AG:fields:p-6@@</p>
<div class="cc-note">You supply the timing and the extra space. The second ring remembers only the first number. Replacing its trace can make an unfamiliar cue look familiar.</div>
<p>@@AG:fields:p-7@@ <code>python -m pandora.early_rings --play</code> from the project folder with PyTorch, Playwright and Edge.</p></div>
<details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-8@@</p>
<p>@@AG:fields:p-9@@</p></details>
</div></div></main>
<script src="../style/pyro.js"></script><script src="rings.js"></script><script src="lab.js"></script>
<script src="../style/pin.js" data-pin=".cc-stage"></script>
</body></html>
