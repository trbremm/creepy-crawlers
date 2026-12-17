<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
.cc-side h2,.cc-side p{margin:0} .cc-side h2{font:700 23px var(--serif)}
.cc-side section{border-top:1px solid var(--line);padding-top:12px;display:grid;gap:8px}
.cc-side{min-width:0} .cc-btn:disabled{opacity:.5;cursor:default}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}
#caption{background:var(--panel);padding:10px 14px;font-size:17px}
#status{font-weight:bold;font-variant-numeric:tabular-nums}
select{max-width:100%;font:inherit;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:5px}
#trace{margin:4px 0;padding-left:22px;font-variant-numeric:tabular-nums}
#board{cursor:crosshair}
[hidden]{display:none!important}
</style>
<link rel="stylesheet" href="../style/site.css"><script defer src="../style/site.js"></script>
</head><body><main class="cc-wide">
<p class="cc-kicker">@@AG:fields:p@@ <a href="./">First colony</a> · <a href="lab.html">Lab</a></p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@ <b>000</b> first. Guess the next question before the beetle picks it.</p>
<div class="cc-toy">
<div class="cc-stage">
<canvas id="board" width="1440" height="880" aria-label="Select a three-bit question. The rings below show which neighbours still fit the replies."></canvas>
<div id="caption" aria-live="polite">
<div id="status"></div><div id="message"></div>
<div class="cc-row"><button class="cc-btn primary" id="choose">@@AG:fields:button@@</button><button class="cc-btn" id="ask">@@AG:fields:button-2@@</button><span id="cost"></span></div>
</div></div>
<div class="cc-side">
<div class="cc-row"><label>@@AG:fields:label@@ <select id="lens">
<option value="mind">@@AG:fields:option@@</option><option value="animal">@@AG:fields:option-2@@</option><option value="observer">@@AG:fields:option-3@@</option></select></label>
<button class="cc-btn" id="reset">@@AG:fields:button-3@@</button></div>
<p id="knowledge"></p>
<div class="cc-row"><label>@@AG:fields:label-2@@ <select id="pick"></select></label><span id="guess"></span></div>
<p id="taskText"></p>
<details open><summary>@@AG:fields:summary@@</summary><ol id="trace"></ol></details>
<section><h2>@@AG:fields:h2@@</h2>
<p id="hint">@@AG:fields:p-3@@</p>
<div id="hiddenWorld">
<label>@@AG:fields:label-3@@ <select id="provider"><option value="11">@@AG:fields:option-4@@</option><option value="10">@@AG:fields:option-5@@</option>
<option value="01">@@AG:fields:option-6@@</option><option value="00">@@AG:fields:option-7@@</option><option value="off">@@AG:fields:option-8@@</option></select></label>
<div class="cc-row"><button id="new" class="cc-btn">@@AG:fields:button-4@@</button>
<label><input type="checkbox" id="lie">Flip next reply</label></div>
<p id="truth"></p></div>
<label>@@AG:fields:label-4@@ <select id="access"><option value="all">@@AG:fields:option-9@@</option><option value="masked">@@AG:fields:option-10@@</option><option value="same">@@AG:fields:option-11@@</option><option value="diff">@@AG:fields:option-12@@</option></select></label>
<label><input type="checkbox" id="blind">Hide the reply. Show only the verdict.</label>
<label>@@AG:fields:label-5@@ <output id="budgetVal"></output> <input type="range" min="0" max="64" id="budget" value="@@AG:initial:budget@@"></label>
<label>@@AG:fields:label-6@@ <output id="priceVal"></output> <input type="range" min="1" max="12" id="price" value="@@AG:initial:price@@"></label>
<button id="task" class="cc-btn">@@AG:fields:button-5@@</button>
</section>
<section><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-4@@</p>
<div class="cc-row"><button id="connect" class="cc-btn">@@AG:fields:button-6@@</button><button id="cut" class="cc-btn">@@AG:fields:button-7@@</button></div>
<div class="cc-row"><button id="save" class="cc-btn">@@AG:fields:button-8@@</button><button id="grow" class="cc-btn">@@AG:fields:button-9@@</button></div>
<button id="hatch" class="cc-btn">@@AG:fields:button-10@@</button>
<p>@@AG:fields:p-5@@</p>
<pre id="tree"></pre>
</section>
<details class="cc-note"><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@</p>
<p>@@AG:fields:p-8@@</p></details>
</div></div></main>
<script src="../style/pyro.js"></script><script src="colony.js"></script><script src="inquiry.js"></script><script src="questions.js"></script>
<script src="../style/pin.js" data-pin=".cc-stage"></script></body></html>
