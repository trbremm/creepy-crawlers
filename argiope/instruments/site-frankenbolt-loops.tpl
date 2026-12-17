<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;background:#f6ebd5;color:#422611;font:16px/1.48 system-ui,sans-serif;color-scheme:light}
main{width:min(1210px,94%);margin:10px auto 55px}
header,footer,.row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
header{margin-bottom:18px;border-bottom:1px solid #c9ab7c;padding-bottom:15px;justify-content:space-between}
h1,h2{font-family:Georgia,serif;margin:0;line-height:1.1}h1{font-size:clamp(35px,5vw,56px);letter-spacing:-.04em}
h2{font-size:25px;margin:6px 0 10px}p{margin:8px 0 14px}
small,.tag{font:700 12px/1.4 system-ui;letter-spacing:.13em;text-transform:uppercase;color:#824120}
section{display:grid;grid-template-columns:minmax(0,2.4fr) minmax(305px,1fr);gap:26px}
figure{margin:0;position:sticky;top:8px;align-self:start;border-radius:16px;overflow:hidden;background:#efdbb6;border:1px solid #b99869;box-shadow:0 6px 20px #59300c14}
canvas{display:block;width:100%;height:auto}
footer{padding:10px 12px;background:#fff7e6;border-top:1px solid #c9ab7c}
button,select{font:bold 15px system-ui;color:#582d18;background:#fff9e9;border:1px solid #a87c52;border-radius:24px;padding:9px 14px;cursor:pointer}
button:hover,select:hover{background:#f5d6a1}button:disabled{opacity:.55;cursor:default}
.primary,button[aria-pressed=true]{color:#fff7e6;background:#843912;border-color:#843912}.primary:hover{background:#602608}
#speed{margin-left:auto}#change{min-height:110px}
aside{padding-top:2px}article{border-top:1px solid #c9ab7c;padding-top:13px;margin-top:12px}
a{color:#813911}details{font-size:15px}summary{cursor:pointer;font-weight:bold}
#events{padding:0;list-style:none;font-size:15px;min-height:120px}li{display:flex;gap:10px;margin-bottom:6px}
li b{min-width:34px;color:#8a3b1e;font-variant-numeric:tabular-nums}
#score{font:19px Georgia,serif;color:#69381c}
@media(max-width:850px){section{display:block}figure{position:relative;top:0}aside{margin-top:14px}main{margin-top:8px}header{gap:10px}footer{gap:5px;padding:8px}button,select{padding:8px 10px;font-size:14px}#change{min-height:0}#events{min-height:0}}
@media(max-width:850px){html{scroll-padding-bottom:36vh}main{padding-bottom:36vh}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>

<main>
<header><div><small>Frankenbolt / Motion bench</small><h1>@@AG:fields:h1@@</h1></div>
<a href="motion.html">Back to the motion bench</a></header>
<section>
<figure id="stage">
<canvas width="1440" height="920" aria-label="Trust after each impact and the remaining vibration"></canvas>
<footer><button id="start" class="primary">@@AG:fields:button@@</button><button id="cancel" disabled>@@AG:fields:button-2@@</button>
<output id="cue" aria-live="polite"></output></footer>
</figure>
<aside>
<div data-material="Table vibration">Double a simulated knock. Each run starts with a fresh surface. Phone and file data bypass it.</div>
<small>Growing ear / one sample ahead</small>
<h2 id="result"></h2>
<p id="info"></p>
<div class="row"><button id="prev">@@AG:fields:button-3@@</button><button id="next" class="primary">@@AG:fields:button-4@@</button></div>
<p id="explain"></p>
<article><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p@@</p>
<label>@@AG:fields:label@@ <output id="hz">15 Hz</output><input type="range" min="4" max="22" value="@@AG:initial:freq@@" id="freq" style="width:100%"></label>
<div class="row"><button id="sim">@@AG:fields:button-5@@</button><button id="extra" aria-pressed="false">@@AG:fields:button-6@@</button></div>
<p>@@AG:fields:p-2@@</p></article>
<article><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-3@@ <b>table beside the phone</b> gently, about once per second. Repeat for the test. Keep this page visible.</p>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<div class="row"><button id="save" disabled>@@AG:fields:button-7@@</button><button id="clear" disabled>@@AG:fields:button-8@@</button></div>
<p><label>@@AG:fields:label-2@@<br><input type="file" id="file" accept=".csv,text/csv" style="max-width:100%"></label></p>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-6@@</p></details></article>
<details><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-7@@</p>
<p>@@AG:fields:p-8@@</p>
<p>@@AG:fields:p-9@@</p></details>
</aside></section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script><script src="vibration.js"></script>
<script src="trust.js"></script><script src="loops.js"></script><script src="capture.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script></body></html>
