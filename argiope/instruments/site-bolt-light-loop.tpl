<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="icon" href="icon.png"><link rel="stylesheet" href="../style/pyro.css">
<style>
#ages{display:grid;grid-template-columns:repeat(8,1fr);gap:3px;align-items:end;text-align:center;font:12px system-ui}
#ages span{display:block;background:#397265;border-radius:4px 4px 0 0;margin:3px auto;width:85%}
#ages .other span{opacity:.18}
#focus{margin:0 0 8px}

#mind{margin-top:8px}#mind small{margin:4px 0}
#votes{font:13px system-ui;gap:4px}
#strip{display:flex;border-radius:6px;overflow:hidden;height:10px;margin:6px 0}
#strip i:first-child{background:#23654e}#strip i:nth-child(2){background:#b35828}#strip i:last-child{background:#456d91}

@media(min-width:701px){#experiment section{position:sticky;top:10px}}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--bg);font:17px/1.45 Georgia,serif}
main{width:min(1060px,94%);margin:1.6rem auto}h1{font-size:clamp(2rem,6vw,3.8rem);line-height:1;margin:24px 0 12px;letter-spacing:-.03em}
h2{font-size:1.28rem;margin:0}a,summary{color:var(--acc)}p{max-width:76ch;margin:.5em 0 1em}
.row,.stats{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
nav,.stats,label,select,button,small,output{font:14px/1.4 system-ui,sans-serif}
.grid{display:grid;grid-template-columns:1.8fr 1fr;gap:14px;align-items:start}
section,aside{min-width:0;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px}
canvas{display:block;width:100%;height:auto;border-radius:10px}
.stats{font-variant-numeric:tabular-nums;margin:12px 0}output{color:var(--acc);font-weight:bold}
select,button{padding:7px 8px;border-radius:7px;color:inherit;background:var(--bg);border:1px solid var(--line);min-height:36px;cursor:pointer}
#pause{background:var(--acc);color:var(--panel);min-width:72px}label,small{display:block;color:var(--dim);margin:10px 0}
label select,input{display:block;width:100%;min-width:0;margin-top:3px;color:var(--ink);accent-color:var(--acc)}
#step{flex:1}#fixed{color:var(--ash)}#raw{color:var(--acc)}
dl{display:grid;grid-template-columns:1fr auto;gap:5px;font:14px system-ui}dd{font-variant-numeric:tabular-nums;margin:0}
details{margin-top:16px}summary{cursor:pointer}
@media(max-width:700px){.grid{grid-template-columns:1fr}section,aside{padding:10px}main{margin:.8rem auto}.row{gap:4px}button,select{font-size:13px}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body><main id="route">
<nav class="row"><a href="?mood=1">Watch a mood change</a><a href="?shared=1">Try the ninth room →</a><a href="moving-eye.html">← The moving eye</a><a href="light.html">Light recording bench</a></nav>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p>
<div class="grid"><section>
<canvas id="room" width="900" height="650" aria-label="Three ceiling lights and paths for actual, drifting and corrected positions"></canvas>
<div id="mind" hidden>
<div class="row"><strong id="action"></strong><small id="work"></small></div>
<div class="row" id="votes"><span>Familiar <b></b></span><span>Investigating <b></b></span><span>Resting <b></b></span></div>
<div id="strip"><i></i><i></i><i></i></div>
<small id="reason"></small>
</div>
<div class="stats"><span>● Actual path</span><strong id="raw"></strong><strong id="fixed"></strong></div>
<div class="row"><button id="pause">@@AG:fields:button@@</button><input id="step" aria-label="Route sample" type="range" min="0" max="300" value="@@AG:initial:step@@"><button id="restart">@@AG:fields:button-2@@</button></div>
<small>Prescribed simulation · 5 × 4 m room. The estimator receives noisy travel, heading and brightness. It cannot see the lamp positions or actual path.</small>
</section>
<aside>
<h2 id="pass"></h2>
<label>@@AG:fields:label@@<select id="scene">
<option value="steady">@@AG:fields:option@@</option>
<option value="cloud">@@AG:fields:option-2@@</option>
<option value="day">@@AG:fields:option-3@@</option>
<option value="dark">@@AG:fields:option-4@@</option>
<option value="window">@@AG:fields:option-5@@</option>
<option value="diffuse">@@AG:fields:option-6@@</option>
<option value="extra">@@AG:fields:option-7@@</option>
<option value="permanent">@@AG:fields:option-8@@</option>
<option value="outage">@@AG:fields:option-9@@</option>
<option value="detour">@@AG:fields:option-10@@</option><option value="pace">@@AG:fields:option-11@@</option><option value="uniform">@@AG:fields:option-12@@</option></select></label>
<small id="conditions"></small>
<label>@@AG:fields:label-2@@<select id="mode"><option value="pascal">@@AG:fields:option-13@@</option><option value="zeta">@@AG:fields:option-14@@</option><option value="harmonic">@@AG:fields:option-15@@</option><option value="recent">@@AG:fields:option-16@@</option><option value="equal">@@AG:fields:option-17@@</option><option value="mood">@@AG:fields:option-18@@</option><option value="reactive">@@AG:fields:option-19@@</option><option value="relative">@@AG:fields:option-20@@</option><option value="trust" selected>@@AG:fields:option-21@@</option><option value="learned">@@AG:fields:option-22@@</option><option value="trail">@@AG:fields:option-23@@</option><option value="single">@@AG:fields:option-24@@</option><option value="strict">@@AG:fields:option-25@@</option><option value="dead">@@AG:fields:option-26@@</option></select></label>
<div id="levels" hidden>
<small>Weight by probe age · newest first</small>
<div id="ages"></div>
<label id="focus">@@AG:fields:label-3@@<select id="factor"><option value="1">@@AG:fields:option-27@@</option>
<option value="2">@@AG:fields:option-28@@</option><option value="3">@@AG:fields:option-29@@</option><option value="4">@@AG:fields:option-30@@</option>
</select></label>
<small id="levelNote"></small>
</div>
<label>@@AG:fields:label-4@@ <output id="rate"></output><input id="drift" type="range" min="0" max="30" value="@@AG:initial:drift@@"></label>
<canvas id="light" width="520" height="150" aria-label="Brightness history of survey and return"></canvas>
<small>Brown · first survey &nbsp; Blue · current pass</small>
<dl><dt>Light</dt><dd id="lux"></dd><dt>Current guess</dt><dd id="guess"></dd><dt>Position / heading applied</dt><dd id="gains"></dd><dt>Corrections</dt><dd id="count"></dd><dt>Over 40 cm from match</dt><dd id="bad"></dd></dl>
<div class="row"><button id="new">@@AG:fields:button-3@@</button><button id="failure">@@AG:fields:button-4@@</button><button id="recover">@@AG:fields:button-5@@</button></div>
<div class="row"><button id="dusk">@@AG:fields:button-6@@</button><button id="compare">@@AG:fields:button-7@@</button></div>
<small id="case"></small>
</aside></div>
<p id="message"></p>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
</details>
<details><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-7@@</p>
<p>@@AG:fields:p-8@@</p></details>
<details><summary>@@AG:fields:summary-3@@</summary>
<p>@@AG:fields:p-9@@ <b>A mistake at dusk</b>, then <b>Try learned mood</b>. Compare the same sample and press Play. Try darkness, an extra lamp or a passing cloud.</p>
<p>@@AG:fields:p-10@@</p>
<p>@@AG:fields:p-11@@</p>
<p>@@AG:fields:p-12@@</p></details>
<details><summary>@@AG:fields:summary-4@@</summary>
<p>@@AG:fields:p-13@@</p>
<p>@@AG:fields:p-14@@</p>
<p>@@AG:fields:p-15@@</p></details>
<details><summary>@@AG:fields:summary-5@@</summary>
<p>@@AG:fields:p-16@@</p>
<p>@@AG:fields:p-17@@ <b>False match</b>. With one lamp dark, the recognizer suggests survey sample 13. Switch between learned trust and fixed rules at the same instant. Then choose <b>Light returns</b> to see what the ball does with a similar suggestion after the room brightens.</p>
<p>@@AG:fields:p-18@@</p>
<p>@@AG:fields:p-19@@</p>
</details></main>
<template id="shared">
<main id="experiment">
<nav class="row"><a href="light-loop.html">← A room remembered</a><a href="../index.html">Home</a></nav>
<h1>@@AG:fields:h1-2@@</h1>
<p>@@AG:fields:p-20@@</p>
<div class="grid">
<section>
<canvas id="board" width="900" height="795" aria-label="Eight room surveys and current readings, followed by a forecast and optional reveal for the ninth room"></canvas>
<div class="stats"><strong style="color:#a84215">Brown · night</strong><strong style="color:#23654e">Green · observed</strong><strong style="color:#185875">Blue · forecast</strong></div>
<small>Each line connects eight fixed positions around a room. All nine plots share one brightness scale.</small>
</section>
<aside>
<h2>@@AG:fields:h2@@</h2>
<label>@@AG:fields:label-5@@<select id="lighting">
<option value="clean">@@AG:fields:option-31@@</option><option value="even">@@AG:fields:option-32@@</option>
<option value="shared">@@AG:fields:option-33@@</option><option value="local">@@AG:fields:option-34@@</option>
<option value="independent">@@AG:fields:option-35@@</option>
</select></label>
<label id="sunLabel">@@AG:fields:label-6@@ <output id="sky"></output><input type="range" min="0" max="100" value="@@AG:initial:level@@" id="level"></label>
<dl><dt>Mean change in rooms 1–8</dt><dd id="observed"></dd>
<dt>Predicted change in room 9</dt><dd id="expected"></dd>
<dt>Actual change in room 9</dt><dd id="actual"></dd>
<dt>Mean absolute error</dt><dd id="error"></dd></dl>
<div class="row"><button id="reveal">@@AG:fields:button-8@@</button><button id="nextRoom">@@AG:fields:button-9@@</button></div>
<small id="sample"></small>
<details><summary>@@AG:fields:summary-6@@</summary>
<label>@@AG:fields:label-7@@<select id="group"><option value="tree">@@AG:fields:option-36@@</option><option value="flat">@@AG:fields:option-37@@</option><option value="overlap">@@AG:fields:option-38@@</option></select></label>
<label>@@AG:fields:label-8@@<select id="exponent"><option>@@AG:fields:option-39@@</option><option>@@AG:fields:option-40@@</option><option>@@AG:fields:option-41@@</option><option value="pascal">@@AG:fields:option-42@@</option></select></label>
<output id="bands"></output>
<small>Each model uses 64 readings and their night baselines. Groups contain 1, 2, 4 or 8 readings. A lower exponent gives larger groups more weight. Pascal averages neighbouring scales three times, favouring the middle two.</small></details>
</aside></div>
<p>@@AG:fields:p-21@@</p>
<details><summary>@@AG:fields:summary-7@@</summary>
<p>@@AG:fields:p-22@@</p>
<p>@@AG:fields:p-23@@</p>
<p>@@AG:fields:p-24@@</p>
<p>@@AG:fields:p-25@@</p>
</details>
</main>
</template>
<script src="../style/pyro.js"></script>
<script>
const shared=new URLSearchParams(location.search).has('shared');
if(shared){
  document.title='BOLT · The ninth room';
  document.getElementById('route').replaceWith(document.getElementById('shared').content.cloneNode(true));
}
</script>
<script src="../style/pin.js" data-pin="#room, #board"></script>
<script type="module">import(shared?'./shared-view.js':'./light-loop-view.js');</script></body></html>
