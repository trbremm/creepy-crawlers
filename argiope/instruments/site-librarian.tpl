<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#bench{max-width:1180px;margin:2em auto;padding:0 4%;line-height:1.55}
#bench .cc-stage{background:none;box-shadow:none}
#plate{border-radius:14px;overflow:hidden}
#board{cursor:pointer}
#bench .cc-side{min-width:0}
#bench h2,#bench p{margin:0 0 .45em}
#bench .cc-lede{margin-bottom:1.2em}
#bench .cc-row{margin:.65em 0}
#bench label{display:block;margin:.5em 0}
#bench select{font:inherit;color:inherit;background:var(--panel);border:1px solid var(--line);padding:.3em;border-radius:6px;max-width:100%}
#bench section{border-top:1px solid var(--line);padding-top:.6em}
#bench pre,#bench output{white-space:pre-wrap;overflow-wrap:anywhere;display:block}
#bench pre{font-size:.9em}
#bench output{font-size:1.1em}
#bench button:disabled{opacity:.55}
#bench summary{cursor:pointer}
#bench .cc-note{margin-top:0}
#bench .cc-more-text{margin:0}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main id="bench">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy">
<div class="cc-stage">
<div id="plate"><canvas id="board" width="1280" height="960" aria-label="Eight questions and four machines. Each filled bead predicts a light."></canvas></div>
<div class="cc-row">
<button class="cc-btn primary" id="step">@@AG:fields:button@@</button>
<button class="cc-btn" id="reset">@@AG:fields:button-2@@</button>
<select id="manual" aria-label="Pick your own question"></select>
<button class="cc-btn" id="ask">@@AG:fields:button-3@@</button>
</div>
<output class="cc-note" id="trace" aria-live="polite"></output>
</div>
<aside class="cc-side">
<section>
<h2>@@AG:fields:h2@@</h2>
<label>@@AG:fields:label@@ <select id="shelf">
<option value="sparse">@@AG:fields:option@@</option>
<option value="repeat">@@AG:fields:option-2@@</option>
<option value="opposite">@@AG:fields:option-3@@</option>
<option value="temporal">@@AG:fields:option-4@@</option>
<option value="twins">@@AG:fields:option-5@@</option>
<option value="self">@@AG:fields:option-6@@</option>
<option value="hive">@@AG:fields:option-7@@</option>
<option value="missing">@@AG:fields:option-8@@</option>
</select></label>
<label>@@AG:fields:label-2@@ <select id="target"></select></label>
<p id="hint"></p>
<p>@@AG:fields:p-3@@</p>
</section>
<section>
<h2>@@AG:fields:h2-2@@</h2>
<label>@@AG:fields:label-3@@ <select id="inspect"></select></label>
<pre id="gene"></pre>
<p id="link"></p>
<details><summary>@@AG:fields:summary@@</summary>
<pre id="tree"></pre>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<a href="../basis/">Visit the gate shelf</a>
</details>
</section>
<details class="cc-more-text" id="lab">
<summary>@@AG:fields:summary-2@@</summary>
<label>@@AG:fields:label-4@@ <select id="order">
<option value="pair">@@AG:fields:option-9@@</option>
<option value="tree">@@AG:fields:option-10@@</option>
<option value="bare">@@AG:fields:option-11@@</option>
<option value="invert">@@AG:fields:option-12@@</option>
<option value="reverse">@@AG:fields:option-13@@</option>
</select></label>
<label>@@AG:fields:label-5@@ <select id="wire"><option value="straight">@@AG:fields:option-14@@</option><option value="mirror">@@AG:fields:option-15@@</option><option value="repair">@@AG:fields:option-16@@</option></select></label>
<label><input type="checkbox" id="cut"> Remove the delay from shelf machines</label>
<label><input type="checkbox" id="macro"> Install Scavenger’s difference gate</label>
<details id="archive"><summary>@@AG:fields:summary-3@@</summary>
<p>@@AG:fields:p-6@@</p>
<label>@@AG:fields:label-6@@ <select id="port"><option value="none">@@AG:fields:option-17@@</option><option value="high">@@AG:fields:option-18@@</option><option value="low">@@AG:fields:option-19@@</option></select></label>
<output id="found"></output>
<p>@@AG:fields:p-7@@</p></details>
<p id="cost"></p>
<table class="cc-claims"><caption>Live comparison for this shelf</caption>
<thead><tr><th>Order</th><th>Correct</th><th>Wrong</th><th>Ties</th><th>Empty</th></tr></thead>
<tbody id="scores"></tbody></table>
<p>@@AG:fields:p-8@@</p>
<p>@@AG:fields:p-9@@</p>
<p>@@AG:fields:p-10@@</p>
<button class="cc-btn" id="verify">@@AG:fields:button-4@@</button>
<output id="result" aria-live="polite"></output>
</details>
</aside>
</div>
</main>
<script src="../style/pyro.js"></script>
<script src="genome.js"></script>
<script src="bench.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script>
</body></html>
