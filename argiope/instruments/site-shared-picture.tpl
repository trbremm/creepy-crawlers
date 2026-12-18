<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#plate{width:100%;height:auto;display:block}
#speech{font:italic 1.35rem/1.35 Georgia,serif;text-align:center;padding:1rem .5rem;min-height:3em}
#panel label{min-width:5rem}
#panel select{background:transparent;color:inherit;font:inherit;border:1px solid currentColor;border-radius:.32rem;padding:.38rem}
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
<canvas id="plate" width="860" height="580" aria-label="Drawing made from learned contacts"></canvas>
<div id="speech" aria-live="polite">Opening the pupil…</div>
</div>
<div class="cc-side">
<div class="cc-controls" id="panel">
<div class="cc-row"><label for="animal">@@AG:fields:label@@</label><select id="animal"></select></div>
<div class="cc-row"><label for="frame">@@AG:fields:label-2@@</label><select id="frame"></select></div>
<div class="cc-row"><label for="dot">@@AG:fields:label-3@@</label><select id="dot"></select></div>
<div class="cc-row"><button type="button" class="cc-btn on" id="draw">@@AG:fields:button@@</button>
<button type="button" class="cc-btn" id="read">@@AG:fields:button-2@@</button></div>
<div class="cc-row"><button type="button" class="cc-btn" id="swap">@@AG:fields:button-3@@</button>
<button type="button" class="cc-btn" id="clear">@@AG:fields:button-4@@</button></div>
<div class="cc-row"><button type="button" class="cc-btn" id="keep">@@AG:fields:button-5@@</button>
<button type="button" class="cc-btn" id="remove">@@AG:fields:button-6@@</button></div>
</div>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<div class="cc-note">One pupil uses its learned contacts both ways. Only the pixels cross from drawing to reading. The sentence has three fixed slots. The four animals each have one pose.</div>
<details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-5@@ <a href="https://commons.wikimedia.org/wiki/File:WhitePuppy.gif">Orangemonster2k1’s public-domain puppy</a> and three animal studies from Segoe UI Emoji. The pupil learned 24 combinations. It has no examples to open here.</p>
<p>@@AG:fields:p-6@@ <a href="../argiope/shared-picture.html">See the comparison.</a></p></details>
</div></div></main>
<script src="../style/pyro.js"></script>
<script src="brain.js"></script>
<script src="toy.js"></script>
<script src="../style/pin.js" data-pin=".cc-stage"></script>
</body></html>
