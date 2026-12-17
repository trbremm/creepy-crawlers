<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
.cc-side{min-width:0}.cc-side p,.cc-side h2{margin:0}
#plate{border-radius:16px;overflow:hidden}
#result{display:block;min-height:3em;font-size:1.12em;margin-top:.7em}
#trail{padding-left:1.6em;margin-top:.25em;font-variant-numeric:tabular-nums}
#lab select{font:inherit;max-width:100%;color:inherit;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:.3em}
#lab label{display:grid;gap:.22em}
@media(max-width:860px){#lab{padding-bottom:36vh}}
</style>
<link rel="stylesheet" href="../style/site.css"><script defer src="../style/site.js"></script>
</head><body><main class="cc-wide" id="lab">
<p class="cc-kicker"><a href="./">Babel</a> · live lab</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p@@</p>
<div class="cc-toy"><div class="cc-stage">
<div id="plate"><canvas width="1320" height="840" aria-label="The keeper’s five memories and the door it picked"></canvas></div>
<output id="result" aria-live="polite"></output>
</div><aside class="cc-side">
<h2>@@AG:fields:h2@@</h2>
<div class="cc-row"><button id="left" class="cc-btn primary">@@AG:fields:button@@</button><button id="right" class="cc-btn primary">@@AG:fields:button-2@@</button><button id="reset" class="cc-btn">@@AG:fields:button-3@@</button></div>
<p>@@AG:fields:p-2@@ <b>Right</b> twice. Start over, set feedback to <b>Only after paying</b> and try the same two doors. Watch the oldest bead.</p>
<label>@@AG:fields:label@@<select id="feedback"><option value="hit">@@AG:fields:option@@</option><option value="paid">@@AG:fields:option-2@@</option><option value="flip">@@AG:fields:option-3@@</option><option value="none">@@AG:fields:option-4@@</option></select></label>
<label>@@AG:fields:label-2@@<select id="scout"><option value="one">@@AG:fields:option-5@@</option><option value="mirror">@@AG:fields:option-6@@</option></select></label>
<label>@@AG:fields:label-3@@<select id="start"><option>@@AG:fields:option-7@@</option><option>@@AG:fields:option-8@@</option><option>@@AG:fields:option-9@@</option><option>@@AG:fields:option-10@@</option><option>@@AG:fields:option-11@@</option></select></label>
<p id="cost"></p><ol id="trail" reversed></ol>
<details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@ <a href="../colony/">Colony</a> into the door choice. The lab supplies practice, messages and scoring. One question costs 1 and a miss costs 20.</p>
<table class="cc-claims"><tr><th>Offline check</th><th>Result</th></tr>
<tr><td>Stuck with paid feedback</td><td>17 of 32 starts</td></tr>
<tr><td>Hit or miss matches full answers</td><td>512 of 512 two-turn trials</td></tr></table>
</details></aside></div></main>
<script src="../style/pyro.js"></script><script src="keeper-board.js"></script><script src="keeper.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script></body></html>
