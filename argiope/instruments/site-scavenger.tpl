<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<meta name="description" content="Probe a hidden gate, grow its circuit and put it to work choosing the next question.">
<style>
.cc-side p{margin:0}
.cc-side .cc-btn:disabled{opacity:.42;cursor:default}
.cc-side select,.cc-side input{background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:6px;font-size:16px;max-width:100%}
.cc-side input{width:5ch;font-family:var(--mono)}
#probe .cc-btn{flex:1;padding-inline:8px;font-family:var(--mono)}
#stage{cursor:pointer}
#tree{font:15px/1.6 var(--mono);white-space:pre-wrap}
#library{margin:0;padding:0;list-style:none}
#library li{padding:.5em 0;border-bottom:1px solid var(--line)}
#library button{margin-right:8px}
#challenge input{width:100%;box-sizing:border-box}
#challenge pre,#challenge samp{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.5 var(--mono)}
#challenge output{display:block;margin:.75em 0}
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
<div class="cc-stage"><canvas id="stage" width="1280" height="984" aria-label="Four possible questions. The two rows of beads show what each circuit would answer."></canvas></div>
<div class="cc-side">
<div class="cc-controls">
<div class="cc-row"><label for="pair">@@AG:fields:label@@</label><select id="pair">
<option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option><option>@@AG:fields:option-4@@</option>
</select><button class="cc-btn" id="reset">@@AG:fields:button@@</button></div>
<form hidden id="custom">
<p>@@AG:fields:p-3@@</p>
<div class="cc-row"><label>@@AG:fields:label-2@@ <input required maxlength="4" pattern="[01]{4}" value="0011" id="a"></label>
<label>@@AG:fields:label-3@@ <input required maxlength="4" pattern="[01]{4}" value="0101" id="b"></label>
<button class="cc-btn">@@AG:fields:button-2@@</button></div>
</form>
<div class="cc-row" id="probe"></div>
<button class="cc-btn primary" id="ask">@@AG:fields:button-3@@</button>
<p id="report" role="status"></p>
<div class="cc-row"><button class="cc-btn" id="compile">@@AG:fields:button-4@@ &amp; @@AG:fields:button-5@@</button>
<button class="cc-btn" id="keep">@@AG:fields:button-6@@</button></div>
<details id="anatomy"><summary>@@AG:fields:summary@@</summary><pre id="tree"></pre></details>
</div>
<p><b>Try 00, then 11.</b> In Last light the two rivals disagree only at the end. Compile the survivor and put it on the shelf. Try it as the question picker in Crossed wires.</p>
<div><b>Your shelf</b><ul id="library"></ul></div>
<details class="cc-more-text" id="lab">
<summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-4@@</p>
<div class="cc-row"><button class="cc-btn" id="remove">@@AG:fields:button-7@@</button><button class="cc-btn" id="restore">@@AG:fields:button-8@@</button></div>
<p id="compare"></p>
<p>@@AG:fields:p-5@@</p>
</details>
<div class="cc-note">This toy runs a small JavaScript model. A four-bit genome gives the leaves of three selectors. The checker reads the hidden table separately. The native volume compiler and the search for a picker run in the research experiment. Here you choose which parts to inherit. Reloading clears your shelf.</div>
<details class="cc-more-text" id="four">
<summary>@@AG:fields:summary-3@@</summary>
<p>@@AG:fields:p-6@@</p>
<pre id="matrix"></pre>
<div class="cc-row"><button class="cc-btn" id="cut">@@AG:fields:button-9@@</button>
<button class="cc-btn" id="order">@@AG:fields:button-10@@</button></div>
<p id="decision" aria-live="polite"></p>
<p>@@AG:fields:p-7@@</p>
<p>@@AG:fields:p-8@@</p>
</details>
<details class="cc-more-text" id="challenge">
<summary>@@AG:fields:summary-4@@</summary>
<p>@@AG:fields:p-9@@</p>
<p>@@AG:fields:p-10@@</p>
<label>@@AG:fields:label-4@@ <select><option value="5">@@AG:fields:option-5@@</option><option value="6">@@AG:fields:option-6@@</option></select></label>
<div class="cc-row"><button class="cc-btn" data-bits="000000000000000000000000000000000">@@AG:fields:button-11@@</button>
<button class="cc-btn" data-bits="0100010">@@AG:fields:button-12@@</button>
<button class="cc-btn" data-bits="000010001100101001110101101111100">@@AG:fields:button-13@@</button></div>
<label>@@AG:fields:label-5@@ <input value="0100010" maxlength="64" inputmode="numeric" spellcheck="false"></label>
<output aria-live="polite"></output>
<pre></pre>
<details><summary>@@AG:fields:summary-5@@</summary><samp></samp></details>
<p>@@AG:fields:p-11@@</p>
<p>@@AG:fields:p-12@@</p>
</details>
<p><a href="../genome/">The genome language</a> · <a href="../journal/#d2026-12-14">Journal</a></p>
</div>
</div>
</main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script src="board.js"></script>
<script src="four.js"></script>
<script src="challenge.js"></script>
</body>
</html>
