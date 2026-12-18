<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
#words{box-sizing:border-box;width:100%;font:1rem/1.48 Georgia,serif;padding:.8em;border:1px solid var(--line);border-radius:12px;color:var(--ink);background:transparent;resize:vertical}
#status{padding:1em;font-size:1rem;display:block}
#levels{padding:1em 1.25em;overflow-wrap:anywhere;border-top:1px solid var(--line);line-height:1.55}
#levels canvas{display:inline-block;width:2em;vertical-align:middle;image-rendering:pixelated}
#levels p{margin:0 0 .45rem} #levels b{font-weight:600}
#steps{margin:0;padding-left:1.3em;font-size:.95rem;overflow-wrap:anywhere}
#controls label{display:block}
#controls select{font:inherit;max-width:100%}
#status[data-error=yes]{font-weight:bold}
</style>
<link rel="stylesheet" href="../style/site.css">
<script defer src="../style/site.js"></script>
</head><body><main class="cc-wide">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy">
<section class="cc-stage">
<canvas id="paper" width="1200" height="780" aria-label="Drawing made from your sentences"></canvas>
<output id="status" aria-live="polite"></output>
<div id="levels"></div>
</section>
<div class="cc-side">
<div class="cc-controls" id="controls">
<div class="cc-row"><label for="example">@@AG:fields:label@@</label><select id="example"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option><option>@@AG:fields:option-4@@</option><option>@@AG:fields:shared@@</option></select></div>
<label for="words">@@AG:fields:label-2@@</label>
<textarea spellcheck="false" id="words" rows="10" maxlength="2400"></textarea>
<div class="cc-row"><button type="button" class="cc-btn" id="run">@@AG:fields:button@@</button><button type="button" class="cc-btn" id="save">@@AG:fields:button-2@@</button><button type="button" class="cc-btn" id="speak" disabled>@@AG:fields:button-3@@</button></div>
<div class="cc-row"><button type="button" class="cc-btn" id="read">@@AG:fields:button-4@@</button><button type="button" class="cc-btn" id="again" disabled>@@AG:fields:button-5@@</button></div>
<pre id="caption" style="white-space:pre-wrap;font:inherit"></pre>
<details><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-3@@</p>
<input id="file" type="file" accept="image/png" style="max-width:100%"></details>
<label><input id="print" type="checkbox" checked> Read printed letters from pixels</label>
<label><input id="fit" type="checkbox" checked> Measure the draft and fit the ink</label>
<div class="cc-row"><label for="memory">@@AG:fields:label-3@@</label><select id="memory"><option value="fixed">@@AG:fields:option-5@@</option><option value="one">@@AG:fields:option-6@@</option></select></div>
</div>
<p id="hint"></p>
<details open><summary>@@AG:fields:summary-2@@</summary><ol id="steps"></ol></details>
<details><summary>@@AG:fields:summary-3@@</summary>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p></details>
<div class="cc-note"><b>What supplies the drawing?</b> Escher draws with a small English grammar and geometric strokes. Printed glyphs use exact templates in one font. The speaker uses a local browser voice when available. This lab has no speech recogniser or subjective feelings. If a sentence fails, the last drawing stays.</div>
<p>@@AG:fields:p-7@@ <code>python -m pandora.escher_patterns --play</code> locally to try live growth. The volume supplies space for names. Each Draw begins with fresh tissue. <a href="../two-rings/">Explore the growth experiment</a>.</p>
</div></div></main>
<script src="../style/pyro.js"></script>
<script src="../escher/description.js"></script>
<script src="print.js"></script><script src="patterns.js"></script><script src="inverse.js"></script><script src="garden.js"></script>
<script src="../style/pin.js" data-pin=".cc-stage"></script>
</body></html>
