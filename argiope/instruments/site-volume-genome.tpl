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

<main>
<header><div><small>DrFrankenstein &nbsp; / &nbsp; A growing circuit</small><h1>@@AG:fields:h1@@</h1></div>
<div class="row"><label>@@AG:fields:label@@ <select id="period" aria-label="Ticks between flashes"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option selected>@@AG:fields:option-3@@</option><option>@@AG:fields:option-4@@</option><option>@@AG:fields:option-5@@</option><option>@@AG:fields:option-6@@</option><option>@@AG:fields:option-7@@</option></select> ticks.</label>
<button id="grow" class="primary">@@AG:fields:button@@</button></div></header>
<section>
<figure id="stage">
<canvas width="1520" height="970" aria-label="A chain folds and a signed pulse travels cell by cell. The lamp marks positive returns."></canvas>
<footer><button id="pause">@@AG:fields:button-2@@</button><button id="step">@@AG:fields:button-3@@</button>
<button id="seed">@@AG:fields:button-4@@</button><button id="contact">@@AG:fields:button-5@@</button></footer>
</figure>
<aside>
<div data-material="Light-sensitive patch">Compare four and eight ticks. Can the patch relax enough to see the next flash?</div>
<div class="row"><label>@@AG:fields:label-2@@ <select id="glow"><option>@@AG:fields:option-8@@</option><option>@@AG:fields:option-9@@</option><option>@@AG:fields:option-10@@</option></select> ticks</label>
<button id="burst">@@AG:fields:button-6@@</button></div>
<p id="detector"></p>
<p>@@AG:fields:p@@</p>
<div id="phase" class="tag"></div><h2 id="heading"></h2>
<p id="note"></p>
<output id="cost"></output>
<article><small>Try it</small><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p></article>
<p><a href="colonies.html">What if a whole cluster could copy itself?</a> Watch four populations share two flashes.</p>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<p><a href="../frankenbolt/index.html">Watch Frankenbolt refold this clock while rolling</a> · <a href="seams.html">Explore other seams</a></p></details>
</aside></section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script><script src="genome-bank.js"></script>
<script src="genome.js"></script><script src="../style/pin.js" data-pin="#stage"></script>
</body></html>

