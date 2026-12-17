<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
input{accent-color:var(--acc)}
#history{padding-left:1.6em;font-variant-numeric:tabular-nums}
#history li:first-child{font-weight:bold}
select{font:inherit;color:inherit;background:var(--panel);padding:4px;border:1px solid var(--line);border-radius:6px;max-width:100%}
pre{white-space:pre-wrap;overflow-wrap:anywhere}
.cc-stage p{padding:0 16px;color:#422715}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script></head>
<body><main class="cc-wide">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy">
<div class="cc-stage">
<canvas id="board" width="900" height="570" aria-label="Two beetles pass an address and a reply. The highlighted pocket is the one actually read."></canvas>
<p id="verdict" aria-live="polite"></p></div>
<div class="cc-side">
<div class="cc-controls">
<div class="cc-row"><label for="host">@@AG:fields:label@@</label><select id="host"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option><option>@@AG:fields:option-4@@</option></select>
<label for="adapter">@@AG:fields:label-2@@</label><select id="adapter"><option>@@AG:fields:option-5@@</option><option>@@AG:fields:option-6@@</option><option>@@AG:fields:option-7@@</option><option>@@AG:fields:option-8@@</option></select></div>
<div class="cc-row"><label for="pair">@@AG:fields:label-3@@</label><select id="pair"><option>@@AG:fields:option-9@@</option><option>@@AG:fields:option-10@@</option><option>@@AG:fields:option-11@@</option><option>@@AG:fields:option-12@@</option></select>
<label for="goal">@@AG:fields:label-4@@</label><select id="goal"><option value="0">@@AG:fields:option-13@@</option><option value="1">@@AG:fields:option-14@@</option></select></div>
<div class="cc-row"><label for="secret">@@AG:fields:label-5@@</label><select id="secret"><option value="0">@@AG:fields:option-15@@</option><option value="1">@@AG:fields:option-16@@</option></select></div>
<div class="cc-row"><label for="policy">@@AG:fields:label-6@@</label><select id="policy"><option value="asked">@@AG:fields:option-17@@</option><option value="always">@@AG:fields:option-18@@</option><option value="never">@@AG:fields:option-19@@</option></select></div>
<div class="cc-row"><label><input id="memory" type="checkbox" checked> Keep memory</label>
<label><input id="reverse" type="checkbox"> Reverse address</label>
<label><input id="local" type="checkbox"> Host remembers</label>
<label><input id="stale" type="checkbox"> Stale copy</label></div>
<div class="cc-row"><label for="guess">@@AG:fields:label-7@@</label><select id="guess"><option value="">@@AG:fields:option-20@@</option><option>@@AG:fields:option-21@@</option><option>@@AG:fields:option-22@@</option></select></div>
<div class="cc-row"><button class="cc-btn on" id="play">@@AG:fields:button@@</button>
<button class="cc-btn" id="repair">@@AG:fields:button-2@@ &amp; @@AG:fields:button-3@@</button>
<button class="cc-btn" id="again">@@AG:fields:button-4@@</button></div>
</div>
<p id="status"></p>
<ol id="history" reversed></ol>
<details class="cc-more-text" open><summary>@@AG:fields:summary@@</summary>
<p id="message"></p><pre id="genes"></pre>
<p>@@AG:fields:p-3@@</p>
</details>
<details class="cc-more-text"><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@ <a href="../babel/">Babel’s translator</a> or <a href="../colony/">Colony’s ticket check</a> with the last two inputs held low. Both matched all 192 exchanges when fitted. This page runs Symbiont’s own sockets.</p>
<p id="record"></p>
<p>@@AG:fields:p-6@@ <a href="../graft/">frozen GPT-2 archive</a> tells a different story. A rule trained on zip and bang chose help in 8 of 10 other streams. It missed both chances at period 13. Always helping got all 10 right.</p>
<p><b>Inference.</b> A pocket address only matters when the values differ. <b>Open.</b> Can a reader tell when a stored value is stale?</p>
</details></div></div></main>
<script src="../style/pyro.js"></script><script src="frozen.js"></script>
<script src="lab.js"></script><script src="../style/pin.js" data-pin=".cc-stage"></script>
</body></html>
