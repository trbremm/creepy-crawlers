<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#plate{width:100%;height:auto;display:block}
#speech{font:italic 1.25rem/1.35 Georgia,serif;text-align:center;padding:.5rem}
#size{text-align:center;font-variant-numeric:tabular-nums;padding:.5rem}
#panel,.cc-side,.cc-row{min-width:0}
#panel select{min-width:0;max-width:100%;background:transparent;color:inherit;font:inherit;border:1px solid currentColor;border-radius:.32rem;padding:.38rem}
#change{min-height:3.4em}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="cc-wide">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy">
<div class="cc-stage">
<canvas id="plate" width="920" height="510" aria-label="Drawing and map of the areas with extra cells"></canvas>
<div id="speech" aria-live="polite">Opening the pupil…</div>
<div id="size"></div>
</div>
<div class="cc-side">
<div class="cc-controls" id="panel">
<div class="cc-row"><button type="button" class="cc-btn on" id="soft">@@AG:fields:button@@</button>
<button type="button" class="cc-btn" id="sharp">@@AG:fields:button-2@@</button></div>
<div class="cc-row"><label for="subject">@@AG:fields:label@@</label><select id="subject"></select></div>
<div class="cc-row"><button type="button" class="cc-btn" id="restart">@@AG:fields:button-3@@</button>
<button type="button" class="cc-btn" id="birth">@@AG:fields:button-4@@</button></div>
</div>
<p id="change" role="status">@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<div class="cc-note">The pupil reads the pixels it just drew. Words fit a fixed sentence. Extra cells improved detail in our tests. A small fixed mesh also read the pictures correctly.</div>
<details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-5@@ <a href="https://commons.wikimedia.org/wiki/File:WhitePuppy.gif">Orangemonster2k1’s public-domain puppy</a> and three animal symbols from your browser. Local fonts can change the results. Reopening carries the current memory in this tab. Reloading resets it.</p>
<p><a href="../argiope/picture-growth.html">Inspect the experiment</a> or <a href="../shared-picture/">test the earlier fixed brain</a>.</p></details>
</div></div></main>
<script src="../style/pyro.js"></script>
<script src="brain.js"></script>
<script src="exposure.js"></script>
<script src="toy.js"></script>
<script src="../style/pin.js" data-pin=".cc-stage"></script>
</body></html>
