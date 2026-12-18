<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>@@AG:fields:title@@</title>
  <style>
    :root{color-scheme:light dark;--paper:light-dark(#f5eee2,#19140f);--panel:light-dark(#fffbf1,#231b14);--ink:light-dark(#352317,#f5e5ce);--mute:light-dark(#6f5641,#c6ac92);--line:light-dark(#ddc8ad,#513a27);--accent:light-dark(#863c1e,#e5a078)}
    *{box-sizing:border-box}
    body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
    header,main{max-width:1180px;margin:auto;padding:0 clamp(16px,4vw,48px)}
    header{padding-top:21px;padding-bottom:22px}
    a{color:var(--accent)}
    h1,h2{font-family:Georgia,serif;line-height:1.13}
    h1{font-size:clamp(2.1rem,5vw,3.55rem);margin:.35em 0 .1em}
    h2{margin:0 0 .55em;font-size:1.4rem}
    p{margin:0 0 .85em}
    main{display:grid;grid-template-columns:minmax(0,2fr) minmax(245px,1fr);gap:22px;align-items:start;padding-bottom:48px}
    .board{position:sticky;top:10px}
    canvas{display:block;width:100%;height:auto;border-radius:12px;border:1px solid var(--line);background:#eddbb6}
    .panel{border:1px solid var(--line);border-radius:12px;background:var(--panel);padding:17px}
    .controls{display:grid;gap:14px}
    .control{display:grid;grid-template-columns:1fr auto;gap:4px 10px}
    .control input{grid-column:1/-1;width:100%;margin:0;accent-color:var(--accent)}
    .row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
    button{min-height:40px;padding:5px 13px;border-radius:20px;border:1px solid var(--line);color:var(--ink);background:var(--paper);font:inherit;cursor:pointer}
    button[aria-pressed=true],#play{background:var(--accent);color:var(--panel);border-color:var(--accent)}
    button:focus-visible,input:focus-visible{outline:2px solid var(--accent);outline-offset:3px}
    output,.small{color:var(--mute);font-size:.875rem}
    output,table{font-variant-numeric:tabular-nums}
    table{width:100%;border-collapse:collapse;font-size:.86rem}
    th,td{padding:5px 0;text-align:right;border-bottom:1px solid var(--line)}
    th:first-child{text-align:left}
    .stats{margin-top:16px}
    .stats p{margin:.65em 0 0}
    @media(max-width:780px){main{grid-template-columns:1fr}.board{position:relative;top:0}}
  </style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
  <header>
    <a href="../">← Home</a>
    <h1>@@AG:fields:h1@@</h1>
    <p>@@AG:fields:p@@</p>
  </header>
  <main>
    <div class="board">
      <canvas id="world" width="720" height="520" role="img" aria-label="A rolling beetle pushing the Sphero ball in an arena, with a chart of measured acceleration"></canvas>
      <noscript><p>@@AG:fields:p-2@@</p></noscript>
    </div>
    <section aria-label="Experiment">
      <div class="panel controls">
        <h2>@@AG:fields:h2@@</h2>
        <div data-material="Rolling surface">Change the launch or run again. Each trajectory starts on a fresh floor.</div>
        <button type="button" id="rerun">@@AG:fields:button@@</button>
        <p class="small">@@AG:fields:p-3@@</p>
        <div class="row" role="group" aria-label="Target motion">
          <button data-mode="still" aria-pressed="true">@@AG:fields:button-2@@</button>
          <button data-mode="approaching" aria-pressed="false">@@AG:fields:button-3@@</button>
          <button data-mode="receding" aria-pressed="false">@@AG:fields:button-4@@</button>
        </div>
        <label class="control">@@AG:fields:label@@ <output id="speed-value"></output><input id="speed" type="range" min="0.35" max="0.85" step="0.01" value="@@AG:initial:speed@@"></label>
        <label class="control">@@AG:fields:label-2@@ <output id="angle-value"></output><input id="angle" type="range" min="-35" max="35" step="1" value="@@AG:initial:angle@@"></label>
        <label class="control">@@AG:fields:label-3@@ <output id="bounce-value"></output><input id="bounce" type="range" min="0" max="0.9" step="0.01" value="@@AG:initial:bounce@@"></label>
        <div class="row">
          <label><input id="noise" type="checkbox"> Sensor noise</label>
        </div>
        <div class="row">
          <button id="play" type="button">@@AG:fields:button-5@@</button>
          <button id="reset" type="button">@@AG:fields:button-6@@</button>
          <button id="export" type="button">@@AG:fields:button-7@@</button>
        </div>
        <label class="control">@@AG:fields:label-4@@ <output id="time-value"></output><input id="time" type="range" min="0" max="4" step="0.02" value="@@AG:initial:time@@"></label>
        <output id="status" role="status"></output>
        <output id="shortfall"></output>
      </div>
      <div class="panel stats">
        <h2>@@AG:fields:h2-2@@</h2>
        <table>
          <thead><tr><th scope="col">Target</th><th scope="col">Time (s)</th><th scope="col">Impulse (N·s)</th></tr></thead>
          <tbody id="results"></tbody>
        </table>
        <p class="small">@@AG:fields:p-4@@</p>
        <p class="small">@@AG:fields:p-5@@</p>
      </div>
      <div class="panel stats" id="hardware">
        <h2>@@AG:fields:h2-3@@</h2>
        <p class="small">@@AG:fields:p-6@@</p>
        <label>@@AG:fields:label-5@@ <input id="hardware-file" type="file" accept=".jsonl,application/jsonl"></label>
        <button id="hardware-close" type="button" hidden>@@AG:fields:button-8@@</button>
        <p id="hardware-status" class="small" role="status"></p>
      </div>
    </section>
  </main>
  <script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
  <script src="../style/pyro.js"></script>
  <script src="../style/pin.js" data-pin="#world"></script>
  <script src="../style/effortcell_parts.js"></script>
  <script src="../style/effortcell.js"></script>
  <script type="module" src="view.mjs"></script>
</body>
</html>
