<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="icon" type="image/png" sizes="192x192" href="icon.png">
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:980px;margin:auto;padding:20px clamp(14px,4vw,36px) 48px}a{color:var(--acc)}
h1,h2,p{margin:0}h1{font:600 clamp(2.4rem,7vw,4.6rem)/1.1 Georgia,serif;letter-spacing:-.04em;margin:24px 0 8px}h2{font:600 1.35rem Georgia,serif}
.intro{max-width:64ch}.bench{background:var(--panel);border:1px solid var(--line);border-radius:16px;margin:22px 0;overflow:hidden}
header,.transport,.settings,.custom,footer{padding:14px clamp(12px,3vw,24px)}header,.settings,.custom,.transport{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header{justify-content:space-between;border-bottom:1px solid var(--line)}label{display:flex;align-items:center;gap:8px}select,button,input{font:inherit}
button,select{background:var(--panel);color:var(--ink);border:1px solid var(--mute);border-radius:6px;padding:7px 11px;cursor:pointer}button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid var(--ash);outline-offset:2px}
.primary{background:var(--ink);color:var(--bg);font-weight:650}button[aria-pressed=true]{background:var(--acc);color:var(--bg)}.transport{border-top:1px solid var(--line)}.transport input{flex:1;min-width:80px;accent-color:var(--acc)}output,.num{font-variant-numeric:tabular-nums}
canvas{display:block;width:100%;height:clamp(210px,32vw,300px);background:#f4ead5}.readouts{display:grid;grid-template-columns:repeat(3,1fr);border-top:1px solid var(--line)}.readouts div{padding:10px clamp(8px,2vw,20px);border-right:1px solid var(--line)}.readouts div:last-child{border:0}.readouts small{display:block;color:var(--mute)}.readouts strong{font-size:clamp(.9rem,2.4vw,1.3rem)}
.settings{border-top:1px solid var(--line)}footer{padding-top:0;color:var(--mute)}.custom[hidden]{display:none}details{margin-top:16px}summary{cursor:pointer}details p{margin:8px 0}.custom{background:var(--bg)}
@media(max-width:550px){.settings label{width:100%;justify-content:space-between}.transport{gap:6px}.transport button{padding:7px}.readouts div{padding:7px}.readouts small{font-size:.77rem}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
<nav><a href="index.html">← BOLT twin</a> · <a href="senses.html">Sensor bench</a> · <a href="./#context-recall">Approach replay</a></nav>
<h1>@@AG:fields:h1@@</h1>
<p class="intro">@@AG:fields:p@@</p>
<section class="bench" aria-label="Interactive BOLT recall circuit">
<header><h2>@@AG:fields:h2@@</h2><label>@@AG:fields:label@@ <select id="scene">
<option value="school">@@AG:fields:option@@ &amp; @@AG:fields:option-2@@</option><option value="loss">@@AG:fields:option-3@@</option><option value="recovery">@@AG:fields:option-4@@</option><option value="custom">@@AG:fields:option-5@@</option>
</select></label></header>
<div id="custom" class="custom" hidden><span>Add one tick</span><button data-cue="0">@@AG:fields:button@@</button><button data-cue="1">@@AG:fields:button-2@@</button><button data-cue="missing">@@AG:fields:button-3@@</button><button id="clear">@@AG:fields:button-4@@</button></div>
<canvas id="diagram" role="img" aria-label="Recall circuit"></canvas>
<div class="readouts"><div><small>Acceleration</small><strong id="acc"></strong></div><div><small>Net arena goal</small><strong id="goal"></strong></div><div><small>Left / right power</small><strong id="power"></strong></div></div>
<div class="transport"><button class="primary" id="play">@@AG:fields:button-5@@</button><button id="next">@@AG:fields:button-6@@</button><input id="time" type="range" min="0" value="@@AG:initial:time@@" aria-label="Replay tick"><output id="tick" for="time"></output></div>
<div class="settings"><label>@@AG:fields:label-2@@ <select id="mode"><option value="temporal">@@AG:fields:option-6@@</option><option value="current">@@AG:fields:option-7@@</option></select></label>
<label>@@AG:fields:label-3@@ <select id="seed"><option>@@AG:fields:option-8@@</option><option>@@AG:fields:option-9@@</option><option>@@AG:fields:option-10@@</option></select></label>
<button id="swap" aria-pressed="false">@@AG:fields:button-7@@</button></div>
<footer><span id="context"></span> <span id="effect"></span></footer>
</section>
<details><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p></details>
<details id="atlas"><summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-5@@</p>
<div class="settings">
<label>@@AG:fields:label-4@@ <select id="atlas-job"><option>@@AG:fields:option-11@@</option><option>@@AG:fields:option-12@@</option><option>@@AG:fields:option-13@@</option></select></label>
<label>@@AG:fields:label-5@@ <select id="atlas-route"><option>@@AG:fields:option-14@@</option><option>@@AG:fields:option-15@@</option><option>@@AG:fields:option-16@@</option><option>@@AG:fields:option-17@@</option><option>@@AG:fields:option-18@@</option><option>@@AG:fields:option-19@@</option><option>@@AG:fields:option-20@@</option></select></label>
</div>
<p id="atlas-count"></p>
<meter id="atlas-meter" min="0" max="0.15" style="width:100%"></meter>
<p><output id="atlas-score" aria-live="polite"></output> Lower mean squared error is better within a question. These are recorded comparisons. The rolling replay above uses a different brain.</p>
</details>
<script src="recall/atlas-data.js"></script>
<script>
{
  const field = key => document.getElementById("atlas-" + key);
  function compareAtlas() {
    const [two, total, none, errors] = window.asterAtlas[field("job").selectedIndex];
    field("count").textContent = "Local choices across " + total + " seams · " + two +
      " chained two shapes · " + (total-two-none) + " used one shape · " + none + " kept the mean.";
    const error = errors[field("route").selectedIndex];
    field("meter").value = error;
    field("score").textContent = "Error " + error.toFixed(5) + " · local choice " + errors[0].toFixed(5) + ".";
  }
  for (const key of ["job","route"]) field(key).addEventListener("change", compareAtlas);
  if (location.hash === "#atlas") document.getElementById("atlas").open = true;
  compareAtlas();
}
</script>
<noscript>This toy requires JavaScript.</noscript>
</main><script src="motor-volume.js"></script><script src="motor-volume-weights.js"></script><script type="module" src="recall/view.js"></script><script>if (location.hash === "#context-recall") location.replace("./#context-recall");</script></body></html>
