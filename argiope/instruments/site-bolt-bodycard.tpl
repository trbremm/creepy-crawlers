<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#score{font-family:Georgia,serif;font-size:19px;margin:0}
#say{min-height:3.4em;margin:0}
.cc-row label{min-width:5.6em}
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
    <div class="cc-stage" id="stage"><canvas id="view" width="1800" height="1240" aria-label="A ball on a floor with a tape measure, the speed it reported during its last move, and its body card"></canvas></div>
    <div class="cc-side">
      <p id="score" aria-live="polite"></p>
      <div class="cc-controls">
        <div class="cc-row"><label for="units">@@AG:fields:label@@</label><input id="units" type="range" min="4" max="30" step="1" value="@@AG:initial:units@@"><output id="unitsOut"></output>
          <button class="cc-btn" type="button" id="push">@@AG:fields:button@@</button></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="tape"><button class="cc-btn on" type="button" data-on="0">@@AG:fields:button-2@@</button><button class="cc-btn" type="button" data-on="1">@@AG:fields:button-3@@</button></span></div>
        <div class="cc-row"><label for="mark">@@AG:fields:label-3@@</label><input id="mark" type="range" min="15" max="35" step="1" value="@@AG:initial:mark@@"><output id="markOut"></output></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="rules"><button class="cc-btn on" type="button" data-rule="coast">@@AG:fields:button-4@@</button><button class="cc-btn" type="button" data-rule="feedback">@@AG:fields:button-5@@</button></span></div>
        <div class="cc-row"><label>@@AG:fields:label-5@@</label>
          <button class="cc-btn" type="button" id="guess">@@AG:fields:button-6@@</button><button class="cc-btn" type="button" id="card">@@AG:fields:button-7@@</button></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="fresh">@@AG:fields:button-8@@</button><button class="cc-btn" type="button" id="reveal" aria-pressed="false">@@AG:fields:button-9@@</button></div>
      </div>
      <p id="say" aria-live="polite"></p>
      <p>@@AG:fields:p-3@@ <b>The guess</b>: the numbers our simulator assumed before any real ball arrived. Then push it a few times, weak and strong, and roll with <b>Its own card</b>. If it still stops short or long by the same share of the distance, its ruler is off. Only you can fix that: choose <b>You read the tape</b>.</p>
      <div class="cc-note"><b>Honest note.</b> Every ball here is simulated, and the ranges its hidden numbers are drawn from are guesses. The fit and both rolling rules are written by hand, as scaffolding for the first day with the real balls. On 80 hidden bodies the card found speed, lag and delay on all 80. Rolling to three marks, "cruise, then let go" stopped within 2 cm on 135 of 240 with the guess, 162 of 240 with the card alone and 239 of 240 with card and tape.</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-4@@</p>
        <p>@@AG:fields:p-5@@</p>
        <table class="cc-claims"><tr><th>Stops within 2 cm of the mark</th><th>Cruise, then let go</th><th>Slow down as it nears</th></tr>
          <tr><td>The simulator's guess</td><td class="no">135 of 240</td><td class="no">130 of 240</td></tr>
          <tr><td>Its own card</td><td class="no">162 of 240</td><td class="no">139 of 240</td></tr>
          <tr><td>Card and tape measure</td><td class="ok">239 of 240</td><td>182 of 240</td></tr>
          <tr><td>The true hidden numbers</td><td class="ok">239 of 240</td><td>201 of 240</td></tr></table>
        <p>@@AG:fields:p-6@@ <code>python sphero/day_one.py</code>; the same fit runs there and here.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script type="module" src="bodycard.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
