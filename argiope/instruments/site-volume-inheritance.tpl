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
body{color-scheme:light}header{margin-bottom:16px}h1{font-size:clamp(34px,4.4vw,55px)}
nav{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:16px}
nav button[aria-pressed=true]{background:#67371d;color:#fff4d8}
canvas{aspect-ratio:720/550;touch-action:none;cursor:crosshair}
figure{top:8px}aside{padding:0}article{margin-top:16px}
#hint{font:20px/1.35 Georgia;margin:12px 0 16px}
#clock{margin-left:auto;font:15px monospace}
#action{background:#713919;color:white}#action:hover{background:#51260f}
.meter{display:grid;grid-template-columns:110px 1fr 48px;align-items:center;gap:7px;font:14px/1.7 monospace}
.meter output{text-align:right}.bar{height:7px;border-radius:4px;background:#d9c5a5;position:relative}
.bar i{position:absolute;height:100%;border-radius:4px;background:#994318}.bar i.neg{background:#406581}
#stats{display:flex;justify-content:space-between;margin:9px 0}
#tip{font-size:15px}#legend{font-size:14px;margin:9px 0;color:#6b482d}
@media(min-width:851px){section{grid-template-columns:minmax(0,1fr) 320px}figure{max-width:calc((100vh - 135px)*1.31)}}
@media(max-width:600px){nav button{font-size:14px;padding:7px 10px}main{width:95%}#clock{font-size:12px}#legend{font-size:13px}}
</style>

<style>
#life{background:#713919;color:white}#fuel{font:15px/1.5 monospace}
#practice{font:19px/1.4 Georgia}#hint{font:16px/1.4 system-ui}
#genes{width:100%;font-size:14px;text-align:right;font-variant-numeric:tabular-nums;border-collapse:collapse}
#genes td,#genes th{padding:5px 2px;border-bottom:1px solid #c9ab7c}
#genes :first-child{text-align:left}
</style>
<main><header><div><small>Research lead &nbsp; / &nbsp; 95 &nbsp; · &nbsp; Inherited learning</small>
<h1>@@AG:fields:h1@@</h1></div><a href="habitats.html">The first senses ↗</a></header>
<nav aria-label="Animal"><button id="pond">@@AG:fields:button@@</button><button id="sea">@@AG:fields:button-2@@</button></nav>
<section>
<div><figure id="stage">
<canvas width="1440" height="1100" aria-label="Tap the polyp or set the direction of sunlight around the larva"></canvas>
<footer><button id="life">@@AG:fields:button-3@@</button><button id="action"></button><button id="clear"></button><button id="pause">@@AG:fields:button-4@@</button>
<button id="step">@@AG:fields:button-5@@</button><button id="reset">@@AG:fields:button-6@@</button><output id="clock"></output></footer>
</figure></div>

<aside>
<div data-material="Inherited strip">Dim the light. Clearing the strip leaves learned sensitivity intact.</div><h2 id="title"></h2>
<p id="practice"></p><output id="fuel"></output>
<div class="row"><button id="faint"></button><button id="forget">@@AG:fields:button-7@@</button></div>
<p id="gain"></p>
<label for="power" id="strength"></label> <output id="amount"></output>
<input id="power" style="width:100%;accent-color:#824120" type="range" min="0" max="100">
<p id="reading"></p>
<article><h2>@@AG:fields:h2@@</h2>
<p id="hint"></p>
<table id="genes"><thead><tr><th>Job</th><th>Learn</th><th>Step</th><th>Half-life</th></tr></thead><tbody></tbody></table>
<p id="lesson"></p>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p@@</p>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p></details></article>
<article><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-4@@</p>
<details><summary>@@AG:fields:summary-2@@</summary><p id="biology"></p>
<p>@@AG:fields:p-5@@</p></details></article></aside>
</section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script><script src="body-kernel.js"></script>
<script src="habitats.js"></script><script src="habitat_genes.js"></script>
<script src="seasons.js"></script><script src="learning_genes.js"></script>
<script src="habitat_view.js"></script><script src="../style/pin.js" data-pin="#stage"></script>
</body></html>
