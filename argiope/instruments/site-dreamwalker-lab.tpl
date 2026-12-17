<!doctype html>
<html lang="en"><head><link rel="icon" href="../style/cards/dreamwalker.svg">
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../ouroboros/bench.css">
<style>
#plate canvas{width:100%;display:block;cursor:pointer}
#bench .cc-stage{position:sticky;top:60px;align-self:start}
#bench input[type=range]{width:100%;accent-color:#744222}
#bench button{cursor:pointer} #bench .cc-row{flex-wrap:wrap}
#bench pre{font-size:.94rem} #bench [hidden]{display:none}
@media(max-width:850px){#bench .cc-stage{position:static}}
</style>
<link rel="stylesheet" href="../style/site.css"><script defer src="../style/site.js"></script>
</head><body><main id="bench">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy"><div class="cc-stage">
<div id="plate"><canvas id="ring" width="800" height="510" aria-label="Lamp, stored sample, flag and retry. Select a column to rewind."></canvas></div>
<input id="time" type="range" min="1" value="@@AG:initial:time@@" aria-label="Inspect step">
<div class="cc-row"><button class="cc-btn" id="play">@@AG:fields:button@@</button><button class="cc-btn" id="back">@@AG:fields:button-2@@</button><button class="cc-btn" id="step">@@AG:fields:button-3@@</button><button class="cc-btn" id="start">@@AG:fields:button-4@@</button></div>
<output id="caption" aria-live="polite"></output></div>
<aside class="cc-side">
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-3@@</p>
<label>@@AG:fields:label@@ <select id="guess"><option value="">@@AG:fields:option@@</option><option value="1">@@AG:fields:option-2@@</option><option value="0">@@AG:fields:option-3@@</option></select></label>
<div class="cc-row"><button class="cc-btn" id="lit">@@AG:fields:button-5@@</button><button class="cc-btn" id="dark">@@AG:fields:button-6@@</button></div>
<p id="verdict"></p>
<section><h2>@@AG:fields:h2-2@@</h2><label>@@AG:fields:label-2@@ <select id="brain"><option value="1">@@AG:fields:option-4@@</option><option value="0">@@AG:fields:option-5@@</option></select></label>
<label><input type="checkbox" id="cut"> Hold storage at zero throughout</label>
<p id="compare"></p></section>
<section><h2>@@AG:fields:h2-3@@</h2>
<label>@@AG:fields:label-3@@ <select id="ask"><option>@@AG:fields:option-6@@</option><option>@@AG:fields:option-7@@</option><option>@@AG:fields:option-8@@</option><option>@@AG:fields:option-9@@</option></select></label>
<label>@@AG:fields:label-4@@ <select id="level"><option>@@AG:fields:option-10@@</option><option>@@AG:fields:option-11@@</option><option>@@AG:fields:option-12@@</option><option>@@AG:fields:option-13@@</option><option>@@AG:fields:option-14@@</option></select></label>
<output id="answer"></output><pre id="detail"></pre></section>
<p>@@AG:fields:p-4@@</p>
<a href="./">Return to the lamp</a>
</aside></div>
<section id="nursery">
<h2>@@AG:fields:h2-4@@</h2>
<p>@@AG:fields:p-5@@</p>
<label>@@AG:fields:label-5@@ <select id="room"><option>@@AG:fields:option-15@@</option><option>@@AG:fields:option-16@@</option></select></label>
<div class="cc-row" id="turns"></div>
<p id="samples"></p><output id="finding" aria-live="polite"></output>
<p>@@AG:fields:p-6@@</p>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-7@@</p></details>
</section>
<h2>@@AG:fields:h2-5@@</h2><select id="subject"><option>@@AG:fields:option-17@@</option><option>@@AG:fields:option-18@@</option><option>@@AG:fields:option-19@@</option></select><p id="story"></p><details><summary>@@AG:fields:summary-2@@</summary><pre id="trace"></pre></details>
</main><script src="../style/pyro.js"></script><script type="module" src="view.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script><script type="module" src="nursery.js"></script></body></html>
