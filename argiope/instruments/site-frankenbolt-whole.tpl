<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#score{font-family:Georgia,serif;font-size:19px;margin:0}
#say{min-height:3.2em;margin:0}
.cc-row label{min-width:5.2em}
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
    <div class="cc-stage" id="stage"><canvas id="view" width="1800" height="1240" aria-label="Knocks on the floor, what the body felt, what the ear said, the pushes, the ring and the rolling ball"></canvas></div>
    <div class="cc-side">
      <p id="score" aria-live="polite"></p>
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <span class="cc-seg" id="arms">
            <button class="cc-btn" type="button" data-arm="naive">@@AG:fields:button@@</button>
            <button class="cc-btn" type="button" data-arm="blank">@@AG:fields:button-2@@</button>
            <button class="cc-btn" type="button" data-arm="subtract">@@AG:fields:button-3@@</button>
            <button class="cc-btn" type="button" data-arm="offsub">@@AG:fields:button-4@@</button>
            <button class="cc-btn" type="button" data-arm="across">@@AG:fields:button-5@@</button>
            <button class="cc-btn" type="button" data-arm="deaf">@@AG:fields:button-6@@</button>
          </span></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="beats">
            <button class="cc-btn" type="button" id="auto">@@AG:fields:button-7@@</button>
            <button class="cc-btn" type="button" data-n="8">@@AG:fields:button-8@@</button>
            <button class="cc-btn" type="button" data-n="12">@@AG:fields:button-9@@</button>
            <button class="cc-btn" type="button" data-n="16">@@AG:fields:button-10@@</button>
          </span></div>
        <div class="cc-row"><label>@@AG:fields:label-3@@</label>
          <button class="cc-btn" type="button" data-say="stop">@@AG:fields:button-11@@</button><button class="cc-btn" type="button" data-say="here">@@AG:fields:button-12@@</button>
          <span id="parked"></span></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="levels">
            <button class="cc-btn" type="button" data-d="0">@@AG:fields:button-13@@</button>
            <button class="cc-btn" type="button" data-d="0.25">@@AG:fields:button-14@@</button>
            <button class="cc-btn" type="button" data-d="1">@@AG:fields:button-15@@</button>
          </span></div>
        <div class="cc-row"><label for="self">@@AG:fields:label-5@@</label><input id="self" type="range" min="0" max="4" step="0.25" value="@@AG:initial:self@@"><output id="selfOut"></output></div>
        <div class="cc-row"><button class="cc-btn" type="button" id="pause">@@AG:fields:button-16@@</button><button class="cc-btn" type="button" id="step">@@AG:fields:button-17@@</button>
          <button class="cc-btn" type="button" id="again">@@AG:fields:button-18@@</button>
          <span class="cc-seg" id="speeds"><button class="cc-btn" type="button" data-ms="260">@@AG:fields:button-19@@</button><button class="cc-btn on" type="button" data-ms="110">@@AG:fields:button-20@@</button><button class="cc-btn" type="button" data-ms="35">@@AG:fields:button-21@@</button></span></div>
      </div>
      <p id="say" aria-live="polite"></p>
      <p>@@AG:fields:p-3@@ <b>Plain</b>. The ear marks a knock at every push, so the ring hears its own beat confirmed and never grows when the knocks slow down. Then try <b>Across the push</b>: a push shakes the sensor along one line, so for a moment after each push the ear is only given what lies across that line. Now say <b>Stop</b> or <b>Here</b>: five quick knocks, said twice, on the same floor as the beat.</p>
      <div class="cc-note"><b>Honest note.</b> A simulated ball and sensor; no real ball yet. How hard a push shakes the sensor is a guess you can change with the slider. The ear is one frozen, schooled part. The ring, the shutter, the one-tick wait and the remembered push are written by hand. The line of the push is found by pushing twelve times in silence; the ear for it was schooled on a rolling ball. In 20 fresh sensor worlds the plain animal followed the change in 0, across the push in 17 to 18, and an animal whose motion cannot reach its sensor in 18. Stop and Here were obeyed 134 times in 159, wrongly 5 times.</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-4@@ <a href="index.html">Frankenbolt</a>: a pulse runs round a loop of cells and the ball pushes when it returns to the first cell. Two equal gaps between knocks that surprised it make the loop grow or shrink. There the ring read a perfect flash. Here it reads the <a href="../bolt/ear.html">tap ear</a>, a schooled part that turns the shaking of the accelerometer into "a knock just arrived".</p>
        <p>@@AG:fields:p-5@@</p>
        <table class="cc-claims"><tr><th>Listening</th><th>Followed 8 → 12 → 8</th><th>Sensor worlds</th></tr>
          <tr><td>Perfect flash, no ear</td><td class="ok">20 of 20</td><td>20, sharp sensor</td></tr>
          <tr><td>Numb body: motion cannot reach the sensor</td><td class="ok">16 of 20</td><td>20</td></tr>
          <tr><td>Plain</td><td class="fail">0 of 20</td><td>20; it marked 214 of 215 of its own lone pushes as knocks</td></tr>
          <tr><td>Shut the ear over the push</td><td class="fail">0 of 20</td><td>20</td></tr>
          <tr><td>Remember the push and subtract it</td><td class="fail">2 of 20</td><td>20</td></tr>
          <tr><td>Push softly</td><td class="fail">0 of 20</td><td>20</td></tr>
          <tr><td>Listen, then push; shut; remember (all three)</td><td class="ok">13 of 20</td><td>20 untouched worlds; 13 of 20 on the first 20 too</td></tr>
          <tr><td>Across the push, old ear (fresh worlds 51001+)</td><td class="ok">18 of 20</td><td>20; numb body 18, all three hand pieces 14, plain 0</td></tr>
          <tr><td>Across the push, ear schooled while rolling</td><td class="ok">18, 17, 17 of 20</td><td>20 each, three school seeds; middling sensor 15 of 20 each (old ear 7)</td></tr>
          <tr><td>Stop and Here said twice during the beat, across the push</td><td class="ok">134 of 159 obeyed, 5 wrong</td><td>20 lives of 80 s; 159 of 159 when the sayings are cut out for it; plain 44 of 159</td></tr>
          <tr><td>All three, fresh beats from 8, 12, 16</td><td class="ok">57 of 60 stretches end on the right ring</td><td>20; numb body 60 of 60, plain 21 of 60</td></tr></table>
        <p>@@AG:fields:p-6@@</p>
        <p>@@AG:fields:p-7@@<a href="rollear.html">the rolling ear</a>): the push is loud but it lives on one line of the sensor, and a knock almost never lies only on that line. Words come from a third (<a href="onestream.html">one floor, two listeners</a>): a knock on a tick where the ring expects the beat is not a word knock, and a word needs four of its five knocks with silence on both sides. In that mode the ring reads the beat from three equally spaced knocks, so that words do not disturb it.</p>
        <p>@@AG:fields:p-8@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1901-frankenbolt-whole-can-it-hear-the-beat-over-its.md">notebook entry</a>, <code>node sphero/check_whole.cjs</code>.</p>
      </details>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script>
<script src="../bolt/tapear.js"></script><script src="../bolt/tapear-weights.js"></script>
<script src="rollear-weights.js"></script><script src="listening.js"></script>
<script src="parts.js"></script><script src="live.js"></script><script src="onestream.js"></script><script src="whole.js"></script>
<script src="wholeview.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
