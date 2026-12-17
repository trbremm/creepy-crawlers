<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#bench{max-width:1180px;margin:2em auto;padding:0 4%}
#bench h2,#bench p{margin:0 0 .4em}
#bench .cc-side{min-width:0}
#bench textarea{box-sizing:border-box;width:100%;padding:.65em;border-radius:8px;background:var(--panel);color:var(--ink);border:1px solid var(--line);font-size:15px}
#bench select{font:inherit;color:inherit;background:var(--panel);border:1px solid var(--line);padding:.35em;border-radius:6px}
#bench .cc-row{flex-wrap:wrap;margin:.45em 0}
#bench section{padding-block:.6em;border-top:1px solid var(--line)}
#bench output{display:block;min-height:1.55em;color:var(--acc)}
#bench .cc-lede{margin-bottom:1.25em}
#bench button{cursor:pointer}
#bench button:disabled{opacity:.5;cursor:default}
#bench .cc-stage{background:none;box-shadow:none}
#plate{border-radius:14px;overflow:hidden}
#contract{overflow-wrap:anywhere}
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
<div id="plate"><canvas id="board" width="800" height="600" aria-label="Signals travel from left to right. Amber knots carry a one."></canvas></div>
<div class="cc-row" id="switches"></div>
<output aria-live="polite" id="read"></output>
<p>@@AG:fields:p-3@@ <b>old</b>. Click an input knot to change its source.</p>
</div>
<aside class="cc-side">
<div>
<h2>@@AG:fields:h2@@</h2>
<div id="examples" class="cc-row"></div>
<p id="hint"></p>
</div>
<section>
<h2>@@AG:fields:h2-2@@</h2>
<div id="gates" class="cc-row"></div>
<p id="contract"></p>
<p id="uses"></p>
<div id="ports" class="cc-row"></div>
<div class="cc-row"><button class="cc-btn" id="wire">@@AG:fields:button@@</button><button class="cc-btn" id="cut">@@AG:fields:button-2@@</button></div>
<p>@@AG:fields:p-4@@</p>
</section>
<section>
<h2>@@AG:fields:h2-3@@</h2>
<textarea id="dna" rows="4" spellcheck="false" aria-label="Genome as JSON"></textarea>
<div class="cc-row"><button class="cc-btn" id="compile">@@AG:fields:button-3@@</button><button class="cc-btn" id="fold">@@AG:fields:button-4@@</button><button class="cc-btn" id="openPart">@@AG:fields:button-5@@</button></div>
<output id="message" aria-live="polite"></output>
<p>@@AG:fields:p-5@@</p>
<details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@ <a href="shelf.js">generated tables</a> with one shared memory bit. Folded tables live only in this tab. The drawing keeps the full definition so you can open a part again.</p>
</details>
</section>
<section id="lab">
<a href="?lab#lab">Open the comparison lab</a>
</section>
</aside>
</div>
</main>
<script src="../style/pyro.js"></script>
<script src="shelf.js"></script>
<script src="digit.js"></script>
<script src="play.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script>
</body></html>
