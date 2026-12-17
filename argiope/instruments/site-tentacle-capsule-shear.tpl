<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>@@AG:fields:title@@</title>
  <link rel="stylesheet" href="../style/pyro.css">
  <style>
    main { max-width: 62rem; margin: auto; padding: 1.25rem; }
    .bench { display: grid; grid-template-columns: minmax(0, 3fr) minmax(12rem, 2fr); gap: 1.25rem; align-items: start; }
    canvas { display: block; width: 100%; height: auto; border-radius: .25rem; }
    label { display: block; margin-top: .75rem; }
    input { width: 100%; }
    output { display: block; margin-top: .8rem; font-variant-numeric: tabular-nums; }
    @media (max-width: 38rem) { .bench { grid-template-columns: 1fr; } }
  </style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
  <nav><a href="./#shear-compliance">Tentacles</a></nav>
  <h1>@@AG:fields:h1@@</h1>
  <div class="bench">
    <canvas id="capsule" width="640" height="360" aria-label="Two views of one capsule shearing in perpendicular directions"></canvas>
    <div>
      <p>@@AG:fields:p@@</p>
      <label for="platen-x">@@AG:fields:label@@</label>
      <input id="platen-x" type="range" min="0" max="15" step="0.5" value="@@AG:initial:platen-x@@">
      <label for="platen-y">@@AG:fields:label-2@@</label>
      <input id="platen-y" type="range" min="0" max="15" step="0.5" value="@@AG:initial:platen-y@@">
      <div data-material="Capsule shear">Press, release and wait. Clear to restore the elastic starting shape.</div>
      <button id="press">@@AG:fields:button@@</button>
      <button id="settle">@@AG:fields:button-2@@</button>
      <button id="release" type="button">@@AG:fields:button-3@@</button>
      <output id="measurements" for="platen-x platen-y"></output>
      <p>@@AG:fields:p-2@@</p>
    </div>
  </div>
</main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script>
<script type="module" src="./capsule-shear-view.mjs"></script>
<script src="../style/pin.js" data-pin="#capsule"></script>
</body>
</html>
