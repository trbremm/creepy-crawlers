<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
  :root { color-scheme: light dark; }
  body { margin: 0 auto; max-width: 1080px; padding: 18px; font: 16px/1.5 system-ui, sans-serif; }
  main { display: grid; gap: 24px; }
  @media (min-width: 820px) {
    main { grid-template-columns: 3fr 2fr; }
    .stage { position: sticky; top: 12px; align-self: start; }
  }
  canvas { width: 100%; display: block; border-radius: 8px; }
  .controls, .choices { display: flex; flex-wrap: wrap; gap: 10px 16px; margin-top: 12px; }
  select { font: inherit; }
  [hidden] { display: none; }
  th, td { padding: .2em .45em; text-align: right; }
  th:first-child { text-align: left; }
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<nav><a href="../">Home</a> · <a href="./">Tentacle</a> · <a href="sensory-capacitor.html">Original sensor replay</a></nav>
<h1>@@AG:fields:h1@@</h1>
<main>
  <div class="stage">
    <canvas id="board" width="640" height="385" aria-label="Recorded feeding and contact-integration traces"></canvas>
    <div class="controls">
      <label>@@AG:fields:label@@ <select id="view"><option value="game">@@AG:fields:option@@</option><option value="fixture">@@AG:fields:option-2@@</option></select></label>
      <div id="game-controls" class="choices">
        <label>@@AG:fields:label-2@@ <select id="seed"><option>@@AG:fields:option-3@@</option><option>@@AG:fields:option-4@@</option><option>@@AG:fields:option-5@@</option></select></label>
        <label>@@AG:fields:label-3@@ <select id="dropout"><option value="false">@@AG:fields:option-6@@</option><option value="true">@@AG:fields:option-7@@</option></select></label>
      </div>
      <div id="fixture-controls" class="choices" hidden>
        <label>@@AG:fields:label-4@@ <select id="scene">
          <option value="gap_release">@@AG:fields:option-8@@</option><option value="slide">@@AG:fields:option-9@@</option>
          <option value="separated_taps">@@AG:fields:option-10@@</option><option value="adjacent_taps">@@AG:fields:option-11@@</option>
          <option value="opposite_taps">@@AG:fields:option-12@@</option>
        </select></label>
      </div>
    </div>
    <p id="status" role="status">@@AG:fields:p@@</p>
<div data-material="Hinge loads">Try loading twice, waiting and reversing.</div><div data-receiver="Relative arm contact by game mode, or peak touch per hinge in a fixture."></div>
  </div>
  <section>
    <p>@@AG:fields:p-2@@</p>
    <p>@@AG:fields:p-3@@</p>
    <p>@@AG:fields:p-4@@</p>
    <p>@@AG:fields:p-5@@</p>
    <p><a href="sheared-skin.html">Compare sensory patches on shearing capsules</a></p>
  </section>
</main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script type="module" src="contact_integration_view.js"></script>
<script src="../style/pin.js" data-pin="#board"></script>
</body>
</html>
