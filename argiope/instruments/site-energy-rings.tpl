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
<style>canvas{touch-action:none;cursor:crosshair}button{margin:4px;padding:8px 13px}button[aria-pressed=true]{background:#64381e;color:#fff4db}label{display:block;margin:18px 0}#meter{display:block}</style>
<h1>@@AG:fields:h1@@</h1>
<main><figure><canvas width="640" height="640" aria-label="Drag to relocate the centre of the circular gratings"></canvas>
<figcaption id="meter"></figcaption></figure>
<section><h2>@@AG:fields:h2@@</h2>
<div data-material="Two flexible gratings">Drag the centre or hold the pattern. Both sheets remember the last bends. Set Bend to zero to see the unwarped overlap.</div>
<p>@@AG:fields:p@@</p>
<button data-k="0">@@AG:fields:button@@</button><button data-k="1">@@AG:fields:button-2@@</button><button data-k="2">@@AG:fields:button-3@@</button>
<label>@@AG:fields:label@@ <output id="angle"></output><input id="a" type="range" min="0" max="25" step=".1" value="@@AG:initial:a@@"></label>
<label>@@AG:fields:label-2@@ <output id="pitch"></output><input id="b" type="range" min="0" max="30" step=".5" value="@@AG:initial:b@@"></label>
<label>@@AG:fields:label-3@@ <output id="bend"></output><input id="d" type="range" min="0" max="2" step=".01" value="@@AG:initial:d@@"></label>
<label>@@AG:fields:label-4@@ <output id="fine"></output><input id="f" type="range" min="0" max="100" value="@@AG:initial:f@@"></label>
<button id="hold">@@AG:fields:button-4@@</button><button id="reset">@@AG:fields:button-5@@</button>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<a href="contact.html">A bend that remembers</a></section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script><script src="rings.js"></script>
<script src="../style/pin.js" data-pin="figure"></script></body></html>
