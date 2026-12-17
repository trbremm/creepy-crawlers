<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
#log{list-style:none;padding:0;margin:0;font-size:15.5px;min-height:118px}
#log li{display:flex;gap:10px;margin-bottom:4px}#log b{min-width:58px}
#tally{font-family:Georgia,serif;font-size:18px}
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
    <div class="cc-stage" id="stage"><canvas id="board" width="1800" height="1200" aria-label="The last eight seconds of knocks, what the ear is left with, the ring that forecasts the beat, and the rolling ball"></canvas></div>
    <div class="cc-side">
      <div class="cc-controls">
        <div class="cc-row"><label>@@AG:fields:label@@</label>
          <button class="cc-btn" type="button" data-say="stop">@@AG:fields:button@@</button><button class="cc-btn" type="button" data-say="here">@@AG:fields:button-2@@</button>
          <button class="cc-btn" type="button" data-say="again">@@AG:fields:button-3@@</button><button class="cc-btn" type="button" data-say="me">@@AG:fields:button-4@@</button></div>
        <div class="cc-row"><label><input type="checkbox" id="twice"> say it twice</label>
          <label><input type="checkbox" id="lossy" checked> the ear loses 1 knock in 20</label></div>
        <div class="cc-row"><label>@@AG:fields:label-2@@</label>
          <span class="cc-seg" id="beat"><button class="cc-btn on" type="button" data-beat="8">@@AG:fields:button-5@@</button><button class="cc-btn" type="button" data-beat="12">@@AG:fields:button-6@@</button><button class="cc-btn" type="button" data-beat="0">@@AG:fields:button-7@@</button></span></div>
        <div class="cc-row"><label for="ear">@@AG:fields:label-3@@</label>
          <select id="ear">
            <option value="forecastLong">@@AG:fields:option@@</option>
            <option value="softHitSure">@@AG:fields:option-2@@</option>
            <option value="soft100">@@AG:fields:option-3@@</option>
            <option value="forecast">@@AG:fields:option-4@@</option>
            <option value="open">@@AG:fields:option-5@@</option>
            <option value="silence">@@AG:fields:option-6@@</option>
            <option value="supplied">@@AG:fields:option-7@@</option>
          </select></div>
        <div class="cc-row"><label>@@AG:fields:label-4@@</label>
          <span class="cc-seg" id="speed"><button class="cc-btn on" type="button" data-speed="1">@@AG:fields:button-8@@</button><button class="cc-btn" type="button" data-speed="4">@@AG:fields:button-9@@</button></span>
          <button class="cc-btn" type="button" id="pause">@@AG:fields:button-10@@</button></div>
      </div>
      <p id="tally" aria-live="polite">@@AG:fields:p-3@@</p>
      <ul id="log" aria-live="polite"></ul>
      <p>@@AG:fields:p-4@@ <b>stop</b> and the ball should stop pushing. Say <b>here</b> and it rolls again. Then switch the beat while you talk, or pick <b>any four of five knocks</b> and watch a beat knock finish a word you never said.</p>
      <div class="cc-note"><b>Honest note.</b> Nothing here is trained. The ear's contacts come from the four-word ear; the forecast, the silence rule and the beat reader are written by hand. The ear gets clean knock times with small damage, not a real sensor, and the ball's own pushes do not shake the floor. Numbers below are from 120 simulated worlds in 3 batches that were not used to design the ear.</div>
      <details class="cc-more-text"><summary>@@AG:fields:summary@@</summary>
        <p>@@AG:fields:p-5@@</p>
        <p>@@AG:fields:p-6@@</p>
        <p>@@AG:fields:p-7@@</p>
      </details>
      <details class="cc-more-text"><summary>@@AG:fields:summary-2@@</summary>
        <table class="cc-claims"><tr><th>Ear</th><th>Obeyed</th><th>Wrong command</th><th>Runs</th></tr>
          <tr><td>Somebody cuts the words out</td><td>91.9%</td><td>0</td><td rowspan="5">1,014 sayings, 120 worlds, 3 batches</td></tr>
          <tr><td>Wait for silence, no forecast</td><td class="bad">6.3%</td><td>0.4%</td></tr>
          <tr><td>Any four of five knocks</td><td>46.1%</td><td class="bad">48.5%</td></tr>
          <tr><td>Forecast the beat, short silence</td><td>68.1%</td><td>2.5%</td></tr>
          <tr><td>Forecast the beat, then wait for silence</td><td>58.6%</td><td class="ok">0.1%</td></tr>
          <tr><td>A graded gain for everything</td><td class="bad">31.7%</td><td>0</td><td rowspan="3">1,029 sayings, 120 other worlds, 3 batches</td></tr>
          <tr><td>Forecast and silence, on those worlds</td><td>56.4%</td><td>0.1%</td></tr>
          <tr><td>Graded gain for the word's knocks, silence kept by a gate</td><td>61.4%</td><td>0.3%</td></tr>
          <tr><td>Forecast and silence, every word said twice</td><td>77.5%</td><td class="ok">0.3%</td><td>726 requests, 120 worlds</td></tr></table>
        <p>@@AG:fields:p-8@@</p>
        <p>@@AG:fields:p-9@@</p>
        <p>@@AG:fields:p-10@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-13/1931-one-knock-stream-results-a-forecast-beat-and-a.md">Read the entry</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/main/sphero/ONE_STREAM.md">Notes for builders</a></p>
      </details>
      <p><a href="./">Back to the growing clock</a> · <a href="ear.html">Grow the four-word ear</a></p>
    </div>
  </div>
</main>
<script src="../style/pyro.js"></script><script src="parts.js"></script><script src="live.js"></script>
<script src="listening.js"></script><script src="onestream.js"></script><script src="floor.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body>
</html>
