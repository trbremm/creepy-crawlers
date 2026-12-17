<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<link rel="stylesheet" href="../style/pyro.css">
<style>
body{background:#f8eedb;color:#482918;margin:auto;max-width:1180px;padding:1rem;font:17px/1.53 Georgia,serif}
main{display:grid;grid-template-columns:1.75fr 1fr;gap:2rem;align-items:start}
figure{margin:0;position:sticky;top:12px}canvas{width:100%;border-radius:8px;display:block}
h1{font-size:clamp(34px,5vw,62px);line-height:1;margin:24px 0}
h2{font-size:23px;margin:0 0 8px}a{color:#773b20}input{width:100%;accent-color:#753918}
button{color:inherit;background:#f9e1b5;border:1px solid #936443;border-radius:20px;padding:9px 16px;font:inherit;cursor:pointer}
output,figcaption,table,small{font:14px/1.6 system-ui}output{float:right}figcaption{padding:9px 0}
table{width:100%;border-collapse:collapse;text-align:right}td,th{padding:6px;border-bottom:1px solid #bc9267}td:first-child,th:first-child{text-align:left}
@media(max-width:770px){main{display:block}figure{position:static}section{margin-top:20px}}
</style></head><body>
<style id="cc-home-style">.cc-home{display:inline-flex;align-items:center;gap:6px;margin:10px 0 0 12px;padding:5px 12px 5px 10px;border:1px solid #ddd2bf;border-radius:999px;background:#fbf8f1;color:#7a3b1e;font:600 14px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;position:relative;z-index:50}.cc-home:hover{background:#7a3b1e;color:#fbf8f1;border-color:#7a3b1e}.cc-home svg{width:15px;height:15px}@media (prefers-color-scheme:dark){.cc-home{background:#211c16;border-color:#3a3128;color:#d9925f}.cc-home:hover{background:#d9925f;color:#211c16}}</style>
<a class="cc-home" href="../" title="Back to the home page"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5M4 6.5V13.5h3V10h2v3.5h3V6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>Home</a>
<style>canvas{touch-action:none;cursor:crosshair}button{margin:4px 1px;padding:8px 13px}#read{font:600 16px system-ui}section p{margin:10px 0 18px}</style>
<h1>@@AG:fields:h1@@</h1>
<main><figure><canvas width="820" height="610" aria-label="Drag a path across the socket on the left. The right dial shows the contact orientation."></canvas>
<figcaption id="read" aria-live="polite"></figcaption></figure>
<section><h2>@@AG:fields:h2@@</h2>
<div data-material="Socket lining">Try a loop, then retrace it.</div>
<p>@@AG:fields:p@@</p>
<button id="circle">@@AG:fields:button@@</button><button id="back">@@AG:fields:button-2@@</button>
<button id="again">@@AG:fields:button-3@@</button><button id="clear">@@AG:fields:button-4@@</button>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<label>@@AG:fields:label@@ <output id="scale"></output><input id="gain" type="range" min="10" max="200" value="@@AG:initial:gain@@"></label>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@</p>
<a href="tuning.html#receiver">Try the second volume</a></section></main>
<script src="../style/pyro.js"></script><script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="contact.js"></script>
<script src="../style/pin.js" data-pin="figure"></script></body></html>
