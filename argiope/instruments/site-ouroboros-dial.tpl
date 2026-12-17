<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="bench.css">
<style>
#bench #profiles{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin:12px 0}
#profiles button{padding:9px 3px;border-radius:12px}
#profiles small{display:block;font-variant-numeric:tabular-nums}
input[type=range]{width:100%;accent-color:var(--acc)}
#bench section{margin-bottom:18px}
#bench #meter{font-size:1.45em}
#bench #stats{display:grid;grid-template-columns:repeat(3,1fr);margin:14px 0;gap:8px}
#stats b{display:block;font-size:1.5em;font-variant-numeric:tabular-nums}
#bench .cc-title{font-size:clamp(2rem,4vw,3.4rem)}
</style>
<link rel="stylesheet" href="../style/site.css"><script defer src="../style/site.js"></script>
</head><body>
<main id="bench">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy"><div class="cc-stage">
<div id="plate"><canvas width="720" height="458" id="board" aria-label="Round spending gauge, two possible patterns, predictions and actual lights"></canvas></div>
<div class="cc-row"><button class="cc-btn primary" id="run">@@AG:fields:button@@</button><button class="cc-btn" id="step">@@AG:fields:button-2@@</button><button class="cc-btn" id="retry">@@AG:fields:button-3@@</button><button class="cc-btn" id="reset">@@AG:fields:button-4@@</button></div>
<output id="note" aria-live="polite"></output>
<div id="stats"><div>Spent<b id="spent"></b></div><div>Misses / jobs<b id="misses"></b></div><div>Net return<b id="net"></b></div></div>
</div>
<aside class="cc-side"><section>
<h2>@@AG:fields:h2@@</h2>
<div id="profiles"></div>
<label for="cap">@@AG:fields:label@@ <b id="meter"></b></label>
<input id="cap" type="range" min="0" max="1300" value="@@AG:initial:cap@@">
<p id="hint"></p>
</section>
<section><h2>@@AG:fields:h2-2@@</h2>
<label>@@AG:fields:label-2@@ <select id="price"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option selected>@@AG:fields:option-3@@</option><option>@@AG:fields:option-4@@</option><option>@@AG:fields:option-5@@</option></select></label>
<label>@@AG:fields:label-3@@ <select id="fine"><option>@@AG:fields:option-6@@</option><option selected>@@AG:fields:option-7@@</option><option>@@AG:fields:option-8@@</option></select></label>
<label>@@AG:fields:label-4@@ <select id="clock"><option>@@AG:fields:option-9@@</option><option selected>@@AG:fields:option-10@@</option></select></label>
<p>@@AG:fields:p-3@@ <b>Step</b>. Raise the cost of a mistake to <b>2,000</b> and press <b>Retry round</b>. Watch the rings above the columns. Each marks a comparison used to decide whether to ask.</p>
</section>
<section><h2>@@AG:fields:h2-3@@</h2><p id="path"></p><p id="bill"></p><details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
</details></section><p><a href="lab.html#profiles">Compare the profiles in the lab</a> · <a href="lab.html#family">Spend the children’s savings</a> · <a href="metabolism.html">Return to the spark</a></p></aside></div></main>
<script src="../style/pyro.js"></script><script type="module" src="dial-view.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script></body></html>
