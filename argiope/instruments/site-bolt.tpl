<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="icon" type="image/png" sizes="192x192" href="icon.png"><link rel="stylesheet" href="../style/pyro.css"><link rel="stylesheet" href="course.css">
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body class="bolt-page" data-cc-more="off"><main class="bolt-workspace">
<header class="bolt-header">
  <div class="bolt-title"><img src="icon.png" width="32" height="32" alt=""><h1>@@AG:fields:h1@@</h1></div>
  <nav class="site-nav" aria-label="Site"><a href="../">&larr; Creepy Crawlers</a><a href="echo.html">Knock twice</a><a href="duet.html">Two shells</a><a href="senses.html">Sensor bench</a><a href="taps.html">Sandworm · plant a thumper</a><a href="ear.html">Toddler ear</a><a href="recall.html">Recall circuit</a></nav>
</header>
<div class="bolt-tabs" role="tablist" aria-label="BOLT views">
  <button type="button" id="arena-tab" role="tab" aria-selected="true" aria-controls="live-arena">@@AG:fields:button@@</button>
  <button type="button" id="energy-tab" role="tab" aria-selected="false" aria-controls="motor-energy" tabindex="-1">@@AG:fields:button-2@@</button>
  <button type="button" id="recall-tab" role="tab" aria-selected="false" aria-controls="context-recall" tabindex="-1">@@AG:fields:button-3@@</button>
</div>
<div class="bolt-panels">
<div class="boards bolt-tab-panel" id="live-arena" role="tabpanel" aria-labelledby="arena-tab">
<section class="arena-panel" aria-label="Live arena">
<div class="arena-head"><div><h2>@@AG:fields:h2@@</h2><p id="arena-hint">@@AG:fields:p@@</p></div>
<div class="commands"><button id="edit-stones" aria-pressed="false">@@AG:fields:button-4@@</button><button id="run" class="primary">@@AG:fields:button-5@@</button><button id="reset">@@AG:fields:button-6@@</button></div></div>
<div class="arena-viewbox"><canvas id="arena" width="600" height="450" aria-label="Woodburned BOLT arena. The shaded sphere is the memory pilot and the open ring is the ghost. Tap to add a target for both pilots. In obstacle mode tap to add or remove a stone."></canvas></div>
<div class="scoreboard">
<div class="pilot-score"><h2 id="auto-title">@@AG:fields:h2-2@@</h2><output id="auto-count">0 / 0</output><p id="auto-stats" class="stats"></p><a class="pilot-energy" href="#motor-energy" id="auto-energy"></a></div>
<div class="pilot-score ghost-score"><h2 id="baseline-title">@@AG:fields:h2-3@@</h2><output id="baseline-count">0 / 0</output><p id="baseline-stats" class="stats"></p><a class="pilot-energy" href="#motor-energy" id="baseline-energy"></a></div>
</div>
<div class="foot"><output id="status" role="status">Choose a target</output></div></section>
<section class="live-settings" aria-label="Memory pilot controls" tabindex="0"><div class="panel">
<div class="row"><strong>Sound map</strong><button id="plant" aria-pressed="false">@@AG:fields:button-7@@</button></div>
<div class="row"><button id="return-sound" disabled>@@AG:fields:button-8@@</button><button id="erase-sound" disabled>@@AG:fields:button-9@@</button><button id="lift-sound" disabled>@@AG:fields:button-10@@</button></div>
<output id="sound-state">Plant a thumper, then tap clear ground.</output>
<p id="sound-detail">@@AG:fields:p-2@@</p>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<p><a href="habit.html">Replay a floor change</a> · <a href="taps.html">Inspect the ear</a> · <a href="ear.html">The toddler ear</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/main/sphero/FLOOR_TRIALS.md">Floor trials</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/main/sphero/ARRIVAL.md">Guide for the first real BOLT recording</a></p>
</details>
<hr>
<strong>Disturb the memory pilot</strong>
<div class="commands disturbances">
<button data-disturb="slip" disabled>@@AG:fields:button-11@@</button>
<button data-disturb="brush" disabled>@@AG:fields:button-12@@</button>
<button data-disturb="nudge" disabled>@@AG:fields:button-13@@</button>
</div>
<output id="reaction">Start rolling to try a disturbance.</output>
<label class="energy-option"><input id="balance" type="checkbox" checked> Mid-roll reflexes</label>
<div class="row"><strong>Startle memory</strong><button id="forget-startle">@@AG:fields:button-14@@</button></div>
<output id="self-mark">No reflex remembered</output>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
<div class="row"><strong>Branch activity</strong><button id="swap" aria-pressed="false">@@AG:fields:button-15@@</button></div>
<div class="meter"><i id="bar"></i></div><div class="row"><span id="firm">Firm</span><span id="slick">Slick</span></div>
<p id="signal"></p><p>@@AG:fields:p-7@@</p>
<label for="drive-budget">@@AG:fields:label@@</label>
<select id="drive-budget"><option value="3">@@AG:fields:option@@</option><option value="6">@@AG:fields:option-2@@</option><option selected value="12">@@AG:fields:option-3@@</option><option value="24">@@AG:fields:option-4@@</option></select>
<label class="energy-option"><input id="axis" type="checkbox" checked> Choose either end from experience</label>
<label class="energy-option"><input id="axis-swap" type="checkbox"> Swap remembered approach costs</label>
<output id="axis-choice"></output>
<label for="feel-mode">@@AG:fields:label-2@@</label>
<select id="feel-mode"><option value="school">@@AG:fields:option-5@@</option><option value="learn">@@AG:fields:option-6@@</option><option value="freeze">@@AG:fields:option-7@@</option></select>
<p id="feel-state"></p>
<div class="row"><button id="repeat-trip">@@AG:fields:button-16@@</button><button id="clear-lessons">@@AG:fields:button-17@@</button></div>
<p>@@AG:fields:p-8@@</p>
<label class="energy-option"><input id="stones" type="checkbox" checked> Show obstacles</label>
<label class="energy-option"><input id="reflex" type="checkbox" checked> Back away when stuck</label>
<label class="energy-option"><input id="remember-contact" type="checkbox" checked> Remember blocked attempts</label>
<output id="stone-state"></output>
<label for="terrain-level">@@AG:fields:label-3@@</label>
<select id="terrain-level"><option value="0">@@AG:fields:option-8@@</option><option value="1">@@AG:fields:option-9@@</option><option value="2">@@AG:fields:option-10@@</option><option value="-1">@@AG:fields:option-11@@</option></select>
<div class="row"><output id="terrain-count"></output><button id="forget-terrain">@@AG:fields:button-18@@</button></div>
<p id="terrain-state"></p>
<label for="tree-mode">@@AG:fields:label-4@@</label>
<select id="tree-mode"><option value="both">@@AG:fields:option-12@@</option><option value="quiet-up">@@AG:fields:option-13@@</option><option value="quiet-down">@@AG:fields:option-14@@</option></select>
<output id="tree-state"></output>
<p>@@AG:fields:p-9@@</p>
<p>@@AG:fields:p-10@@</p>
<p>@@AG:fields:p-11@@</p>
<label class="energy-option"><input id="energy-pacing" type="checkbox" checked> Optimize both pilots for energy</label>
<label for="drive-body">@@AG:fields:label-5@@</label>
<select id="drive-body"><option value="balanced">@@AG:fields:option-15@@</option><option value="left">@@AG:fields:option-16@@</option><option value="right">@@AG:fields:option-17@@</option></select>
<label for="drive-mode">@@AG:fields:label-6@@</label>
<select id="drive-mode"><option value="learn">@@AG:fields:option-18@@</option><option value="freeze">@@AG:fields:option-19@@</option><option value="off">@@AG:fields:option-20@@</option></select>
<p id="calibration"></p><small id="save-status"></small>
<label for="history">@@AG:fields:label-7@@</label>
<select id="history"><option value="auto" selected>@@AG:fields:option-21@@</option><option value="fresh">@@AG:fields:option-22@@</option><option value="ahead">@@AG:fields:option-23@@</option><option value="behind">@@AG:fields:option-24@@</option></select>
<button id="practice" disabled>@@AG:fields:button-19@@</button>
<p id="writes"></p><p id="practice-status" role="status">@@AG:fields:p-12@@</p></div></section>
</div>
<section id="motor-energy" class="energy-layout bolt-tab-panel" role="tabpanel" aria-labelledby="energy-tab" hidden>
<div class="energy-stage">
<canvas id="energy-plot" role="img" aria-label="Modeled energy or current over time, with the positions of both rolling spheres."></canvas>
<div class="transport"><button type="button" class="primary" id="energy-play">@@AG:fields:button-20@@</button>
<input id="energy-time" type="range" min="0" value="@@AG:initial:energy-time@@" aria-label="Energy replay time"><output id="energy-clock"></output></div>
<p id="energy-now" class="energy-detail"></p>
</div>
<div class="energy-settings" tabindex="0" role="region" aria-label="Motor energy controls and totals">
<div class="energy-head">
  <div><h2>@@AG:fields:h2-4@@</h2>
  <p>@@AG:fields:p-13@@</p></div>
  <label for="energy-metric">@@AG:fields:label-8@@ <select id="energy-metric"><option value="driveJoules">@@AG:fields:option-25@@</option><option value="supplyAmps">@@AG:fields:option-26@@</option></select></label>
</div>
<table class="energy-table">
  <caption>Modeled totals over the same time window</caption>
  <thead><tr><th scope="col">Run</th><th scope="col">Metres</th><th scope="col">Drive J</th><th scope="col">Supply J</th></tr></thead>
  <tbody id="energy-summary"></tbody>
</table>
<p class="energy-detail">@@AG:fields:p-14@@</p>
</div>
</section>
<section id="context-recall" class="bolt-tab-panel" role="tabpanel" aria-labelledby="recall-tab" hidden>
<header><h2 id="context-heading">@@AG:fields:h2-5@@</h2></header>
<p class="context-load" id="context-load" role="status">@@AG:fields:p-15@@</p>
<div class="context-layout" id="context-player" hidden>
<div class="context-stage">
<canvas id="context-board" role="img" aria-label="Overlaid paths from the same start. The filled sphere uses the selected recall policy. The open ring shows erased writes."></canvas>
<div class="context-controls">
<label>@@AG:fields:label-9@@ <select id="context-sector"><option value="ahead">@@AG:fields:option-27@@</option><option value="behind">@@AG:fields:option-28@@</option></select></label>
<label>@@AG:fields:label-10@@ <select id="context-policy"><option value="held">@@AG:fields:option-29@@</option><option value="beforeTurn">@@AG:fields:option-30@@</option><option value="afterTurn">@@AG:fields:option-31@@</option><option value="frontOnly">@@AG:fields:option-32@@</option></select></label>
<div class="context-scores">
<div><span class="context-key"></span>Selected recall<output id="context-recalled"></output></div>
<div><span class="context-key erased"></span>Erased writes<output id="context-erased"></output></div>
</div></div>
<div class="transport"><button type="button" class="primary" id="context-play">@@AG:fields:button-21@@</button>
<input id="context-time" type="range" min="0" value="@@AG:initial:context-time@@" aria-label="Replay time"><span class="num" id="context-clock"></span></div>
<footer id="context-floor"></footer>
</div>
<div class="context-notes" tabindex="0" role="region" aria-label="About the recall comparison">
<p>@@AG:fields:p-16@@</p>
<p>@@AG:fields:p-17@@</p>
<p>@@AG:fields:p-18@@</p>
</div></div></section>
</div>
<noscript>Enable JavaScript to run the rolling spheres.</noscript>
</main><script src="../arena/parts.js"></script><script src="../style/effortcell_parts.js"></script><script src="../style/effortcell.js"></script>
<script src="../volume/moire_data.js"></script><script src="../volume/tree_core.js"></script>
<script src="../habit/ring.js"></script><script src="../habit/engine.js"></script>
<script src="../catalog/twist_parts.js"></script>
<script src="../memory/parts.js"></script><script src="../memory/engine.js"></script>
<script src="twin.js"></script><script src="place-memory.js"></script><script src="sensors.js"></script><script src="motor-volume.js"></script><script src="motor-volume-weights.js"></script>
<script src="taps.js"></script><script src="helix.js"></script><script src="harmonics.js"></script><script src="thumper.js"></script>
<script src="../style/pyro.js"></script><script type="module" src="recall/tabs.js"></script><script type="module" src="recall/run-view.js?v=feel1"></script><script type="module" src="recall/context-view.js"></script><script type="module" src="recall/energy-view.js"></script><script src="../style/pin.js" data-pin="#arena"></script></body></html>
