<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;background:#f6ebd5;color:#422611;font:17px/1.5 system-ui,sans-serif}
main{width:min(1190px,94%);margin:18px auto 55px}
header,.row,footer{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header{justify-content:space-between;margin-bottom:22px;border-bottom:1px solid #c9ab7c;padding-bottom:18px}
h1,h2{font-family:Georgia,serif;margin:0;line-height:1.1}h1{font-size:clamp(36px,5vw,58px);letter-spacing:-.04em}
h2{font-size:26px;margin-top:8px}p{margin:10px 0 18px}
small,.tag{font:700 12px/1.4 system-ui;letter-spacing:.14em;text-transform:uppercase;color:#824120}
section{display:grid;grid-template-columns: minmax(0,2.25fr) minmax(275px,1fr);gap:30px}
figure{margin:0;position:sticky;top:10px;align-self:start;border-radius:18px;overflow:hidden;background:#efdbb6;border:1px solid #b99869;box-shadow:0 6px 20px #59300c14}
canvas{display:block;width:100%;aspect-ratio:760/485}
footer{padding:12px;background:#fff7e6;border-top:1px solid #c9ab7c}
button,select{font:bold 16px system-ui;color:#582d18;background:#fff9e9;border:1px solid #a87c52;border-radius:22px;padding:9px 16px;cursor:pointer}
button:hover,select:hover{background:#f5d6a1}button:disabled{opacity:.5;cursor:default}
.primary{color:#fff7e6;background:#843912;border-color:#843912}.primary:hover{background:#602608}
label{font:22px Georgia,serif}select{font-size:19px;padding:6px 10px}
#note{min-height:4.6em}#contact{margin-left:auto}
aside{padding:10px 0}article{border-top:1px solid #c9ab7c;padding-top:16px;margin-top:20px}
a{color:#813911}output{font-variant-numeric:tabular-nums}details{font-size:15px}summary{cursor:pointer;font-weight:bold}
@media(max-width:850px){section{display:block}figure{position:relative;top:0}aside{margin-top:12px}main{margin-top:8px}header{gap:16px}footer{gap:5px;padding:8px}button{padding:8px 11px;font-size:14px}#note{min-height:0}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>

<style>
canvas{aspect-ratio:760/500;cursor:crosshair;touch-action:manipulation}
input{width:100%;accent-color:#824120}#stats{font:16px/1.6 monospace}
#readout{margin-left:auto}#flowValue{float:right}#stage{top:8px}
@media(max-width:850px){header{margin-bottom:10px}#stage{position:sticky;z-index:3}}
</style>
<main>
<header><div><small>Field notes &nbsp; / &nbsp; 88 &nbsp; · &nbsp; Living colonies</small>
<h1>@@AG:fields:h1@@</h1></div><a href="tide.html">The quiet tide pool ↗</a></header>
<section>
<figure id="stage">
<canvas width="1520" height="1000" aria-label="Soft ring drifting between two banks. Tap a side to press the skin."></canvas>
<footer><button id="pause">@@AG:fields:button@@</button><button id="step">@@AG:fields:button-2@@</button><button id="next" class="primary">@@AG:fields:button-3@@</button>
<button id="reset">@@AG:fields:button-4@@</button><output id="readout"></output></footer>
</figure>
<aside>
<div data-material="Feeding skins">Drop a bead. Pressure changes the skin and its next contact.</div>
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p@@</p>
<button id="bead" class="primary">@@AG:fields:button-5@@</button>
<p><output id="meal"></output></p>
<p>@@AG:fields:p-2@@</p>
<label for="flow">@@AG:fields:label@@ <output id="flowValue">100%</output></label>
<input id="flow" type="range" min="0" max="160" value="@@AG:initial:flow@@" step="5">
<p id="stats"></p>
<article><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@ <b>Next generation</b> to finish their lives at the current setting and meet their children.</p></article>
<article><h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@</p></article>
</aside></section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js" data-reference></script>
<script src="../style/pyro.js"></script><script src="tide.js"></script><script src="plankton.js"></script>
<script src="tide_view.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body></html>
