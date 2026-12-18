<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
#home{padding:12px 18px;font:1.04rem/1.5 Georgia,serif}
#lesson{border-left:3px solid var(--acc);padding-left:12px}
#panel label{display:block}
#panel .cc-row{margin:.5em 0}
#panel input[type=range]{width:100%;margin:.5rem 0}
#panel input[type=file]{max-width:100%}
#tree{font: .85rem/1.5 monospace;white-space:pre-wrap;overflow-wrap:anywhere}
#panel h2{margin:.2em 0;font:1.35rem Georgia,serif}
#panel button{cursor:pointer}
#panel button:disabled{opacity:.55;cursor:default}
</style>
<link rel="stylesheet" href="../style/site.css">
<script defer src="../style/site.js"></script>
</head><body><main class="cc-wide">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy">
<section class="cc-stage">
<canvas id="board" width="960" height="760" aria-label="Rotating shield, two possible mark locations and the selected tool's observation"></canvas>
<output id="home" aria-live="polite"></output>
</section>
<section class="cc-side" id="panel">
<div class="cc-controls">
<h2>@@AG:fields:h2@@</h2>
<div class="cc-row"><button type="button" class="cc-btn primary" id="counter">@@AG:fields:button@@</button>
<label><input type="checkbox" id="limit"> Allow one probe only</label></div>
<details><summary>@@AG:fields:summary@@</summary>
<label>@@AG:fields:label@@
<input id="recording" style="width:95%;padding:.4em;font-size:1rem" value="2 1 0 11 10 9 8 7 6 5 4 3"></label>
<p>@@AG:fields:p-3@@</p></details>
<p id="trace" role="status"></p>
<p id="lesson"></p>
<div class="cc-row"><button class="cc-btn" id="paint">@@AG:fields:button-2@@</button><button class="cc-btn" id="light">@@AG:fields:button-3@@</button>
<button class="cc-btn" id="clear">@@AG:fields:button-4@@</button></div>
<label for="turn">@@AG:fields:label-2@@ <strong id="degrees"></strong></label>
<input id="turn" type="range" min="0" max="11" value="@@AG:initial:turn@@">
<h2>@@AG:fields:h2-2@@</h2>
<div class="cc-row" id="choose"><button class="cc-btn" data-tool="draw@1">@@AG:fields:button-5@@</button><button class="cc-btn" data-tool="life@1">@@AG:fields:button-6@@</button><button class="cc-btn" data-tool="interval@1">@@AG:fields:button-7@@</button></div>
<p id="why"></p>
<label><input id="both" type="checkbox"> Change both copies of the mark</label>
<div class="cc-row"><button class="cc-btn" id="save">@@AG:fields:button-8@@</button></div>
<label>@@AG:fields:label-3@@ <input type="file" id="open" accept=".json"></label>
<p id="receipt" role="status"></p>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-4@@</p>
<div class="cc-row"><button id="twice" class="cc-btn">@@AG:fields:button-9@@</button>
<button id="thrice" class="cc-btn">@@AG:fields:button-10@@</button></div>
<p id="relay" role="status"></p>
</div>
<details open><summary>@@AG:fields:summary-2@@</summary>
<pre id="tree"></pre>
<p>@@AG:fields:p-5@@</p></details>
<details><summary>@@AG:fields:summary-3@@</summary>
<p>@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@</p>
<p>@@AG:fields:p-8@@</p>
<p>@@AG:fields:p-9@@ <a href="../pattern-garden/">Escher’s pattern garden</a> for a reader that recovers drawing instructions from ink.</p></details>
</section></div></main>
<script src="../style/pyro.js"></script><script src="../two-rings/rings.js"></script>
<script src="discover.js"></script><script src="core.js"></script><script src="tools.js"></script><script src="lab.js"></script>
<script src="../style/pin.js" data-pin=".cc-stage"></script>
</body></html>
