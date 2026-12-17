<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="icon" href="../style/cards/dreamwalker.svg">
<link rel="stylesheet" href="../style/pyro.css">
<link rel="stylesheet" href="../ouroboros/bench.css">
<style>
#plate canvas{width:100%;display:block;cursor:pointer;touch-action:manipulation}
#bench .cc-stage{position:sticky;top:60px;align-self:start}
#bench .cc-row{flex-wrap:wrap;gap:.45em}
#bench input{width:100%}#bench summary{cursor:pointer}
#bench .cc-side{display:grid;gap:.6em}
#bench output{margin:.5em 0;min-height:2.6em}
#bench section{padding-top:.7em}
@media(max-width:850px){#bench .cc-stage{position:static}#bench{padding-bottom:30vh}}
</style>
<link rel="stylesheet" href="../style/site.css"><script defer src="../style/site.js"></script>
</head><body><main id="bench">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy"><div class="cc-stage">
<div id="plate"><canvas width="1440" height="1060" aria-label="Two eight-position wheels. Tap either wheel to advance one notch, or use the sliders."></canvas></div>
<output id="report" aria-live="polite"></output>
<div class="cc-row"><button class="cc-btn" id="trick">@@AG:fields:button@@</button><button class="cc-btn" id="twin">@@AG:fields:button-2@@</button><button class="cc-btn" id="reset">@@AG:fields:button-3@@</button></div>
</div>
<aside class="cc-side">
<div><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-3@@</p>
<label>@@AG:fields:label@@ <b id="a">0</b><input type="range" id="inner" min="0" max="7" value="@@AG:initial:inner@@"></label>
<label>@@AG:fields:label-2@@ <b id="b">0</b><input type="range" id="outer" min="0" max="7" value="@@AG:initial:outer@@"></label>
<label>@@AG:fields:label-3@@ <select id="seed"><option value="11">@@AG:fields:option@@</option><option value="29">@@AG:fields:option-2@@</option><option value="47">@@AG:fields:option-3@@</option></select></label></div>
<section><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-4@@</p>
<label>@@AG:fields:label-4@@ <b id="q"></b><input id="fourth" type="range" min="0" max="511" value="@@AG:initial:fourth@@"></label>
<output id="extra" aria-live="polite"></output>
<button id="find" class="cc-btn">@@AG:fields:button-4@@</button></section>
<section><details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
<table class="cc-claims"><thead><tr><th>Across three families</th><th>Cases</th></tr></thead>
<tbody><tr><td>Familiar settings named</td><td>12 / 12</td></tr><tr><td>Other single slips rejected during setup</td><td>36 / 36</td></tr><tr><td>New double slips rejected</td><td>141 / 144</td></tr></tbody></table>
<p><a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-14/1222-can-a-child-reject-unfamiliar-grafts-without-a.md">How the questions were chosen</a></p>
</details></section>
</aside></div></main>
<script src="../style/pyro.js"></script><script type="module" src="wheels.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script></body></html>
