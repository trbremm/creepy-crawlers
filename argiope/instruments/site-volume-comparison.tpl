<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>@@AG:fields:title@@</title>
  <style>
    :root{color-scheme:light dark;--paper:light-dark(#f5eee2,#19140f);--panel:light-dark(#fffbf1,#231b14);--ink:light-dark(#352317,#f5e5ce);--line:light-dark(#ddc8ad,#513a27);--accent:light-dark(#863c1e,#e5a078)}
    *{box-sizing:border-box}
    body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
    main{max-width:1060px;margin:auto;padding:24px clamp(15px,4vw,48px) 55px}
    h1,h2{font-family:Georgia,serif;line-height:1.15}
    h1{font-size:clamp(2rem,4vw,3.2rem);margin:.35em 0}
    h2{margin:0 0 .45em}
    p{margin:0 0 .7em;max-width:70ch}
    a{color:var(--accent)}
    figure{margin:18px 0}
    img,canvas{display:block;width:100%;height:auto;border-radius:10px;border:1px solid var(--line);background:#f5ead6}
    figcaption{font-size:.875rem}
    .layout{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:18px;align-items:start;margin:21px 0}
    .layout canvas{position:sticky;top:10px}
    .panel{border:1px solid var(--line);border-radius:11px;background:var(--panel);padding:17px}
    .fields{display:flex;flex-wrap:wrap;gap:12px;margin:12px 0}
    .fields label{display:grid;gap:3px}
    input[type=number]{width:8em}
    button,select,input{font:inherit}
    button{padding:4px 11px;cursor:pointer}
    output,td{font-variant-numeric:tabular-nums}
    :is(#t-equality,#leaky-funnel) th,:is(#t-equality,#leaky-funnel) td{text-align:left;padding:3px 14px 3px 0}
    @media(max-width:680px){.layout{grid-template-columns:1fr}}
  </style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
  <a href="../">← Home</a>
  <h1>@@AG:fields:h1@@</h1>
  <p>@@AG:fields:p@@ <i>a</i> and the half-turned <i>b</i>. Where those fields meet determines how reliably the volume can compare them.</p>
  <figure><img src="comparison-clouds.png" alt="Six 3-D plots of three field adder seeds at full and half density, showing the input rings and strongest links to the middle adder"><figcaption>@@AG:fields:figcaption@@</figcaption></figure>
  <figure><img src="comparison-sockets.png" alt="Split inputs feed separate rings. Paired inputs meet before their sum is written to both rings."></figure>
  <div class="layout">
    <section class="panel">
      <h2>@@AG:fields:h2@@</h2>
      <div class="fields">
        <label>@@AG:fields:label@@ <input id="a" type="number" step="0.0078125" value="@@AG:initial:a@@"></label>
        <label>@@AG:fields:label-2@@ <input id="b" type="number" step="0.0078125" value="@@AG:initial:b@@"></label>
        <label>@@AG:fields:label-3@@ <select id="seed"><option value="1">@@AG:fields:option@@</option><option value="2">@@AG:fields:option-2@@</option><option value="3">@@AG:fields:option-3@@</option></select></label>
      </div>
      <p><label><input id="late" type="checkbox"> Start from a held 0.75 vs −0.75 pair</label></p>
      <output id="pair-reading" aria-live="polite">Loading frozen parts.</output>
    </section>
    <section class="panel">
      <h2>@@AG:fields:h2-2@@</h2>
      <p>@@AG:fields:p-2@@</p>
      <p><button id="step" disabled>@@AG:fields:button@@</button> <button id="reset" disabled>@@AG:fields:button-2@@</button></p>
      <output id="pass" aria-live="polite"></output>
    </section>
    <canvas id="sort-canvas" width="760" height="172" role="img" aria-label="Eight key and ID tiles with arcs showing the next neighbor comparisons"></canvas>
  </div>
  <p>@@AG:fields:p-3@@</p>
  <h2 id="chevron">@@AG:fields:h2-3@@</h2>
  <p>@@AG:fields:p-4@@ <a href="router.html">downward tree replay</a> tests the related problem of reaching the intended socket when neighbouring branches compete.</p>
  <p>@@AG:fields:p-5@@</p>
  <p>@@AG:fields:p-6@@</p>
  <div class="layout">
    <section class="panel">
      <h2>@@AG:fields:h2-4@@</h2>
      <p>@@AG:fields:p-7@@</p>
      <div class="fields">
        <label>@@AG:fields:label-4@@ <select id="chevron-exam"><option value="stream">@@AG:fields:option-4@@</option><option value="noise">@@AG:fields:option-5@@</option><option value="mismatch">@@AG:fields:option-6@@</option></select></label>
        <label>@@AG:fields:label-5@@ <select id="chevron-case"><option value="0">@@AG:fields:option-7@@</option><option value="1">@@AG:fields:option-8@@</option></select></label>
        <label>@@AG:fields:label-6@@ <select id="chevron-arm"><option value="ring">@@AG:fields:option-9@@</option><option value="open">@@AG:fields:option-10@@</option><option value="direct">@@AG:fields:option-11@@</option><option value="separated">@@AG:fields:option-12@@</option><option value="parallel">@@AG:fields:option-13@@</option></select></label>
        <label>@@AG:fields:label-7@@ <input id="chevron-tick" type="range" min="1" max="24" value="@@AG:initial:chevron-tick@@"></label>
      </div>
      <output id="chevron-reading" aria-live="polite">Loading recorded traces.</output>
    </section>
    <canvas id="chevron-plot" width="640" height="270" role="img" aria-label="Recorded output traces for both tip ports, with the activity threshold and selected tick"></canvas>
  </div>
  <section class="panel" id="t-equality">
    <h2>@@AG:fields:h2-5@@</h2>
    <p>@@AG:fields:p-8@@</p>
    <p>@@AG:fields:p-9@@</p>
    <div class="fields">
      <label>@@AG:fields:label-8@@ <select id="t-fixture"><option value="reversal">@@AG:fields:option-14@@</option><option value="to_tie">@@AG:fields:option-15@@</option><option value="missing">@@AG:fields:option-16@@</option><option value="lost">@@AG:fields:option-17@@</option><option value="staggered">@@AG:fields:option-18@@</option><option value="noise">@@AG:fields:option-19@@</option><option value="mismatch">@@AG:fields:option-20@@</option></select></label>
      <label>@@AG:fields:label-9@@ <input id="t-tick" type="range" min="1" max="24" value="@@AG:initial:t-tick@@"></label>
    </div>
    <p><output id="t-inputs" aria-live="polite">Loading recorded traces.</output></p>
    <table>
      <thead><tr><th scope="col">Stem</th><th scope="col">Activity</th><th scope="col">Equality port</th></tr></thead>
      <tbody>
        <tr><th scope="row">Direct</th><td id="t-direct-level"></td><td id="t-direct-state"></td></tr>
        <tr><th scope="row">Leaky</th><td id="t-leaky-level"></td><td id="t-leaky-state"></td></tr>
        <tr><th scope="row">Delay only</th><td id="t-delay-level"></td><td id="t-delay-state"></td></tr>
        <tr><th scope="row">Presence bypassed</th><td id="t-no_presence-level"></td><td id="t-no_presence-state"></td></tr>
      </tbody>
    </table>
  </section>
  <section class="panel" id="leaky-funnel">
    <h2>@@AG:fields:h2-6@@</h2>
    <p>@@AG:fields:p-10@@</p>
    <h3 id="eigen-dial">@@AG:fields:h3@@</h3>
    <p>@@AG:fields:p-11@@</p>
    <h3 id="junction-sphere">@@AG:fields:h3-2@@</h3>
    <p>@@AG:fields:p-12@@</p>
    <h3 id="write-phase">@@AG:fields:h3-3@@</h3>
    <p>@@AG:fields:p-13@@</p>
    <p>@@AG:fields:p-14@@</p>
    <div class="fields">
      <label>@@AG:fields:label-10@@ <select id="funnel-stream"><option value="nominal">@@AG:fields:option-21@@</option><option value="blocked">@@AG:fields:option-22@@</option><option value="pressure">@@AG:fields:option-23@@</option><option value="cascade">@@AG:fields:option-24@@</option></select></label>
      <label>@@AG:fields:label-11@@ <input id="funnel-tick" type="range" min="0" max="479" value="@@AG:initial:funnel-tick@@"></label>
    </div>
    <p><output id="funnel-status" aria-live="polite">Loading the stream.</output></p>
    <table>
      <thead><tr><th scope="col">Release</th><th scope="col">Correct</th><th scope="col">Wrong</th><th scope="col">Pending</th><th scope="col">In first neck</th></tr></thead>
      <tbody id="funnel-results"></tbody>
    </table>
  </section>
</main>
<script src="../style/pyro.js"></script>
<script src="../style/pin.js" data-pin="#sort-canvas, #chevron-plot"></script>
<script type="module" src="comparison-view.mjs"></script>
<script type="module" src="chevron-view.mjs"></script>
<script type="module" src="t-equality-view.mjs"></script>
<script type="module" src="leaky-funnel-view.mjs"></script>
</body>
</html>
