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
  label { display: inline-flex; gap: 6px; align-items: center; }
  select { font: inherit; }
  .controls { display: flex; flex-wrap: wrap; gap: 10px 16px; margin-top: 12px; }
  table { width: 100%; border-collapse: collapse; font-variant-numeric: tabular-nums; }
  th, td { padding: 4px; text-align: right; border-bottom: 1px solid currentColor; }
  th:first-child { text-align: left; }
  [hidden] { display: none; }
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<nav><a href="../">Home</a> · <a href="./">Volume viewer</a></nav>
<h1>@@AG:fields:h1@@</h1>
<main>
  <div class="stage">
    <canvas id="layout" width="640" height="420" aria-label="Zeta arc, read sockets and open hold arms"></canvas>
    <div class="controls">
      <label>@@AG:fields:label@@ <select id="arc"></select></label>
      <label>@@AG:fields:label-2@@ <select id="placement"></select></label>
      <label>@@AG:fields:label-3@@ <select id="mode">
        <option value="2">@@AG:fields:option@@</option><option value="1">@@AG:fields:option-2@@</option><option value="0">@@AG:fields:option-3@@</option>
      </select></label>
      <label>@@AG:fields:label-4@@ <select id="wait"><option>@@AG:fields:option-4@@</option><option selected>@@AG:fields:option-5@@</option></select></label>
      <label>@@AG:fields:label-5@@ <select id="seed"><option>@@AG:fields:option-6@@</option><option>@@AG:fields:option-7@@</option><option>@@AG:fields:option-8@@</option></select></label>
    </div>
    <p id="status" role="status">@@AG:fields:p@@</p>
<div data-material="Two tips">Try loading twice, waiting and reversing.</div><div data-receiver="Relative tip signals for the chosen placement, read mode and wait."></div>
  </div>
  <section>
    <p>@@AG:fields:p-2@@</p>
    <p>@@AG:fields:p-3@@</p>
    <table id="scores" hidden>
      <thead><tr><th scope="col">Socket</th><th scope="col">Tap error (RMS)</th><th scope="col">Tip score</th></tr></thead>
      <tbody></tbody>
    </table>
    <p>@@AG:fields:p-4@@</p>
    <h2>@@AG:fields:h2@@</h2>
    <p>@@AG:fields:p-5@@</p>
    <p>@@AG:fields:p-6@@</p>
    <p><a href="results/zeta_layout_20261211.json">Raw data and recorded examples</a></p>
    <p><a href="results/zeta_crossing_20261211.json">Raw crossing results</a></p>
    <p><a href="memory-tiers.html">Replay the fast, delay and hold tiers</a></p>
  </section>
</main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script src="zeta_view.js"></script>
<script src="../style/pin.js" data-pin="#layout"></script>
</body>
</html>
