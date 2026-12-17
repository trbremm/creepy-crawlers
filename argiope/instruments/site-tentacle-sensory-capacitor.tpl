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
  select { font: inherit; }
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<nav><a href="../">Home</a> · <a href="./">Tentacle</a> · <a href="../volume/memory-tiers.html#capacitor">Memory capacitor</a></nav>
<h1>@@AG:fields:h1@@</h1>
<main>
  <div class="stage">
    <canvas id="board" width="640" height="355" aria-label="Recorded touch and joint load, filtered charge and reflex commands"></canvas>
    <div class="controls">
      <label>@@AG:fields:label@@ <select id="scene"></select></label>
      <label>@@AG:fields:label-2@@ <select id="strength"><option value="0">@@AG:fields:option@@</option><option value="1" selected>@@AG:fields:option-2@@</option><option value="2">@@AG:fields:option-3@@</option></select></label>
      <label>@@AG:fields:label-3@@ <select id="source"><option value="touch">@@AG:fields:option-4@@</option><option value="effort">@@AG:fields:option-5@@</option><option value="fused">@@AG:fields:option-6@@</option><option value="confirmed" selected>@@AG:fields:option-7@@</option></select></label>
      <label>@@AG:fields:label-4@@ <select id="filter"><option value="raw">@@AG:fields:option-8@@</option><option value="capacitor" selected>@@AG:fields:option-9@@</option><option value="reset">@@AG:fields:option-10@@</option></select></label>
    </div>
    <p id="status" role="status">@@AG:fields:p@@</p>
<div data-material="Load and charge">Try loading twice, waiting and reversing.</div><div data-receiver="Peak touch, joint effort and selected charge, scaled to the strongest."></div>
  </div>
  <section>
    <p>@@AG:fields:p-2@@</p>
    <p>@@AG:fields:p-3@@</p>
    <p>@@AG:fields:p-4@@</p>
    <p>@@AG:fields:p-5@@</p>
    <p><a href="contact-integration.html">Replay the live feeding and moving-contact follow-up</a></p>
  </section>
</main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script type="module" src="sensory_capacitor_view.js"></script>
<script src="../style/pin.js" data-pin="#board"></script>
</body>
</html>
