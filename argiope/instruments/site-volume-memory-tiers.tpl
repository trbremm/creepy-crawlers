<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
  :root { color-scheme: light dark; }
  body { margin: 0 auto; max-width: 1080px; padding: 18px; font: 16px/1.5 system-ui, sans-serif; }
  main, .experiment { display: grid; gap: 24px; }
  @media (min-width: 820px) {
    main, .experiment { grid-template-columns: 3fr 2fr; }
    .stage { position: sticky; top: 12px; align-self: start; }
  }
  canvas { width: 100%; display: block; border-radius: 8px; }
  .controls { display: flex; flex-wrap: wrap; gap: 10px 16px; margin-top: 12px; }
  select { font: inherit; }
  #capacitor { margin-top: 48px; }
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<nav><a href="../">Home</a> · <a href="./">Volume viewer</a> · <a href="zeta.html">Zeta loops</a></nav>
<h1>@@AG:fields:h1@@</h1>
<main>
  <div class="stage">
    <canvas id="board" width="640" height="395" aria-label="Recorded fast bit, delay returns and gated hold bit for an example cue change"></canvas>
    <div class="controls">
      <label>@@AG:fields:label@@ <select id="density"><option value="0">@@AG:fields:option@@</option><option value="1">@@AG:fields:option-2@@</option></select></label>
      <label>@@AG:fields:label-2@@ <select id="layout"><option value="zeta">@@AG:fields:option-3@@</option><option value="doubling">@@AG:fields:option-4@@</option></select></label>
      <label>@@AG:fields:label-3@@ <select id="relay"><option value="0">@@AG:fields:option-5@@</option><option value="1" selected>@@AG:fields:option-6@@</option><option value="2">@@AG:fields:option-7@@</option></select></label>
    </div>
    <p id="status" role="status">@@AG:fields:p@@</p>
<div data-material="Memory returns">Try loading twice, waiting and reversing.</div><div data-receiver="Peak fast, gated and selected delay returns in display order."></div>
  </div>
  <section>
    <p>@@AG:fields:p-2@@</p>
    <p>@@AG:fields:p-3@@</p>
    <p>@@AG:fields:p-4@@</p>
    <p><a href="results/memory_tiers_20261211_board.json">Raw data and recorded examples</a></p>
  </section>
</main>
<h2 id="capacitor">@@AG:fields:h2@@</h2>
<div class="experiment" aria-labelledby="capacitor">
  <div class="stage">
    <canvas id="capacitor-board" width="640" height="395" aria-label="Recorded cue, capacitor charge and hold-bit outputs on a shared time axis"></canvas>
    <div class="controls">
      <label>@@AG:fields:label-4@@ <select id="capacitor-scene"></select></label>
      <label>@@AG:fields:label-5@@ <select id="capacitor-density"><option value="1">@@AG:fields:option-8@@</option><option value="2">@@AG:fields:option-9@@</option></select></label>
    </div>
    <p id="capacitor-status" role="status">@@AG:fields:p-5@@</p>
  </div>
  <section>
    <p>@@AG:fields:p-6@@</p>
    <p>@@AG:fields:p-7@@</p>
    <p>@@AG:fields:p-8@@</p>
    <p>@@AG:fields:p-9@@</p>
    <p><a href="results/capacitor_gate_20261211_reset.json">Raw capacitor trials</a></p>
  </section>
</div>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script src="memory_tiers_view.js"></script>
<script type="module" src="capacitor_gate_view.js"></script>
<script src="../style/pin.js" data-pin="#board, #capacitor-board"></script>
</body>
</html>
