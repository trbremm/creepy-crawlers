<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="bench.css">
<style>
#bench .dial {display:grid;grid-template-columns:1fr minmax(70px,1fr) 4ch;align-items:center;gap:.6em}
#bench .dial input {min-width:0;width:100%}
#bench .dial b {text-align:right;font-variant-numeric:tabular-nums}
#bench #ledger {max-height:17em;overflow:auto;padding-left:1.9em}
#bench #ledger li {margin-bottom:.4em}
#bench #shelf {font-family:monospace}
#bench canvas {cursor:crosshair}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main id="bench">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<p><a href="dial.html">Ouroboros III · Set a limit on the next decision</a></p>
<div class="cc-toy">
<div class="cc-stage">
<div id="plate"><canvas id="garden" width="720" height="514" aria-label="Possible rules feeding four lamps, with a trail of changes to the reserve. Select a pod or use the rule menu."></canvas></div>
<div class="cc-row">
<button class="cc-btn" id="run">@@AG:fields:button@@</button>
<button class="cc-btn" id="step">@@AG:fields:button-2@@</button>
<button class="cc-btn" id="back">@@AG:fields:button-3@@</button>
<button class="cc-btn" id="reset">@@AG:fields:button-4@@</button>
<button class="cc-btn" id="replay">@@AG:fields:button-5@@</button>
</div>
<output id="note" aria-live="polite"></output>
</div>
<aside class="cc-side">
<section>
<h2>@@AG:fields:h2@@</h2>
<p id="status"></p>
<div class="cc-row">
<button class="cc-btn" id="suspended">@@AG:fields:button-6@@</button>
<button class="cc-btn" id="exception">@@AG:fields:button-7@@</button>
<button class="cc-btn" id="feed">@@AG:fields:button-8@@</button>
</div>
<div id="prices"></div>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
</section>
<section>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-5@@</p>
<label>@@AG:fields:label@@ <select id="shelf"></select></label>
<pre id="ancestry"></pre>
<div class="cc-row">
<button class="cc-btn" id="remove">@@AG:fields:button-9@@</button>
<button class="cc-btn" id="forget">@@AG:fields:button-10@@</button>
<button class="cc-btn" id="table">@@AG:fields:button-11@@</button>
</div>
</section>
<section>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-6@@</p>
<div id="initial"></div>
<p>@@AG:fields:p-7@@</p>
<div class="cc-row">
<button class="cc-btn" id="ignite">@@AG:fields:button-12@@</button>
<button class="cc-btn" id="inherit">@@AG:fields:button-13@@</button>
</div>
<p id="legacy"></p>
</section>
<details class="cc-more-text" open>
<summary>@@AG:fields:summary@@</summary>
<pre id="costs"></pre>
<ol id="ledger" reversed></ol>
</details>
<details class="cc-more-text">
<summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-8@@</p>
<p>@@AG:fields:p-9@@</p>
<p>@@AG:fields:p-10@@</p>
<p>@@AG:fields:p-11@@</p>
<p><a href="./">Grow the original observer</a> · <a href="lab.html#panels">Try the three-job comparison</a></p>
</details>
</aside>
</div>
</main>
<script src="../style/pyro.js"></script>
<script type="module" src="metabolism-view.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script>
</body></html>
