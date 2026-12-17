<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}
main{width:min(1190px,94%);margin:24px auto 60px}
header,.spread{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
header{margin-bottom:18px;border-bottom:1px solid var(--line);padding-bottom:14px}
main h1.cc-title{margin:0}
main h2{font:700 26px/1.1 var(--serif);margin:0 0 10px}
main p{margin:6px 0 12px;line-height:1.35}
.layout{display:grid;grid-template-columns:minmax(0,2fr) minmax(312px,1fr);gap:clamp(16px,3vw,40px)}
figure{margin:0;align-self:start;position:sticky;top:10px;overflow:hidden;border:1px solid var(--line);border-radius:16px;background:var(--panel);box-shadow:0 8px 18px #5225000d}
canvas{display:block;width:100%;height:auto;touch-action:none;cursor:crosshair;background:#efdbb6}
figcaption{padding:12px 16px}
#stats{display:grid;grid-template-columns:repeat(4,1fr);font:500 14px/1.2 var(--sans);color:var(--mute);text-align:center;margin:2px 0 14px}
#stats div+div{border-left:1px solid var(--line)}
#stats b{display:block;font:600 clamp(21px,2.4vw,32px)/1.2 var(--serif);color:var(--ink);font-variant-numeric:tabular-nums}
#stats .error{color:var(--acc)}
aside,figure{min-width:0}
article,details{border-top:1px solid var(--line);padding:16px 0 0;margin-top:16px}
small,.hint,output,li,main label{font:500 15px/1.35 var(--sans)}
.hint,small{color:var(--mute)}
#tools{display:flex;gap:5px;flex-wrap:wrap;margin:12px 0 8px}
#tools button{padding:6px 11px}
main select,main input[type=text]{min-width:0;background:var(--panel);color:var(--ink);border:1px solid var(--line);font:500 16px var(--sans);padding:7px 10px;border-radius:8px}
#rooms,main input[type=range]{width:100%}
#name{flex:1}
main button:disabled{opacity:.5;cursor:default}
summary{font:700 18px var(--sans);cursor:pointer}
#log{padding-left:20px}li{margin:5px 0}
#saveMsg{display:block;min-height:1.5em}
#mode{font:700 14px var(--sans);color:var(--acc)}
#memory{white-space:pre-line}
#lab .cc-row{margin:10px 0}
@media(max-width:820px){.layout{display:block}figure{position:relative;top:0;margin-bottom:18px}main{margin-top:12px}header{margin-bottom:12px}figcaption{padding:10px}#stats{font-size:12px;margin-bottom:9px}#stats b{font-size:21px}main .cc-btn{padding:6px 12px}#clock{font-size:13px}}
</style>
<link rel="stylesheet" href="../style/site.css"><script src="../style/site.js" defer></script>
</head><body>
<main>
<header><div><div class="cc-kicker">FrankenBOLT &nbsp; / &nbsp; Browser simulation</div>
<h1 class="cc-title">@@AG:fields:h1@@</h1></div>
<div><div id="clock"></div><small id="saved">Saving locally…</small></div></header>
<div class="layout">
<figure>
<canvas id="scene" width="1600" height="920" tabindex="0" aria-label="Room editor. Use the arrow keys to select a tile, then space to apply the selected tool."></canvas>
<figcaption>
<div id="stats"><div>Light · lx<b id="light">—</b></div><div>Forecast Δ<b id="forecast">—</b></div><div>Actual Δ<b id="actual">—</b></div><div>Error · lx<b id="error" class="error">—</b></div></div>
<div class="spread"><div class="cc-row"><button class="cc-btn primary" id="run">@@AG:fields:button@@</button><button class="cc-btn" id="step">@@AG:fields:button-2@@</button></div><span id="mode"></span></div>
<p class="hint" id="activity"></p>
</figcaption></figure>
<aside>
<h2>@@AG:fields:h2@@</h2>
<select id="rooms" aria-label="Choose a room"></select>
<div id="tools" role="group" aria-label="Painting tool"></div>
<p id="tip" class="hint"></p>
<div class="spread"><label for="power">@@AG:fields:label@@</label><output id="watts"></output></div>
<input type="range" min="0" max="640" step="10" id="power">
<div class="cc-row"><button class="cc-btn" id="flip">@@AG:fields:button-3@@</button><button class="cc-btn" id="clear">@@AG:fields:button-4@@</button><button class="cc-btn" id="undo">@@AG:fields:button-5@@</button></div>
<article>
<div class="spread"><input id="name" type="text" maxlength="32" placeholder="Name your room" aria-label="New room name"><button id="save" class="cc-btn">@@AG:fields:button-6@@</button></div>
<small id="saveMsg" role="status"></small>
<p class="hint">@@AG:fields:p@@</p>
</article>
<article><h2>@@AG:fields:h2-2@@</h2>
<p id="idea"></p>
<p class="hint" id="memory"></p>
<div class="cc-row"><label><input id="delay" type="checkbox"> Delay light one step</label><label><input id="missing" type="checkbox"> Unplug sensor</label><label><input id="passive" type="checkbox"> Refuse drive</label></div>
</article>
<details id="lab"><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-2@@</p>
<label><input id="auto" type="checkbox"> Automatically test and adopt memories</label>
<div class="cc-row"><button id="test" class="cc-btn">@@AG:fields:button-7@@</button><button id="adopt" class="cc-btn">@@AG:fields:button-8@@</button><button id="discard" class="cc-btn">@@AG:fields:button-9@@</button><button id="restore" class="cc-btn">@@AG:fields:button-10@@</button></div>
<p id="score" class="hint"></p>
<label for="scrub">@@AG:fields:label-2@@</label><input type="range" id="scrub" min="0" max="0" value="@@AG:initial:scrub@@">
<div class="spread"><output id="frame"></output><button class="cc-btn" id="latest">@@AG:fields:button-11@@</button></div>
<ol id="log"></ol>
</details>
<details><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
<a href="index.html">Explore the growing clock</a>
</details>
</aside></div>
</main>
<script src="../style/pyro.js"></script><script src="rooms-model.js"></script><script src="rooms.js"></script>
<script src="../style/pin.js" data-pin="#scene"></script>
</body></html>
