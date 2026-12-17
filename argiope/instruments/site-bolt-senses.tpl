<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>@@AG:fields:title@@</title>
<link rel="icon" type="image/png" sizes="192x192" href="icon.png">
  <link rel="stylesheet" href="../style/pyro.css">
  <style>
    body { background: var(--bg, #f3ead8); color: var(--ink, #32251e); }
    main { max-width: 760px; margin: 2rem auto; padding: 0 1rem; }
    a { color: var(--acc, #843913); }
    .controls { display: flex; flex-wrap: wrap; align-items: end; gap: .75rem; }
    .controls label:first-child { display: grid; gap: .3rem; }
    button, select, input { font: inherit; }
    #time { width: 100%; }
    table { border-collapse: collapse; width: 100%; font-variant-numeric: tabular-nums; }
    th, td { padding: .35rem; border-bottom: 1px solid currentColor; text-align: left; }
    canvas { display: block; width: 100%; height: auto; margin: 1rem 0 .4rem; border: 1px solid currentColor; }
  </style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>

<main>
  <nav><a href="index.html">BOLT twin</a> · <a href="taps.html">Sandworm · plant a thumper</a> · <a href="place-memory.html">Place memory</a></nav>
  <h1>@@AG:fields:h1@@</h1>
  <p><a href="moving-eye.html">The moving eye</a> · Find a lamp by comparing light along two axes.</p>
  <p><a href="light.html">Light and direction</a> · Replay stationary recordings from BOLT or SPRK+.</p>
  <p>@@AG:fields:p@@</p>
  <div class="controls">
    <label>@@AG:fields:label@@
      <select id="fixture">
        <option value="normal">@@AG:fields:option@@</option>
        <option value="slick">@@AG:fields:option-2@@</option>
        <option value="turn">@@AG:fields:option-3@@</option>
        <option value="magnet">@@AG:fields:option-4@@</option>
        <option value="tilt">@@AG:fields:option-5@@</option>
      </select>
    </label>
    <label><input id="noise" type="checkbox"> Noise and bias</label>
    <label><input id="truth" type="checkbox"> Show ground truth for scoring</label>
    <button id="play" type="button">@@AG:fields:button@@</button>
  </div>
  <canvas id="chart" width="700" height="245" role="img" aria-label="Encoder and inertial distance estimates plotted against acquisition time"></canvas>
  <label for="time">@@AG:fields:label-2@@ <output id="time-readout" for="time"></output></label>
  <input id="time" type="range" min="0" max="85" step="1" value="@@AG:initial:time@@">
  <p id="comparison"></p>
  <table>
    <caption>Latest readings received by the controller</caption>
    <thead><tr><th scope="col">Sensor</th><th scope="col">Reading</th><th scope="col">Sample age</th></tr></thead>
    <tbody id="packets"></tbody>
  </table>
  <p>@@AG:fields:p-2@@</p>
  <section id="bolt-evidence">
    <h2>@@AG:fields:h2@@</h2>
    <p>@@AG:fields:p-3@@</p>
    <p>@@AG:fields:p-4@@</p>
    <label>@@AG:fields:label-3@@ <select>
      <option value="normal_noisy_11">@@AG:fields:option-6@@</option>
      <option value="slick_noisy_11">@@AG:fields:option-7@@</option>
      <option value="brief">@@AG:fields:option-8@@</option>
      <option value="separated">@@AG:fields:option-9@@</option>
      <option value="reset">@@AG:fields:option-10@@</option>
    </select></label>
    <label>@@AG:fields:label-4@@ <input type="range" min="0" max="1" value="@@AG:initial:range@@" step="1"></label>
    <p><output aria-live="polite">Loading recording…</output></p>
    <p>@@AG:fields:p-5@@</p>
  </section>
  <section id="effort-velocity-replay">
    <h2>@@AG:fields:h2-2@@</h2>
    <p>@@AG:fields:p-6@@</p>
    <p>@@AG:fields:p-7@@</p>
    <p><a href="https://github.com/trbremm/creepy-crawlers/blob/main/log/2026-12-12/0019-bolt-effort-does-not-flag-stale-anticipation-on.md">Replay method and scores</a></p>
  </section>
  <section id="need-and-directional-shortfall">
    <h2>@@AG:fields:h2-3@@</h2>
    <p>@@AG:fields:p-8@@</p>
    <p>@@AG:fields:p-9@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/1ea74f4b9b1fe10fa82c7fc04f39e9d3f6bd6b6f/log/2026-12-12/1048-bolt-directed-shortfall-misses-slick-recovery.md">Directional replay and traces</a></p>
    <p>@@AG:fields:p-10@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/b428633a/log/2026-12-12/1046-bolt-fresh-acceleration-passes-level-and-misses-pitched-stalls.md">Fresh acceleration replay</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/6f944c1b/log/2026-12-12/1102-bolt-leveling-restores-stall-cue-until-packet-loss.md">Tilt and packet loss replay</a></p>
    <p>@@AG:fields:p-11@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/a320c7cb/log/2026-12-12/1134-bolt-reacquires-after-one-gap-with-a-cue-hole.md">Gap reproduction and traces</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/9ff48811/log/2026-12-12/1139-bolt-tagged-history-preserves-later-measured-comparisons.md">Tagged history replay</a></p>
    <p>@@AG:fields:p-12@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/042f2588/log/2026-12-12/1040-bolt-need-gates-reconsideration-on-an-isolated-port.md">Shelf timing evidence</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/be73793c/log/2026-12-12/1039-bolt-need-to-change-isolated-reaction-results.md">Hold comparison</a></p>
    <p>@@AG:fields:p-13@@ <a href="https://github.com/trbremm/creepy-crawlers/blob/5deb208e13291407d8dbad6c873b4f5661ea71cc/log/2026-12-12/1113-bolt-body-can-withdraw-under-ideal-cue.md">Live body trial and traces</a></p>
    <div id="withdrawal-replay">
      <div class="controls">
        <label>@@AG:fields:label-5@@ <select disabled></select></label>
        <label>@@AG:fields:label-6@@ <input type="range" min="0" max="0" value="@@AG:initial:range-2@@" disabled></label>
      </div>
      <p><output>Loading withdrawal recordings…</output></p>
      <table>
        <caption>Same starting roll, different roaming need</caption>
        <thead><tr><th scope="col">Roaming need</th><th scope="col">Urge to change</th><th scope="col">Applied drive</th><th scope="col">Clearance after frame</th></tr></thead>
        <tbody>
          <tr><th scope="row">High</th><td></td><td></td><td></td></tr>
          <tr><th scope="row">Low</th><td></td><td></td><td></td></tr>
        </tbody>
      </table>
    </div>
  </section>
</main>
<script src="../arena/parts.js"></script>
<script src="../style/effortcell_parts.js"></script>
<script src="../style/effortcell.js"></script>
<script src="twin.js"></script>
<script src="sensors.js"></script>
<script src="senses-view.js"></script>
<script src="effort-view.js"></script>
<script src="withdrawal-view.js"></script>
<script src="../style/pin.js" data-pin="#chart"></script>
</body>
</html>
