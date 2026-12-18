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
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>

<main>
<header><div><small>DrFrankenstein &nbsp; / &nbsp; BOLT simulation</small><h1>@@AG:fields:h1@@</h1></div>
<div><div class="tag">Beats caught</div><output id="score"></output></div></header>
<section>
<figure id="stage">
<canvas width="1640" height="1120" aria-label="The folded pulse circuit, rolling BOLT and recent beats"></canvas>
<footer><button id="pause" class="primary">@@AG:fields:button@@</button><button id="step">@@AG:fields:button-2@@</button>
<button id="restart">@@AG:fields:button-3@@</button>
<select id="speed" aria-label="Playback speed"><option value="480">@@AG:fields:option@@</option><option value="215" selected>@@AG:fields:option-2@@</option><option value="85">@@AG:fields:option-3@@</option></select></footer>
</figure>
<aside>
<div data-material="A yielding track">Step the ball along the track. Pressure leaves a shallow rut that changes rolling drag.</div>
<p class="compiled-link"><a href="compiled.html">Park the ball with four knocks →</a></p>
<p><a href="ear.html">Grow an ear from incomplete words →</a></p>
<small>Change the beacon</small>
<h2>@@AG:fields:h2@@</h2>
<div class="row"><button id="auto">@@AG:fields:button-4@@</button><button data-n="8">@@AG:fields:button-5@@</button><button data-n="12">@@AG:fields:button-6@@</button><button data-n="16">@@AG:fields:button-7@@</button><button id="skip">@@AG:fields:button-8@@</button></div>
<p><button id="shift">@@AG:fields:button-9@@</button></p>
<p id="source"></p>
<article id="change"><small id="state"></small><h2 id="title"></h2><p id="reason"></p></article>
<article><small>Field notes &nbsp; / &nbsp; tick</small><ul id="events"></ul></article>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p@@</p>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<p><a href="../volume/genome.html">Grow a clock from scratch</a></p></details>
<details><summary>@@AG:fields:yang_title@@</summary>
<p id="yang-sleep">@@AG:fields:yang_body@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-18/0809-yang-replay.md">Check the forecasts</a>.</p></details>
<p>Can a ball remember a floor it crossed without power? After passive practice, changing the grip changed Aurora’s later commands in all three trials. In a separate school test, Aurora escaped 104 of 144 times with adaptive lessons and 112 with fixed lessons. <a href="https://github.com/trbremm/creepy-crawlers/blob/main/pandora/DISTINCTION.md">Try the laboratory comparison</a>.</p>
<details id="school"><summary>@@AG:fields:school-title@@</summary>
<p>@@AG:fields:school-note@@ <a href="../argiope/2026-12-18-0758-hive-school.html">Check the experiments</a>.</p></details>
<details><summary>@@AG:fields:summary-2@@</summary>
<p id="aurora">@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/frankenbolt-aurora/README.md">Give Aurora a life in Dreamscape</a>.</p></details>
<details id="dream-senses"><summary>@@AG:fields:summary-3@@</summary>
<p>@@AG:fields:p-7@@</p>
<p>@@AG:fields:p-8@@</p>
<p>@@AG:fields:p-9@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/pandora/DREAMSCAPE.md">Try the room checks</a>.</p></details>
<details id="lumen"><summary>@@AG:fields:summary-4@@</summary>
<p>@@AG:fields:p-10@@</p>
<p>@@AG:fields:p-11@@</p>
<p><a href="https://github.com/trbremm/creepy-crawlers/tree/main/frankenbolt-lumen">Try a blocked push and change its direction</a></p></details>
</aside></section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js" data-reference></script>
<script src="../style/pyro.js"></script><script src="parts.js"></script><script src="live.js"></script><script src="view.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script></body></html>
