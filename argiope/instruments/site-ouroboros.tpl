<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="bench.css">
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
<div id="plate"><canvas id="ring" width="720" height="510" aria-label="The creature follows the investigation around a ring. Below it are the input, world and copied replies."></canvas></div>
<div class="cc-row">
<button class="cc-btn" id="run">@@AG:fields:button@@</button>
<button class="cc-btn" id="step">@@AG:fields:button-2@@</button>
<button class="cc-btn" id="reset">@@AG:fields:button-3@@</button>
<button class="cc-btn" id="replay">@@AG:fields:button-4@@</button>
<span id="count"></span>
</div>
<output id="note" aria-live="polite"></output>
</div>
<aside class="cc-side">
<section>
<h2>@@AG:fields:h2@@</h2>
<select id="world" aria-label="World to investigate"></select>
<p id="hint"></p>
<div id="lab"></div>
</section>
<section>
<h2>@@AG:fields:h2-2@@</h2>
<p id="questions"></p>
<div id="rows"></div>
</section>
<section>
<h2>@@AG:fields:h2-3@@</h2>
<p id="report" aria-live="polite"></p>
<fieldset id="play" disabled>
<div class="cc-row">
<button class="cc-btn" id="zero">@@AG:fields:button-5@@</button>
<button class="cc-btn" id="one">@@AG:fields:button-6@@</button>
<button class="cc-btn" id="clear">@@AG:fields:button-7@@</button>
</div>
<label>@@AG:fields:label@@ <select id="target"></select></label>
<div id="fault"></div>
<button class="cc-btn" id="again">@@AG:fields:button-8@@</button>
</fieldset>
</section>
<details class="cc-more-text">
<summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-3@@ <b>pick</b>. The first bit chooses the second when high and the third when low. A search builds a rule for spotting different replies. That rule decides when to separate trails. Each distinct future can then get a state in the copy.</p>
<p>@@AG:fields:p-4@@</p>
<pre id="genome"></pre>
<details><summary>@@AG:fields:summary-2@@</summary>
<pre id="anatomy"></pre></details>
<p><a href="../basis/">Play with the original shelf</a></p>
</details>
<a href="lab.html">Open the lab to cut a thread or remove the observer</a>
<a href="metabolism.html">Ouroboros II · Can curiosity pay for itself?</a>
<a href="../argiope/return-seams.html">Can a memory undo an edit and forget who changed?</a>
<a href="../argiope/seam-school.html">Which links are worth keeping?</a>
<a href="../argiope/pandora-convergence.html">What did it cost to remember four edits?</a>
<a href="../argiope/seam-meaning.html">Which eye did you touch?</a>
<a href="../argiope/seam-reread.html">Try asking twice</a>
<a href="../argiope/seam-select.html">Which edit do you mean?</a>
<a href="../argiope/seam-meaning-query.html">Recall by a learned cue</a>
<a href="../argiope/bug-consequence.html">Steer Seebug from a memory</a>
<a href="../argiope/seebug-recovery.html">When Seebug lets go</a>
<a href="../argiope/seebug-learned.html">When a useful lesson backfires</a>
<a href="../argiope/seebug-trend.html">Which way is recall changing?</a>
<a href="../argiope/seebug-difficulty.html">A harder question or a fading memory</a>
<a href="../argiope/seebug-truth.html">When a familiar answer fails</a>
<a href="../argiope/seebug-arbitration.html">What tips a second look?</a>
</aside>
</div>
</main>
<script src="../style/pyro.js"></script>
<script type="module" src="view.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script>
</body></html>
