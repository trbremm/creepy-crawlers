<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
  :root { color-scheme: light dark; }
  body { margin: 0 auto; max-width: 1050px; padding: 18px; font: 16px/1.5 system-ui, sans-serif; }
  main { display: grid; gap: 24px; }
  @media (min-width: 820px) {
    main { grid-template-columns: 3fr 2fr; }
    .stage { position: sticky; top: 12px; align-self: start; }
  }
  canvas { width: 100%; display: block; border-radius: 8px; }
  select, button { font: inherit; }
  .controls { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-top: 12px; }
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<nav><a href="../">Home</a> · <a href="./">Volume viewer</a></nav>
<h1>@@AG:fields:h1@@</h1>
<main>
  <div class="stage">
    <canvas id="tree" width="640" height="330" aria-label="Curved and flat tree routing diagrams"></canvas>
    <div class="controls">
      <label>@@AG:fields:label@@ <select id="router-model"><option value="direction">@@AG:fields:option@@</option><option value="school">@@AG:fields:option-2@@</option><option value="hand">@@AG:fields:option-3@@</option></select></label>
      <label>@@AG:fields:label-2@@ <select id="start"><option value="8">@@AG:fields:option-4@@</option></select></label>
      <label>@@AG:fields:label-3@@ <select id="target"></select></label>
      <button id="restart">@@AG:fields:button@@</button>
      <button id="advance">@@AG:fields:button-2@@</button>
    </div>
    <p id="status" role="status"></p>
<div data-material="Router branches">Try loading twice, waiting and reversing.</div><div data-receiver="Advance from Blank first. Sample lit nodes in the left tree followed by the right tree."></div>
  </div>
  <div>
    <p>@@AG:fields:p@@</p>
    <p>@@AG:fields:p-2@@</p>
    <p>@@AG:fields:p-3@@</p>
    <p>@@AG:fields:p-4@@</p>
    <p>@@AG:fields:p-5@@</p>
    <p>@@AG:fields:p-6@@</p>
    <p>@@AG:fields:p-7@@</p>
  </div>
</main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script><script src="../style/hyper-receiver.js"></script>
<script src="../style/pyro.js"></script>
<script src="router_replay.js"></script>
<script src="router_school_replay.js"></script>
<script src="router_direction_replay.js"></script>
<script src="router_view.js"></script>
<script src="../style/pin.js" data-pin="#tree"></script>
</body>
</html>
