<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#plate{width:100%;height:auto;display:block}
#panel,.cc-side,.cc-row{min-width:0}
#panel select{box-sizing:border-box;min-width:0;max-width:100%;background:transparent;color:inherit;font:inherit;border:1px solid currentColor;border-radius:.32rem;padding:.38rem}
#price{min-width:0;max-width:100%;accent-color:#854526}
#verdict{padding:.75rem 1rem;line-height:1.55;min-height:3em}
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
<canvas id="plate" width="920" height="600" aria-label="Two recovered drawings and the number of divided checkerboard regions"></canvas>
<div id="verdict" aria-live="polite">Ready for a lesson.</div>
</div>
<div class="cc-side">
<div class="cc-controls" id="panel">
<div class="cc-row"><label for="noise">@@AG:fields:label@@</label><select id="noise">
<option value="linked">@@AG:fields:option@@</option>
<option value="fixed">@@AG:fields:option-2@@</option>
<option value="flicker">@@AG:fields:option-3@@</option>
<option value="mixed">Puppy only</option>
</select></div>
<div class="cc-row"><label for="view">@@AG:fields:label-2@@</label><select id="view">
<option value="fresh">@@AG:fields:option-4@@</option>
<option value="repeat">@@AG:fields:option-5@@</option>
<option value="moving">@@AG:fields:option-6@@</option>
</select></div>
<div class="cc-row"><label for="rule">@@AG:fields:label-3@@</label><select id="rule">
<option value="agreement">@@AG:fields:option-7@@</option>
<option value="average">@@AG:fields:option-8@@</option>
<option value="predict">@@AG:fields:option-9@@</option>
<option value="ask">Ask for a look</option>
</select></div>
<div id="pricing" hidden>
<div class="cc-row"><label for="price">Price per look · <output for="price" id="amount">0.08</output></label>
<input id="price" type="range" min="0" max="0.4" step="0.01" value="0.08"></div>
<p>Choose <strong>Puppy only</strong> to put checks on six lessons and gray patches on the other eighteen. The left pupil spends the same amount at random. The right pupil asks when fine contrast exceeds its usual level by enough to pay the price. Both learn from the first view. <a href="../argiope/picture-look.html">Compare the paid trials</a>.</p>
</div>
<div class="cc-row"><button type="button" class="cc-btn on" id="train">@@AG:fields:button@@</button></div>
</div>
<p id="comparison">@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<div class="cc-note">Each trial starts over. The gray test patches have the same average brightness as the missing checkers. Only the examiner knows where they are. Font and camera differences can change the drawings.</div>
<details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@ <a href="https://commons.wikimedia.org/wiki/File:WhitePuppy.gif">Orangemonster2k1’s public-domain puppy</a> and three animal symbols from the local browser. <a href="../argiope/picture-noise.html">Inspect the recorded comparison</a> or <a href="../picture-growth/">raise a pupil over time</a>.</p></details>
</div></div></main>
<script src="../style/pyro.js"></script>
<script src="brain.js"></script>
<script src="../picture-growth/exposure.js"></script>
<script src="toy.js"></script>
<script src="../style/pin.js" data-pin=".cc-stage"></script>
</body></html>
