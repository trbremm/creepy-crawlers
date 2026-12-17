<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
.cc-side h2,.cc-side p{margin:0} .cc-side h2{font:700 24px var(--serif)}
.cc-side section{border-top:1px solid var(--line);padding-top:12px;display:grid;gap:8px}
.cc-side{min-width:0} #residents>div{margin-top:8px}
.cc-btn:disabled{opacity:.5;cursor:default}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}
#caption{background:var(--panel);padding:10px 14px;font-size:17px}
#score{font-weight:bold;font-variant-numeric:tabular-nums}
select{max-width:100%;font:inherit;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:5px}
#trace{margin:4px 0;padding-left:22px;font-variant-numeric:tabular-nums}
</style>
<link rel="stylesheet" href="../style/site.css"><script defer src="../style/site.js"></script>
</head><body><main class="cc-wide">
<p class="cc-kicker">@@AG:fields:p@@ <a href="questions.html">Choose a question</a> · <a href="lab.html">Compare ways of asking</a></p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy">
<div class="cc-stage">
<canvas id="board" width="1440" height="880" aria-label="Two beetles, a translation socket and the neighbours it asks"></canvas>
<div id="caption"><div id="score" aria-live="polite"></div><div class="cc-row"><button class="cc-btn" id="pause">@@AG:fields:button@@</button><button class="cc-btn" id="step">@@AG:fields:button-2@@</button><span id="event"></span></div></div>
</div>
<div class="cc-side">
<div class="cc-row" id="bits"></div>
<p id="goal"></p>
<section><h2>@@AG:fields:h2@@</h2>
<div class="cc-row"><select id="kind" aria-label="New neighbour">
<option value="10">@@AG:fields:option@@</option><option value="11">@@AG:fields:option-2@@</option><option value="01">@@AG:fields:option-3@@</option><option value="twin">@@AG:fields:option-4@@</option><option value="helper">@@AG:fields:option-5@@</option></select>
<button class="cc-btn primary" id="add">@@AG:fields:button-3@@</button></div>
<div id="residents"></div>
<p id="binding"></p>
<div class="cc-row"><button class="cc-btn" id="cut">@@AG:fields:button-4@@</button><button class="cc-btn" id="search">@@AG:fields:button-5@@</button>
<button class="cc-btn" id="talk" aria-pressed="true">@@AG:fields:button-6@@</button></div>
<label>@@AG:fields:label@@ <output id="rate"></output> <input type="range" min="0" max="40" value="@@AG:initial:price@@" id="price"></label>
</section>
<section><h2>@@AG:fields:h2-2@@</h2>
<div class="cc-row"><label for="lens">@@AG:fields:label-2@@</label><select id="lens"></select></div>
<div id="description"></div>
<details open><summary>@@AG:fields:summary@@</summary><ol id="trace"></ol></details>
</section>
<section><h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-3@@</p>
<div class="cc-row"><button class="cc-btn" id="compile">@@AG:fields:button-7@@</button><button class="cc-btn" id="grow">@@AG:fields:button-8@@</button><button class="cc-btn" id="expand">@@AG:fields:button-9@@</button><button class="cc-btn" id="reuse">@@AG:fields:button-10@@</button></div>
<div id="copy" aria-live="polite"></div><pre id="tree"></pre>
</section>
<div class="cc-note">These tiny genomes are truth tables. Read a pair of digits as replies to 0 and 1. People supplied the rules for asking and testing. <a href="lab.html">Try a misleading offer in the lab.</a></div>
<div><button class="cc-btn" id="reset">@@AG:fields:button-11@@</button></div>
</div></div></main>
<script src="../style/pyro.js"></script><script src="colony.js"></script><script src="view.js"></script>
<script src="../style/pin.js" data-pin=".cc-stage"></script></body></html>
