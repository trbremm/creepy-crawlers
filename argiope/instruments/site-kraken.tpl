<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#stage{width:100%;display:block;touch-action:none;cursor:grab;border-radius:8px}
#stage:active{cursor:grabbing}
#stats{font-variant-numeric:tabular-nums;line-height:1.75}
#play label{display:flex;justify-content:space-between;align-items:center;gap:8px}
#play input{min-width:0;width:52%;accent-color:#87502f}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="cc-wide">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@ <a href="../tentacle/">Ink tentacles</a> now share one moving body.</p>
<p><a href="garden.html">Enter the tidal garden</a> to follow the growing arms and their senses.</p>
<div class="cc-toy">
<div class="cc-stage"><canvas id="stage" width="900" height="740" aria-label="Eight jointed tentacles on a floating mantle. Drag an arm to pull it."></canvas></div>
<div class="cc-side" id="play">
<div class="cc-controls">
<div class="cc-row" id="tools">
<button type="button" class="cc-btn on" data-tool="pull">@@AG:fields:button@@</button>
<button type="button" class="cc-btn" data-tool="food">@@AG:fields:button-2@@</button>
<button type="button" class="cc-btn" data-tool="shadow">@@AG:fields:button-3@@</button>
</div>
<div id="routePanel" hidden>
<p>@@AG:fields:p-3@@</p>
<label>@@AG:fields:label@@ <select id="series" class="cc-btn"><option value="pair">@@AG:fields:option@@</option><option value="three">@@AG:fields:option-2@@</option><option value="spectrum">@@AG:fields:option-3@@</option><option value="tide">@@AG:fields:option-4@@</option><option value="feed">@@AG:fields:option-5@@</option></select></label>
<div id="feeding" hidden>
<p>@@AG:fields:p-4@@</p>
<label>@@AG:fields:label-2@@ <select class="cc-btn" id="season"><option value="8">@@AG:fields:option-6@@</option><option value="4">@@AG:fields:option-7@@</option><option value="24">@@AG:fields:option-8@@</option></select></label>
<label><input id="stopTaste" type="checkbox"> Freeze learning from taste</label>
<p id="diet"></p>
</div>
<div id="tide" hidden>
<p>@@AG:fields:p-5@@</p>
<label><input id="delayTide" type="checkbox"> Begin 20 ms later</label>
<label><input id="reverseTide" type="checkbox"> Reverse the starting rule</label>
<label><input id="muteTide" type="checkbox"> Disconnect the pulse at test</label>
<label>@@AG:fields:label-3@@ <select id="lifeStage" class="cc-btn">
<option value="4">@@AG:fields:option-9@@</option><option value="8">@@AG:fields:option-10@@</option>
<option value="12">@@AG:fields:option-11@@</option><option value="20">@@AG:fields:option-12@@</option>
</select></label>
<label><input id="fuelTest" type="checkbox"> Add one meal of energy at the offer</label>
<p id="secretion"></p>
</div>
<div id="spectrum" hidden>
<p>@@AG:fields:p-6@@</p>
<label>@@AG:fields:label-4@@ <select class="cc-btn" id="spacing"><option value="1">@@AG:fields:option-13@@</option><option value="2">@@AG:fields:option-14@@</option><option value="3">@@AG:fields:option-15@@</option></select></label>
<label>@@AG:fields:label-5@@ <select class="cc-btn" id="odd"><option value="middle">@@AG:fields:option-16@@</option><option value="last">@@AG:fields:option-17@@</option><option value="first">@@AG:fields:option-18@@</option></select></label>
<p>@@AG:fields:p-7@@</p>
<label><input type="checkbox" id="keepTrace"> Stop fading during the test</label>
<label><input type="checkbox" id="equalMix"> Give all beats equal influence</label>
<p id="dominant"></p>
</div>
<div id="blocks" hidden>
<p>@@AG:fields:p-8@@</p>
<label>@@AG:fields:label-6@@ <select class="cc-btn" id="mistime"><option value="0">@@AG:fields:option-19@@</option><option value="-1">@@AG:fields:option-20@@</option><option value="1">@@AG:fields:option-21@@</option><option value="2">@@AG:fields:option-22@@</option></select></label>
<label><input id="beat" type="checkbox"> Use the slower difference signal</label>
<label>@@AG:fields:label-7@@ <select class="cc-btn" id="clue0"><option value="1">@@AG:fields:option-23@@</option><option value="0">@@AG:fields:option-24@@</option></select></label>
<label>@@AG:fields:label-8@@ <select class="cc-btn" id="clue1"><option value="1">@@AG:fields:option-25@@</option><option value="0">@@AG:fields:option-26@@</option></select></label>
<label>@@AG:fields:label-9@@ <select class="cc-btn" id="clue2"><option value="0">@@AG:fields:option-27@@</option><option value="1">@@AG:fields:option-28@@</option></select></label>
</div>
<label id="singleTiming">@@AG:fields:label-10@@ <select id="timing" class="cc-btn"><option value="6">@@AG:fields:option-29@@</option><option value="11">@@AG:fields:option-30@@</option></select></label>
<label><input type="checkbox" id="flipSchool"> Reverse the lessons</label>
<label><input type="checkbox" id="flipOutlet"> Cross the outlets after training</label>
<p id="routeStage"></p>
<canvas id="pulseLine" width="600" height="130" style="width:100%" aria-label="Test pulse times and transmission through the upper and lower routes"></canvas>
<p id="routeFirst"></p>
<p>@@AG:fields:p-9@@ <a href="../journal/index.html#kraken-routes">See the timing tests</a>.</p>
</div>
<div id="materialPanel" hidden>
<label>@@AG:fields:label-11@@ <select id="substance" class="cc-btn"><option value="full">@@AG:fields:option-31@@</option><option value="elastic">@@AG:fields:option-32@@</option><option value="rigid">@@AG:fields:option-33@@</option></select></label>
<p>@@AG:fields:p-10@@</p>
<canvas id="bends" width="640" height="360" style="width:100%" aria-label="Current elastic and plastic changes by cell"></canvas>
<p id="limit"></p>
<p id="retained"></p>
<div id="rhythmPanel" hidden>
<label><input id="noCredit" type="checkbox"> Restart with exploration only</label>
<p id="size"></p>
<p>@@AG:fields:p-11@@ <a href="../journal/index.html#kraken-rhythm">What did Cajal see?</a> Then explore <a href="../journal/index.html#kraken-touch-map">how long a touch stays visible</a>.</p>
</div>
<p>@@AG:fields:p-12@@ <a href="../journal/index.html#kraken-material">Cajal</a>. Try a new birth with elasticity alone.</p>
</div>
<div id="reach" hidden>
<div class="cc-row"><button type="button" class="cc-btn" id="north">@@AG:fields:button-4@@</button>
<button type="button" class="cc-btn" id="south">@@AG:fields:button-5@@</button></div>
<p id="catch">@@AG:fields:p-13@@</p>
<label><input id="blind" type="checkbox"> Cover the new visual inputs</label>
<p>@@AG:fields:p-14@@</p>
</div>
<label>@@AG:fields:label-12@@ <select class="cc-btn" id="drive">
<option value="arms">@@AG:fields:option-34@@</option>
<option value="off">@@AG:fields:option-35@@</option>
<option value="jet">@@AG:fields:option-36@@</option>
</select></label>
<p id="travel"></p>
<p id="hint">@@AG:fields:p-15@@</p>
<div class="cc-row">
<button type="button" class="cc-btn" id="pause">@@AG:fields:button-6@@</button>
<button type="button" class="cc-btn" id="slow">@@AG:fields:button-7@@</button>
<button type="button" class="cc-btn" id="reset">@@AG:fields:button-8@@</button>
</div>
<label>@@AG:fields:label-13@@ <input id="hunger" type="range" min="0" max="100" value="@@AG:initial:hunger@@"></label>
<label>@@AG:fields:label-14@@ <input id="energy" type="range" min="0" max="100" value="@@AG:initial:energy@@"></label>
<label>@@AG:fields:label-15@@ <input id="curiosity" type="range" min="0" max="100" value="@@AG:initial:curiosity@@"></label>
</div>
<div class="cc-row"><label for="brain">@@AG:fields:label-16@@</label>
<select id="brain" class="cc-btn"><option value="routes">@@AG:fields:option-37@@</option><option value="rhythm">@@AG:fields:option-38@@</option><option value="material">@@AG:fields:option-39@@</option><option value="active">@@AG:fields:option-40@@</option><option value="curious">@@AG:fields:option-41@@</option><option value="satisfaction">@@AG:fields:option-42@@</option><option value="reward">@@AG:fields:option-43@@</option><option value="original">@@AG:fields:option-44@@</option><option value="forecast">@@AG:fields:option-45@@</option><option value="glands">@@AG:fields:option-46@@</option></select></div>
<div id="interest" hidden>
<p><b>What is getting easier to predict?</b> Each arm compares its forecast with repeating the last sensation. When that advantage grows, the lobe becomes more sensitive to surprise.</p>
<canvas id="curves" width="600" height="196" style="width:100%;height:auto" aria-label="Curiosity levels in the eight arm lobes"></canvas>
<label><input type="checkbox" id="noInterest"> Disconnect curiosity gland</label>
<p id="focus"></p>
<p>@@AG:fields:p-16@@ <a href="../journal/index.html#kraken-curiosity">nine trials</a> the gland changed motion but did not increase average travel. <a href="phase.html#lag">Test Cajal with two signals</a>.</p>
</div>
<div id="swimOrgan" hidden>
<label>@@AG:fields:label-17@@ <meter id="rewardLevel" min="0" max="1" value="0"></meter></label>
<div id="adaptation" hidden>
<label>@@AG:fields:label-18@@ <meter id="slowLevel" min="0" max="1" value="0"></meter></label>
<label>@@AG:fields:label-19@@ <meter id="doseLevel" min="0" max="1" value="0"></meter></label>
<p id="doseReadout"></p>
<label><input type="checkbox" id="bypass"> Bypass satisfaction</label>
<p>@@AG:fields:p-17@@ <a href="../journal/index.html#kraken-satisfaction">nine swims</a> this left more connections below their limits without improving average travel.</p>
</div>
<p id="rewardReadout"></p>
<label><input type="checkbox" id="blockReward"> Block reward receptors</label>
<p>@@AG:fields:p-18@@</p>
</div>
<div id="school" hidden>
<p>@@AG:fields:p-19@@</p>
<div id="regulation" hidden>
<p>@@AG:fields:p-20@@</p>
<canvas id="fluids" width="600" height="232" style="width:100%;height:auto" aria-label="Learning rate relative to the original rate for lobes one to eight"></canvas>
<p id="chemistry"></p>
<label><input type="checkbox" id="clamp"> Hold forecast learning at 1x</label>
</div>
<p id="accuracy"></p>
<label><input type="checkbox" id="freeze"> Freeze learning</label>
<label><input type="checkbox" id="mute"> Disconnect forecasts from motion</label>
<p>@@AG:fields:p-21@@</p>
</div>
<p id="stats" aria-live="off"></p>
<p>@@AG:fields:p-22@@</p>
<div class="cc-note">The brain gets light, touch, joint motion and internal needs. It can feel strain and a passing shadow. Whether it learns to protect itself, save energy or find food is still open.</div>
<p>@@AG:fields:p-23@@</p>
<p><a href="../journal/index.html#kraken-reward">The first reward trials</a> mostly changed the first few strokes. Try blocking the receptors before the first second, then compare with a fresh swim.</p>
<p>@@AG:fields:p-24@@ <a href="../journal/index.html#kraken-paddles">our empty-water test</a>, the body could swim with a travelling wave. His own strokes still mostly rock him in place.</p>
<details><summary>@@AG:fields:summary@@</summary>
<p><b>Watch the pulse.</b> Leave the arms alone after rebirth. Around the third second, the suckers darken and the jet flashes about twice a second. In <a href="../journal/index.html#kraken-pulse">one swim</a>, changing how strongly the brain felt a turn changed the tempo.</p>
<p><b>What moves him forward?</b> In <a href="../journal/index.html#kraken-stroke">an empty-water replay</a>, keeping the jet commands and letting the arms go limp still carried the mouth over 99% as far. A <a href="../journal/index.html#kraken-effort">quiet jet</a> can hide a strong beat inside. In an isolated replay, <a href="../journal/index.html#kraken-touch">one extra touch</a> kept that beat going with <a href="../journal/index.html#kraken-lateral">help from neighbouring lobes</a>. The same timing <a href="../journal/index.html#kraken-window">did little on later beats</a>. After an interruption, <a href="../journal/index.html#kraken-return">one brief tap</a> restored the recorded pulse.</p>
<p>@@AG:fields:p-25@@ <a href="../journal/index.html#kraken-nudge">sideways nudge</a> changed the jet more halfway through a beat than at its start.</p>
</details>
<details><summary>@@AG:fields:summary-2@@</summary>
<p><a href="../journal/index.html#kraken-active">Evolved reach</a> adds 192 cells in three layers. The first takes in light. The next compares neighbouring arms. The last combines that signal with touch and drives the joints. Try moving the food after a hold, then cover the new light inputs and try again.</p>
<p>@@AG:fields:p-26@@</p>
<p>@@AG:fields:p-27@@</p>
<p><a href="https://github.com/trbremm/creepy-crawlers/blob/codex/kraken-moving-arms/kraken/results/space-time.mp4">Watch all 256 cells during a free swim</a>. At eight seconds, watch two signals meet in cell 25.</p>
<p><a href="phase.html#watch">Watch Cajal choose among 256 cells</a> during a free swim.</p>
<p><a href="phase.html#river">Which arm started the ripple?</a> Watch two information rivers meet, then <a href="phase.html#cajal">see Cajal trace their source</a>.</p>
<p><a href="phase.html">Shift one lobe’s rhythm</a> in the recorded experiment.</p>
<p><a href="lab.html">Try the earlier kraken</a> with its scripted hunt and elbow.</p>
</details>
</div></div></main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
<script type="module" src="play.js"></script>
</body></html>
