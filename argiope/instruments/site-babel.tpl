<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#bench{max-width:1220px;margin:2em auto;padding:0 4%;line-height:1.55}
#bench .cc-stage{background:none;box-shadow:none}
#plate{border-radius:16px;overflow:hidden}
#bench .cc-side{min-width:0}
#bench h2,#bench p{margin:0 0 .45em}
#bench .cc-lede{margin-bottom:1.3em}
#bench .cc-row{margin:.65em 0;flex-wrap:wrap}
#bench select{font:inherit;color:inherit;background:var(--panel);border:1px solid var(--line);padding:.28em;border-radius:6px;max-width:100%}
#bench section,details{border-top:1px solid var(--line);padding-top:.7em}
#bench pre,#bench output{white-space:pre-wrap;overflow-wrap:anywhere;display:block}
#bench summary{cursor:pointer;font-weight:bold}
#bench output{font-size:1.12em}
#bench label{display:block;margin:.5em 0}
#bench button[aria-pressed=true]{box-shadow:inset 0 0 0 2px currentColor}
@media(max-width:860px){#bench{padding-bottom:42vh}}
</style>
<link rel="stylesheet" href="../style/site.css"><script defer src="../style/site.js"></script>
</head><body><main id="bench">
<p class="cc-kicker">@@AG:fields:p@@ <a href="keeper.html">Will the keeper ask again?</a></p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy"><div class="cc-stage">
<div id="plate"><canvas width="1440" height="940" aria-label="Scout, wire, keeper and both possible exchanges"></canvas></div>
<div class="cc-row"><button id="play" class="cc-btn primary">@@AG:fields:button@@</button>
<button id="step" class="cc-btn">@@AG:fields:button-2@@</button><button id="reset" class="cc-btn">@@AG:fields:button-3@@</button></div>
<output id="story" aria-live="polite"></output>
</div><aside class="cc-side">
<section><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-3@@</p>
<div class="cc-row"><button class="cc-btn" id="seed">@@AG:fields:button-4@@</button><button class="cc-btn" id="flip">@@AG:fields:button-5@@</button>
<button id="cut" class="cc-btn">@@AG:fields:button-6@@</button><button id="clear" class="cc-btn">@@AG:fields:button-7@@</button></div>
<label>@@AG:fields:label@@ <select id="force"><option value="">@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option></select></label>
<label><input type="checkbox" id="delay"> Use the previous seed with this scout</label>
<label><input type="checkbox" id="opposite"> Lift the opposite door</label>
<label>@@AG:fields:label-2@@ <input type="range" min="0" max="2" step=".1" value="@@AG:initial:price@@" id="price"> <span id="cost"></span></label>
<p class="cc-note">@@AG:fields:p-4@@</p>
<label><input type="checkbox" id="hide"> Hide the interpretation and tables</label></section>
<section><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-5@@</p>
<div class="cc-row"><button class="cc-btn" id="apart">@@AG:fields:button-8@@</button><button class="cc-btn" id="meet">@@AG:fields:button-9@@</button><button class="cc-btn" id="join">@@AG:fields:button-10@@</button></div>
<p id="valley"></p>
<label>@@AG:fields:label-3@@ <select id="scale"><option>@@AG:fields:option-4@@</option><option>@@AG:fields:option-5@@</option><option>@@AG:fields:option-6@@</option></select></label>
<label>@@AG:fields:label-4@@ <input id="hurt" type="range" min="0" max="3" value="@@AG:initial:hurt@@"> <span id="injury"></span></label>
<details id="genes"><summary>@@AG:fields:summary@@</summary>
<pre id="dna"></pre><button class="cc-btn" id="save">@@AG:fields:button-11@@</button>
<button class="cc-btn" id="grow">@@AG:fields:button-12@@</button><p id="kept"></p></details></section>
<details><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-6@@</p>
<button class="cc-btn" id="restart">@@AG:fields:button-13@@</button>
<button class="cc-btn" id="encounter">@@AG:fields:button-14@@</button>
<label><input type="checkbox" id="both"> Both must change</label>
<output id="event"></output><p>@@AG:fields:p-7@@</p></details>
<details><summary>@@AG:fields:summary-3@@</summary>
<p>@@AG:fields:p-8@@</p>
<label>@@AG:fields:label-5@@ <select id="third"><option>@@AG:fields:option-7@@</option><option>@@AG:fields:option-8@@</option><option selected>@@AG:fields:option-9@@</option></select></label>
<label><input type="checkbox" id="forget"> Clear the first tick</label>
<output id="time"></output>
<p>@@AG:fields:p-9@@</p>
<label><input id="strict" type="checkbox"> Only keep improvements</label>
<button class="cc-btn" id="first">@@AG:fields:button-15@@</button>
<pre id="past"></pre></details>
</aside></div></main>
<script src="../style/pyro.js"></script><script src="draws.js"></script><script src="bench.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script></body></html>
