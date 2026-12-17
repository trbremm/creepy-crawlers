<!doctype html>
<html lang="en"><head>
<link rel="icon" href="../volume/slits.svg"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui}
main{width:min(1120px,94%);margin:16px auto 60px}header,.bar{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px}
header{border-bottom:1px solid var(--line);padding-bottom:18px;margin-bottom:20px}
h1,h2{font:normal 28px/1.1 Georgia,serif;letter-spacing:-.03em;margin:0}h1{font-size:clamp(36px,5vw,60px)}
small,output{font:bold 12px/1.5 system-ui;letter-spacing:.11em;text-transform:uppercase;color:var(--acc)}
section{display:grid;grid-template-columns:minmax(0,1.8fr) minmax(300px,1fr);gap:clamp(18px,4vw,48px)}
figure{margin:0;align-self:start;position:sticky;top:8px}
canvas{display:block;width:100%;aspect-ratio:720/460;border:1px solid #aa8252;border-radius:12px;}
#stage{max-width:min(100%,calc(100vh - 100px));margin:auto}
figcaption{display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;padding-top:8px;font-size:14px}
button{color:inherit;background:var(--panel);border:1px solid var(--line);border-radius:24px;padding:9px 16px;font:bold 15px system-ui;cursor:pointer}
button:hover{border-color:var(--acc)}button[aria-pressed=true]{background:var(--ink);color:var(--panel);}
p{margin:8px 0 16px}article{padding:18px 0;border-top:1px solid var(--line);margin-top:16px}
input{width:100%;accent-color:var(--acc);margin:12px 0}label{font-weight:600}a{color:var(--acc)}
output{display:block;text-transform:none;font:600 15px/1.5 system-ui;letter-spacing:normal;min-height:3.5em;font-variant-numeric:tabular-nums}aside .bar{justify-content:flex-start}
@media(max-width:760px){main{padding-bottom:min(48vw,260px)}section{display:block}figure{position:relative;top:0}aside{margin-top:16px}button{padding:8px 13px}#stage{max-width:100%}}
</style></head><body>
<style id="cc-home-style">.cc-home{display:inline-flex;align-items:center;gap:6px;margin:10px 0 0 12px;padding:5px 12px 5px 10px;border:1px solid #ddd2bf;border-radius:999px;background:#fbf8f1;color:#7a3b1e;font:600 14px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;position:relative;z-index:50}.cc-home:hover{background:#7a3b1e;color:#fbf8f1;border-color:#7a3b1e}.cc-home svg{width:15px;height:15px}@media (prefers-color-scheme:dark){.cc-home{background:#211c16;border-color:#3a3128;color:#d9925f}.cc-home:hover{background:#d9925f;color:#211c16}}</style>
<a class="cc-home" href="../" title="Back to the home page"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5M4 6.5V13.5h3V10h2v3.5h3V6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>Home</a>
<main>
<header><h1>@@AG:fields:h1@@</h1><small>Moiré · two striped screens</small></header>
<section>
<figure>
<div id="stage"><canvas role="img" width="1440" height="920" aria-label="Two rows of light falling on the same shutters. Readings follow below."></canvas></div>
<figcaption>@@AG:fields:figcaption@@</figcaption>
</figure>
<aside>
<div data-material="Flexible shutters">Hold for 12 ticks. Compare light through the yielding shutters with the exact readings on the board.</div>
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p@@</p>
<label for="slip">@@AG:fields:label@@ <span id="amount"></span> of a step</label>
<input id="slip" type="range" min="0" max="64" value="@@AG:initial:slip@@">
<output id="result" for="slip"></output>
<p><button id="load">@@AG:fields:button@@</button> <output id="flex"></output></p>
<div class="bar" role="group" aria-label="Open or close a window">
<button aria-pressed="true" data-center="0">@@AG:fields:button-2@@</button>
<button aria-pressed="false" data-center="14">@@AG:fields:button-3@@</button>
<button id="reset">@@AG:fields:button-4@@</button>
</div>
<p>@@AG:fields:p-2@@</p>
<article><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-6@@</p>
</details></article>
<a href="../notes/#windows">How much light is enough?</a> · <a href="../journal/#windows">The experiment</a>
</aside></section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script>
<script src="windows.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script></body></html>
