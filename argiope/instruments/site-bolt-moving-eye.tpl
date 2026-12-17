<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title><link rel="icon" href="icon.png"><link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--bg);font:17px/1.45 Georgia,serif}
main{width:min(1040px,94%);margin:1.6rem auto}h1{font-size:clamp(2rem,6vw,3.8rem);line-height:1;margin:24px 0 12px;letter-spacing:-.03em}
h2{font-size:1.3rem;margin:0}a,summary{color:var(--acc)}p{max-width:76ch;margin:.5em 0 1em}
.row,.stats{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
nav,.stats,label,select,button,small,output{font:14px/1.4 system-ui,sans-serif}
.grid{display:grid;grid-template-columns:1.8fr 1fr;gap:14px;align-items:start}
section,aside{min-width:0;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px}
canvas{display:block;width:100%;height:auto;border-radius:10px;cursor:crosshair;touch-action:manipulation}
.stats{font-variant-numeric:tabular-nums;margin:12px 0}output{color:var(--acc);font-weight:bold}
select,button{padding:7px 8px;border-radius:7px;color:inherit;background:var(--bg);border:1px solid var(--line);min-height:36px;cursor:pointer}
#pause{background:var(--acc);color:var(--panel);min-width:72px}label,small{display:block;color:var(--dim);margin:10px 0}
label select{display:block;margin-top:3px;width:100%;color:var(--ink)}
#compass{cursor:default;margin-top:12px}
#axes{font:14px/1.5 system-ui,sans-serif;min-height:3em;font-variant-numeric:tabular-nums}
details{margin-top:16px}summary{cursor:pointer}
@media(max-width:700px){.grid{grid-template-columns:1fr}section,aside{padding:10px}main{margin:.8rem auto}.row{gap:4px}button,select{font-size:13px}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
<nav class="row"><a href="./">← BOLT arena</a><a href="light.html">Replay a real recording</a></nav>
<h1>@@AG:fields:h1@@</h1>
<a href="light-loop.html">Try remembering a room by its lights →</a>
<p>@@AG:fields:p@@</p>
<div class="grid"><section>
<canvas id="scene" width="960" height="720" aria-label="The rolling ball and lamp. Tap a position to start a new search there."></canvas>
<div class="stats"><output id="stage"></output><span id="time"></span><span id="miss"></span><span id="energy"></span></div>
<div class="row"><button id="pause">@@AG:fields:button@@</button><button id="reset">@@AG:fields:button-2@@</button><button id="new">@@AG:fields:button-3@@</button>
<select id="speed" aria-label="Speed"><option value="1">@@AG:fields:option@@</option><option value="4" selected>@@AG:fields:option-2@@</option><option value="8">@@AG:fields:option-3@@</option><option value="16">@@AG:fields:option-4@@</option></select></div>
<small>Tap the floor to place the lamp and restart. You can see the distance. The pilot only receives delayed light and heading readings.</small>
</section>
<aside>
<h2>@@AG:fields:h2@@</h2>
<label>@@AG:fields:label@@<select id="mode"><option value="eye">@@AG:fields:option-5@@</option><option value="direct">@@AG:fields:option-6@@</option><option value="still">@@AG:fields:option-7@@</option><option value="scramble">@@AG:fields:option-8@@</option></select></label>
<label>@@AG:fields:label-2@@<select id="reference"><option value="normal">@@AG:fields:option-9@@</option><option value="quarter">@@AG:fields:option-10@@</option><option value="magnet">@@AG:fields:option-11@@</option></select></label>
<div class="row"><output id="lux"></output><output id="heading"></output></div>
<canvas id="compass" width="520" height="296" aria-label="Two measured axes and their combined bearing in the ball's frame"></canvas>
<div class="stats"><strong id="bearing"></strong><span id="count"></span></div>
<div id="axes"></div>
<small>Blue strokes show which end of each sweep was brighter. The amber arrow combines them. Angles increase clockwise from the dial’s right edge.</small>
</aside></div>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
</details></main>
<script src="../style/pyro.js"></script><script src="../arena/parts.js"></script>
<script src="../style/effortcell_parts.js"></script><script src="../style/effortcell.js"></script>
<script src="twin.js"></script><script src="sensors.js?v=lamp1"></script>
<script type="module" src="moving-eye-view.js"></script></body></html>
