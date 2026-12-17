<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#stage{width:100%;height:auto;display:block}
.cc-row output{min-width:3.2em;text-align:right;font-variant-numeric:tabular-nums}
</style>
<link rel="stylesheet" href="../style/pyro.css">
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main class="cc-wide">
  <p class="cc-kicker">@@AG:fields:p@@</p>
  <h1 class="cc-title">@@AG:fields:h1@@</h1>
  <p class="cc-lede">@@AG:fields:p-2@@</p>

  <div class="cc-toy">
    <div class="cc-stage"><canvas id="stage" width="900" height="600" aria-label="A rolling ball, its sensor along the nose and up, and the pulses of two ears"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><button class="cc-btn" id="knock" type="button">@@AG:fields:button@@</button><button class="cc-btn" id="push" type="button">@@AG:fields:button-2@@</button><button class="cc-btn" id="both" type="button">@@AG:fields:button-3@@</button></div>
        <div class="cc-row"><label><input type="checkbox" id="auto" checked> Roll and knock by itself</label></div>
        <div class="cc-row"><label><input type="checkbox" id="across" checked> New ear listens across its own push</label></div>
        <div class="cc-row"><label><input type="checkbox" id="copy" checked> New ear is told about each push</label></div>
        <div class="cc-row"><label for="self">@@AG:fields:label@@</label><input id="self" type="range" min="0" max="4" step="0.1" value="@@AG:initial:self@@"><output id="selfText"></output></div>
        <div class="cc-row"><label for="lift">@@AG:fields:label-2@@</label><input id="lift" type="range" min="0" max="0.3" step="0.01" value="@@AG:initial:lift@@"><output id="liftText"></output></div>
        <div class="cc-row"><label for="ear">@@AG:fields:label-3@@</label><select id="ear" class="cc-btn">
          <option value="across_copy11">@@AG:fields:option@@</option>
          <option value="old">@@AG:fields:option-2@@</option>
          <option value="place_known_copy11">@@AG:fields:option-3@@</option></select></div>
        <div class="cc-row"><label for="speed">@@AG:fields:label-4@@</label><select id="speed" class="cc-btn"><option value="1">@@AG:fields:option-4@@</option><option value="0.25">@@AG:fields:option-5@@</option></select>
          <button class="cc-btn" id="pause" type="button">@@AG:fields:button-4@@</button><button class="cc-btn" id="again" type="button">@@AG:fields:button-5@@</button></div>
      </div>
      <p>@@AG:fields:p-3@@</p>
      <p>@@AG:fields:p-4@@</p>
      <div class="cc-note"><b>Honest note.</b> A simulated ball and sensor; nothing here was measured on a real one. How hard a push shakes the sensor, and how much it lifts, are guesses, so you can change them.</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-5@@</p>
        <p>@@AG:fields:p-6@@</p>
        <table class="cc-claims"><tr><th>Claim</th><th>Result</th><th>Runs</th></tr>
          <tr><td>Old ear, plain: follows a change of beat</td><td class="fail">0 of 20</td><td>2 sets of 20 worlds</td></tr>
          <tr><td>Ears told about the push, four schools</td><td class="fail">0 to 3 of 20</td><td>27 ears</td></tr>
          <tr><td>Old ear, listening across its push</td><td class="ok">14 and 17 of 20</td><td>2 sets of 20 worlds</td></tr>
          <tr><td>Ears schooled behind that step</td><td class="ok">17 to 20 of 20</td><td>3 seeds &times; 2 sets of 20 worlds</td></tr>
          <tr><td>The same on a noisier sensor</td><td>12 to 16 of 20</td><td>3 seeds &times; 2 sets</td></tr>
          <tr><td>Rolling rumble three times louder</td><td class="fail">1 to 3 of 20</td><td>3 seeds &times; 20 worlds</td></tr></table>
        <p>@@AG:fields:p-7@@ <a href="./">Frankenbolt's page</a>. The numbers and the failures are in the <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/2220-rolling-tap-ear-results-the-copy-alone-teaches.md">notebook entry</a>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script><script src="parts.js"></script><script src="live.js"></script>
<script src="../bolt/tapear.js"></script><script src="../bolt/tapear-weights.js"></script>
<script src="whole.js"></script><script src="rollear-weights.js"></script><script src="rollear.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
