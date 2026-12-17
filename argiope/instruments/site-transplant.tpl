<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
*{box-sizing:border-box}.cc-side,.cc-stage{min-width:0}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}
select{max-width:100%;padding:5px;font:inherit;color:inherit;background:var(--panel);border:1px solid var(--line);border-radius:5px}
#caption{padding:10px 18px;font-size:18px}#guess{padding:0 16px 14px}label{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}
.cc-side p{margin:0}.cc-stage .cc-row{justify-content:center}#feedback{min-height:3em}summary{cursor:pointer}
</style>
<link rel="stylesheet" href="../style/pyro.css"><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script></head><body>
<main class="cc-wide">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy"><div class="cc-stage" id="board">
<canvas id="stage" width="840" height="460" aria-label="Two sources, an address and a reader"></canvas>
<div id="caption"></div><div id="guess" class="cc-row"></div></div>
<div class="cc-side"><div class="cc-controls">
<label>@@AG:fields:label@@ <select id="world"><option value="smol">@@AG:fields:option@@</option><option value="qwen">@@AG:fields:option-2@@</option></select></label>
<label>@@AG:fields:label-2@@ <select id="arm"></select></label>
<label>@@AG:fields:label-3@@ <select id="goal"></select></label>
<div class="cc-row" id="cells"></div>
<div class="cc-row"><button class="cc-btn" id="swap">@@AG:fields:button@@</button><button class="cc-btn" id="injure">@@AG:fields:button-2@@</button><button class="cc-btn" id="heal">@@AG:fields:button-3@@</button></div>
<button class="cc-btn" id="reset">@@AG:fields:button-4@@</button>
</div>
<button class="cc-btn" id="compare">@@AG:fields:button-5@@</button>
<p>@@AG:fields:p-3@@</p>
<button class="cc-btn" id="covered">@@AG:fields:button-6@@</button>
<div class="cc-note" id="feedback" aria-live="polite"></div>
<div id="episode" hidden><b>After the first move</b><div class="cc-row" id="truth"></div>
<p id="outcome"></p></div>
<p>@@AG:fields:p-4@@</p>
<details class="cc-more-text" open><summary>@@AG:fields:summary@@</summary><pre id="prompt"></pre></details>
<details class="cc-more-text"><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-5@@</p>
<pre id="gene"></pre><p>@@AG:fields:p-6@@</p></details>
<details class="cc-more-text"><summary>@@AG:fields:summary-3@@</summary>
<table class="cc-claims"><thead><tr><th>First move</th><th>Smol</th><th>Qwen</th></tr></thead><tbody id="matrix"></tbody></table>
<p>@@AG:fields:p-7@@</p></details>
</div></div></main>
<script src="../style/pyro.js"></script><script src="records.js"></script><script src="lab.js"></script>
<script src="../style/pin.js" data-pin="#board"></script></body></html>
