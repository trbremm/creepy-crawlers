<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#reef{padding-top:12px}
#reef h1{font-size:clamp(28px,4vw,48px);margin:2px 0}
#reef .cc-lede{font-size:1.04em;margin:4px 0 14px}
#reef .cc-toy{grid-template-columns:minmax(0,1.9fr) minmax(320px,1fr);gap:18px}
#reef .cc-stage{top:8px;max-width:min(100%,89vh);margin:auto auto 0;align-self:start;margin-top:0;width:100%}
#reef input{accent-color:var(--moss)}
#nerves{cursor:pointer}
#reef #board.cc-pinned{top:12px!important;bottom:auto!important}
body:has(#reef) .cc-unpin{top:8px!important;bottom:auto!important}
@media(min-width:851px){#reef #board.cc-pinned{right:auto!important;left:12px!important}body:has(#reef) .cc-unpin{left:10px!important;right:auto!important}}
#view{touch-action:none;cursor:crosshair}
#reef .cc-side{font-size:16px}
#reef .cc-row{gap:7px}
#reef .cc-controls{gap:11px;padding:13px}
#reef .cc-btn{font-size:16px;padding:7px 11px;min-height:38px;cursor:pointer}
#reef .cc-btn:disabled{opacity:.5;cursor:default}
#reef label.line{display:flex;align-items:center;justify-content:space-between;gap:8px}
#reef input[type=range]{width:49%;min-width:80px}
#reef select{max-width:65%}
#reef fieldset{margin:0;padding:7px 0 0;border:0;border-top:1px solid var(--line);min-width:0}
#reef legend,#reef summary{font-weight:bold;cursor:pointer}
#reef #hint,#reef #note{line-height:1.32;margin:0;font-size:16px}
#reef details>div{display:grid;gap:10px;padding-top:10px}
#reef .bar{display:flex;justify-content:space-between;align-items:center;gap:5px;font-variant-numeric:tabular-nums}
#reef .timeline{display:flex;gap:6px;flex-wrap:wrap}
#reef .tools{display:grid;grid-template-columns:repeat(4,1fr);gap:5px}
#reef .tools .cc-btn{padding:5px 1px}
#reef #clock{font-variant-numeric:tabular-nums}
@media(max-width:850px){#reef .cc-toy{grid-template-columns:1fr;gap:10px}#reef .cc-stage{position:relative;max-width:min(100%,79vh)}#reef .cc-lede{font-size:16px}#reef .cc-btn{min-height:42px}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main id="reef" class="cc-wide">
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p@@</p>
<div class="cc-toy">
<div class="cc-stage" id="board">
<canvas id="view" width="900" height="624" aria-label="Live tidal pool. Place food, add a scent, pull an arm or move a shell."></canvas>
<canvas id="nerves" width="900" height="336" aria-label="Activity for eight arms. Select a column to highlight that arm."></canvas>
</div>
<aside class="cc-side">
<div class="cc-controls" id="actions" inert>
<div class="bar"><strong id="phase">First light</strong><span id="clock">0.0 s</span><button class="cc-btn" id="pause">@@AG:fields:button@@</button></div>
<div class="tools" id="tools">
<button class="cc-btn" data-mode="food" aria-pressed="true">@@AG:fields:button-2@@</button>
<button class="cc-btn" data-mode="scent">@@AG:fields:button-3@@</button>
<button class="cc-btn" data-mode="pull">@@AG:fields:button-4@@</button>
<button class="cc-btn" data-mode="move">@@AG:fields:button-5@@</button>
</div>
<p id="hint">@@AG:fields:p-2@@</p>
<div class="cc-row"><button id="zoom" class="cc-btn">@@AG:fields:button-6@@</button><button id="plume" class="cc-btn" aria-pressed="true">@@AG:fields:button-7@@</button><button id="step" class="cc-btn">@@AG:fields:button-8@@</button></div>
<div class="bar"><span id="vitals"></span><span id="meals"></span></div>
<fieldset>
<legend>Change the water</legend>
<label class="line">@@AG:fields:label@@<select id="season" class="cc-btn"><option value="-1">@@AG:fields:option@@</option><option value="0">@@AG:fields:option-2@@</option><option value="1">@@AG:fields:option-3@@</option><option value="2">@@AG:fields:option-4@@</option><option value="3">@@AG:fields:option-5@@</option><option value="4">@@AG:fields:option-6@@</option></select></label>
<label class="line">@@AG:fields:label-2@@ <output id="force"></output><input id="current" type="range" min="0" max="2" value="@@AG:initial:current@@" step=".1"></label>
<label class="line">@@AG:fields:label-3@@ <output id="lamp"></output><input id="sun" type="range" min="0" max="2" value="@@AG:initial:sun@@" step=".1"></label>
<div class="cc-row"><label><input id="source" type="checkbox" checked> Scent release</label><label><input id="scarce" type="checkbox"> Slow regrowth</label></div>
</fieldset>
<fieldset><legend>Cajal’s notebook</legend>
<p id="note">@@AG:fields:p-3@@</p>
<div class="cc-row"><button id="mark" class="cc-btn">@@AG:fields:button-9@@</button><button id="undo" class="cc-btn" disabled>@@AG:fields:button-10@@</button><button id="fork" class="cc-btn">@@AG:fields:button-11@@</button></div>
<div id="marks" class="timeline"></div><small id="status" role="status">A fork leaves an unedited twin swimming in outline.</small>
</fieldset>
<details id="lab"><summary>@@AG:fields:summary@@</summary><div>
<label class="line">@@AG:fields:label-4@@<select id="start" class="cc-btn"><option value="joined">@@AG:fields:option-7@@</option><option value="new">@@AG:fields:option-8@@</option><option value="fixed">@@AG:fields:option-9@@</option></select></label>
<label class="line">@@AG:fields:label-5@@<select class="cc-btn" id="kind"><option value="rich">@@AG:fields:option-10@@</option><option value="quiet">@@AG:fields:option-11@@</option><option value="chaotic">@@AG:fields:option-12@@</option></select></label>
<button class="cc-btn" id="reset">@@AG:fields:button-12@@</button>
<label class="line">@@AG:fields:label-6@@<select id="smell" class="cc-btn"><option value="full">@@AG:fields:option-13@@</option><option value="contrastOnly">@@AG:fields:option-14@@</option><option value="meanOnly">@@AG:fields:option-15@@</option><option value="cutBulb">@@AG:fields:option-16@@</option></select></label>
<label><input type="checkbox" id="noRing"> Silence the nerve ring’s return</label>
<label class="line">@@AG:fields:label-7@@<select id="speed" class="cc-btn"><option value="1">@@AG:fields:option-17@@</option><option value=".5">@@AG:fields:option-18@@</option><option value=".2">@@AG:fields:option-19@@</option></select></label>
<button id="export" class="cc-btn">@@AG:fields:button-13@@</button>
<label>@@AG:fields:label-8@@<input id="import" type="file" accept=".json,application/json"></label>
</div></details>
</div>
<details class="cc-more-text"><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@</p>
<a href="index.html">Earlier Kraken experiments</a>
</details>
</aside></div>
</main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#board"></script>
<script type="module" src="habitat.mjs"></script>
</body></html>
