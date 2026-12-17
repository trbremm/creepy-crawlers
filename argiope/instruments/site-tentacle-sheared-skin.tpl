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
  .controls { display: flex; flex-wrap: wrap; gap: 10px 16px; margin-top: 12px; }
  label { display: inline-flex; gap: 5px; align-items: center; }
  select, button { font: inherit; }
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<nav><a href="../">Home</a> · <a href="./">Tentacle</a> · <a href="contact-integration.html">Contact integration</a></nav>
<h1>@@AG:fields:h1@@</h1>
<main>
  <div class="stage">
    <canvas id="board" width="640" height="420" aria-label="Deformed capsules, active skin patches and contact handoffs"></canvas>
    <div class="controls">
      <label>@@AG:fields:label@@ <select id="scene">
        <option value="slide">@@AG:fields:option@@</option>
        <option value="adjacent_taps">@@AG:fields:option-2@@</option>
        <option value="opposite_taps">@@AG:fields:option-3@@</option>
        <option value="folded_taps">@@AG:fields:option-4@@</option>
      </select></label>
      <label>@@AG:fields:label-2@@ <select id="strain"><option value="0">@@AG:fields:option-5@@</option><option value="1">@@AG:fields:option-6@@</option><option value="2" selected>@@AG:fields:option-7@@</option></select></label>
      <label>@@AG:fields:label-3@@ <select id="mode">
        <option value="rigid">@@AG:fields:option-8@@</option><option value="positions">@@AG:fields:option-9@@</option>
        <option value="material" selected>@@AG:fields:option-10@@</option><option value="spatial">@@AG:fields:option-11@@</option>
      </select></label>
      <label>@@AG:fields:label-4@@ <input id="tick" type="range" min="0" max="45" value="@@AG:initial:tick@@"></label>
      <button id="play" type="button" aria-pressed="false">@@AG:fields:button@@</button>
    </div>
    <p id="status" role="status">@@AG:fields:p@@</p>
<div data-material="Skin contacts">Try loading twice, waiting and reversing.</div><div data-receiver="Contact fraction per hinge over the selected trial."></div>
  </div>
  <section>
    <p>@@AG:fields:p-2@@</p>
    <p>@@AG:fields:p-3@@</p>
    <p>@@AG:fields:p-4@@</p>
  </section>
</main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script type="module" src="sheared_skin_view.js"></script>
<script src="../style/pin.js" data-pin="#board"></script>
</body>
</html>
