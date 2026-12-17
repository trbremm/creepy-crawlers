<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.48 system-ui,sans-serif}
main{width:min(1210px,94%);margin:18px auto 80px}
header,.row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
header{justify-content:space-between;margin-bottom:20px}
h1,h2{font-family:Georgia,serif;letter-spacing:-.03em;line-height:1.1;margin:0}
h1{font-size:clamp(34px,4.4vw,60px)} h2{font-size:26px;margin:6px 0 12px}
small,.tag{font-weight:700;color:var(--acc);letter-spacing:.13em;font-size:12px;text-transform:uppercase}
p{margin:7px 0 12px} .muted,summary{color:var(--dim);font-size:14px}
.stage{display:grid;grid-template-columns:1.55fr 1fr;gap:32px;align-items:start}
.view{position:sticky;top:10px}
#plate{border-radius:14px;overflow:hidden;border:1px solid var(--line);background:var(--wood)}
canvas{display:block;width:100%;height:auto}
button,select,input,textarea{font:inherit;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:7px;padding:7px 11px;max-width:100%}
button,select,summary{cursor:pointer} button:hover,select:hover{border-color:var(--acc)}
[aria-pressed=true],.primary{background:var(--ink);color:var(--bg)}
textarea,pre{font:14px/1.45 Consolas,monospace;width:100%;overflow-wrap:anywhere;white-space:pre-wrap}
textarea{resize:vertical} pre{max-height:330px;overflow:auto}
section{padding:18px 0;border-top:1px solid var(--line)}
section:first-child{padding-top:0;border:0}
.row{margin:10px 0} label{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.part{display:flex;gap:8px;align-items:center;border-bottom:1px dotted var(--line);padding:6px 0}
.part button{font-size:14px;padding:5px 9px}.part span{flex:1;overflow-wrap:anywhere}
.part input{accent-color:var(--acc);width:18px;height:18px}
#count{font: bold 23px Georgia;color:var(--acc)}
details{margin:12px 0} summary{font-weight:600}
#diagnostic,#error{color:var(--ember);overflow-wrap:anywhere}
#tick{margin-left:auto} #hint{max-width:64ch}
@media(max-width:850px){.stage{display:block}.view{position:static}aside{margin-top:24px}header{gap:16px}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>

<main>
<header><div><small>Creepy Crawlers &nbsp; / &nbsp; Genome lab</small><h1>@@AG:fields:h1@@</h1></div>
<div class="row" id="tabs"><button>@@AG:fields:button@@</button><button>@@AG:fields:button-2@@</button><button>@@AG:fields:button-3@@</button><button>@@AG:fields:button-4@@</button><button>@@AG:fields:button-5@@</button></div></header>
<div class="stage">
<div class="view">
<div id="plate"><canvas width="1440" height="920" id="board" aria-label="Organism growing from inputs on the left to its answer on the right"></canvas></div>
<div id="signals" class="row"></div>
<div id="copies" hidden><label>@@AG:fields:label@@ <input type="range" min="1" max="8" value="@@AG:initial:depth@@" id="depth"><output id="number"></output></label></div>
<div class="row"><button id="step" class="primary">@@AG:fields:button-6@@</button><button id="reset">@@AG:fields:button-7@@</button><strong id="tick" aria-live="polite"></strong></div>
<div class="row"><button id="discover">@@AG:fields:button-8@@ &amp; @@AG:fields:button-9@@</button><button id="lag" hidden>@@AG:fields:button-10@@</button><b id="state"></b></div>
<div id="finding" aria-live="polite"></div>
<details id="audit" hidden><summary>@@AG:fields:summary@@</summary><pre id="witnesses"></pre></details>
<p id="hint"></p><p id="diagnostic" role="status"></p>
<details><summary>@@AG:fields:summary-2@@</summary><pre id="trace"></pre></details>
</div>
<aside>
<div data-material="Branch changes">Try loading twice, waiting and reversing.</div><div data-receiver="Each changed memory state loads positive. Unchanged states load negative."></div>
<section><small>01 &nbsp; The shelf</small><h2>@@AG:fields:h2@@</h2>
<p class="muted">@@AG:fields:p@@</p>
<div id="parts"></div>
<div class="row"><button id="new">@@AG:fields:button-11@@</button><button id="restore">@@AG:fields:button-12@@</button></div>
<details id="editor"><summary>@@AG:fields:summary-3@@</summary>
<p class="muted">@@AG:fields:p-2@@</p>
<pre id="domains"></pre><textarea id="part" rows="9" aria-label="Part JSON"></textarea>
<button id="save">@@AG:fields:button-13@@</button></details>
<p id="error" role="alert"></p>
</section>
<section><small>02 &nbsp; The language</small><h2>@@AG:fields:h2-2@@</h2>
<div id="count"></div><p class="muted">@@AG:fields:p-3@@</p>
<label id="browse">@@AG:fields:label-2@@ <select id="trees"></select></label>
<pre id="grammar"></pre>
<details><summary>@@AG:fields:summary-4@@</summary><pre id="guide"></pre></details>
<button id="download">@@AG:fields:button-14@@ &amp; @@AG:fields:button-15@@</button>
<p id="chomsky" class="muted">@@AG:fields:p-4@@ <code>a | b &amp; c</code> with <code>(a | b) &amp; c</code> and find inputs that make them disagree. <a href="https://github.com/trbremm/creepy-crawlers/tree/codex/cajal-school-1217/chomsky">Try the compiler locally</a>.</p>
</section>
<section><small>03 &nbsp; The genome</small><h2>@@AG:fields:h2-3@@</h2>
<textarea id="genome" rows="4" aria-label="Genome JSON"></textarea>
<div class="row"><button class="primary" id="grow">@@AG:fields:button-16@@</button><button id="swap">@@AG:fields:button-17@@</button><button id="witness">@@AG:fields:button-18@@</button></div>
<label>@@AG:fields:label-3@@ <select id="mutations"></select></label>
<div class="row"><button id="fold">@@AG:fields:button-19@@</button><button id="open">@@AG:fields:button-20@@</button></div>
<p class="muted">@@AG:fields:p-5@@</p>
<details><summary>@@AG:fields:summary-5@@</summary><textarea id="raw" rows="12" aria-label="Shelf JSON"></textarea><button id="import">@@AG:fields:button-21@@</button></details>
</section>
</aside></div></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script><script src="core.js"></script><script src="fold.js"></script>
<script src="samples.js"></script><script src="silence.js"></script><script src="memory.js"></script><script src="play.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script></body></html>

