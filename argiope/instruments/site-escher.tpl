<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
[hidden]{display:none!important}
#request{width:100%;font:16px/1.35 Georgia;box-sizing:border-box;padding:.6em;border:1px solid #aa8557;border-radius:6px;background:#fff3d6;color:inherit}
#response{display:block;overflow-wrap:anywhere;font-size:15px}
#phrases{display:grid;gap:6px}
#phrases .cc-btn{white-space:normal;text-align:left}
#waterControls{display:grid;gap:8px}
#subject,#release,#medium{font:inherit;color:inherit;background:#f9edce;border:1px solid #aa8557;border-radius:6px;padding:.3em .6em}
#gene{width:100%;max-width:100%;box-sizing:border-box;font:13px monospace}
#paper{touch-action:none;cursor:crosshair}
.cc-row input{min-width:80px;flex:1}
.cc-row label{min-width:102px}
#reading{font:italic 16px Georgia;min-height:1.6em}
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
<div class="cc-stage"><canvas id="paper" width="1200" height="780" aria-label="Jointed creature drawn in ink. Drag to move the light or use the Sun slider."></canvas></div>
<div class="cc-side">
<form id="say">
<label><input id="learned" type="checkbox"> Try the reader trained on examples</label>
<div id="earHint" hidden>
<label>@@AG:fields:label@@ <select id="earWidth"><option value="2">@@AG:fields:option@@</option><option value="3">@@AG:fields:option-2@@</option></select></label>
<button class="cc-btn" id="earChallenge" type="button">@@AG:fields:button@@</button>
<small>Try “Could you sketch a fish beneath glass?” Check the guess before drawing. The reader can miss words like “not”. Detailed sketches use the regular reader.</small></div>
<label for="request"><b>Tell Escher what to draw</b></label>
<textarea id="request" rows="4" maxlength="1200" spellcheck="false">Draw a moon moth under glass with light from the upper left.</textarea>
<button type="submit" class="cc-btn" id="drawRequest">@@AG:fields:button-2@@</button>
<button type="button" class="cc-btn" id="applyEar" hidden>@@AG:fields:button-3@@</button> <a class="cc-btn" id="saveInk" download="drawing.png">Save PNG</a>
<output id="response" role="status"></output>
<small>For detailed sketches, try a tentacle, stem, leaf, feather, ribbon or simple shape. Give it a colour, a curve and counted marks. Start another sentence to add a shape.</small>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-3@@</p>
<div id="phrases"></div>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
</details></form>
<div class="cc-controls">
<div class="cc-row"><label for="subject">@@AG:fields:label-2@@</label>
<select id="subject"><option value="insect">@@AG:fields:option-3@@</option><option value="moth">@@AG:fields:option-4@@</option><option value="fish">@@AG:fields:option-5@@</option><option value="barbell">@@AG:fields:option-6@@</option></select></div>
<div class="cc-row"><label for="medium">@@AG:fields:label-3@@</label>
<select id="medium"><option value="paper">@@AG:fields:option-7@@</option><option value="glass">@@AG:fields:option-8@@</option><option value="silver">@@AG:fields:option-9@@</option><option value="water">@@AG:fields:option-10@@</option></select></div>
<div class="cc-row" id="sizeRow" hidden><label for="size">@@AG:fields:label-4@@</label><input id="size" type="range" min="70" max="245" value="@@AG:initial:size@@"></div>
<div id="waterControls" hidden>
<div class="cc-row"><label for="separation">@@AG:fields:label-5@@</label><input type="range" id="separation" min="0" max="460" value="@@AG:initial:separation@@"></div>
<label><input type="checkbox" id="reverse"> Reverse the second ripple</label>
<button type="button" class="cc-btn" id="cancel">@@AG:fields:button-4@@</button></div>
<label id="plainRow" hidden><input type="checkbox" id="plain"> Show bending alone</label>
<div class="cc-row" id="curveRow"><label for="curve">@@AG:fields:label-6@@</label><input id="curve" type="range" min="0" max="1" step=".01" value="@@AG:initial:curve@@"></div>
<div class="cc-row" id="releaseRow" hidden><label for="release">@@AG:fields:label-7@@</label>
<select id="release"><option value="">@@AG:fields:option-11@@</option><option value="left">@@AG:fields:option-12@@</option><option value="right">@@AG:fields:option-13@@</option></select></div>
<div class="cc-row" id="travelRow" hidden><label for="travel">@@AG:fields:label-8@@</label><input id="travel" type="range" min="0" max="1.5" step=".01" value="@@AG:initial:travel@@"></div>
<div class="cc-row"><button type="button" class="cc-btn" id="pause">@@AG:fields:button-5@@</button>
<button type="button" class="cc-btn" id="pair">@@AG:fields:button-6@@</button>
<button type="button" class="cc-btn" id="crowd" hidden>@@AG:fields:button-7@@</button></div>
<div class="cc-row"><label for="sun">@@AG:fields:label-9@@</label><input id="sun" type="range" min="0" max="360" value="@@AG:initial:sun@@"></div>
<div class="cc-row"><label for="mount">@@AG:fields:label-10@@</label><input id="mount" type="range" min="1" max="6" value="@@AG:initial:mount@@"><output id="joint">1</output></div>
<div class="cc-row"><label for="bend">@@AG:fields:label-11@@</label><input id="bend" type="range" min="-4" max="4" value="@@AG:initial:bend@@" step=".1"></div>
<div class="cc-row"><label for="depth">@@AG:fields:label-12@@</label><input id="depth" type="range" min="0" max="15" value="@@AG:initial:depth@@" disabled></div>
<label><input type="checkbox" id="bones"> Show the joints</label>
<div id="reading"></div>
</div>
<p id="hint">@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@</p>
<details class="cc-more-text" id="editor" hidden><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-8@@ <code>gill</code>, <code>scute</code>, <code>fork</code>, <code>grip</code> or <code>sleeve</code>. Change a part’s material from <code>solid</code> to <code>thin</code>. Apply the change and watch the same joint move with a lighter texture. Edits stay on this page until you reload.</p>
<textarea id="gene" rows="10" spellcheck="false" aria-label="Drawing DNA as JSON"></textarea>
<button id="apply" type="button" class="cc-btn">@@AG:fields:button-8@@</button>
<output id="message" role="status"></output></details>
<details class="cc-more-text"><summary>@@AG:fields:summary-3@@</summary>
<p>@@AG:fields:p-9@@</p>
<p>@@AG:fields:p-10@@</p><p>@@AG:fields:p-11@@</p></details>
</div></div></main>
<script src="../style/pyro.js"></script>
<script src="pupil.js"></script>
<script src="engine.js"></script>
<script src="rigs.js"></script>
<script src="marks.js"></script>
<script src="contours.js"></script>
<script src="wave.js"></script>
<script src="material.js"></script>
<script src="language.js"></script>
<script src="description.js"></script>
<script src="play.js"></script>
<script src="requests.js"></script>
<script src="ear-pupil.js"></script>
<script src="ear-triples.js"></script>
<script src="ears.js"></script>
<script src="../style/pin.js" data-pin=".cc-stage"></script>
</body></html>
