<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="icon" href="icon.png">
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.5 Georgia,serif}
main{width:min(1110px,94%);margin:1.4rem auto 4rem}
a{color:var(--acc)}
h1{font-size:clamp(2rem,5vw,3.6rem);line-height:1.1;margin:.4rem 0}
h2{font-size:1.4rem;margin:.4rem 0}
p{margin:.4rem 0 1rem}
small,.eyebrow,label,button,select,output{font:600 14px/1.4 system-ui,sans-serif}
.eyebrow{letter-spacing:.14em;text-transform:uppercase;color:var(--acc)}
.layout{display:grid;grid-template-columns:1.55fr 1fr;gap:1.5rem;align-items:start;margin-top:1.3rem}
#stage{position:sticky;top:8px;background:var(--panel);padding:12px;border-radius:18px;border:1px solid var(--line)}
canvas{display:block;width:100%;border-radius:10px;cursor:crosshair}
.row,label{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:.65rem 0}
input{accent-color:var(--acc);min-width:0;flex:1}
button,select{background:var(--panel);color:var(--ink);padding:.5rem .7rem;border:1px solid var(--dim);border-radius:9px}
button{cursor:pointer}
button:first-child{color:var(--bg);background:var(--ink)}
output{font-variant-numeric:tabular-nums;min-width:4.5em;text-align:right}
hr{border:0;border-top:1px solid var(--line);margin:1.4rem 0}
#read{display:block;color:var(--dim);min-height:2.9em}
@media(max-width:760px){.layout{grid-template-columns:1fr}#stage{position:relative;top:0}main{margin-top:.6rem}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>

<main>
<div class="eyebrow"><a href="./">BOLT</a> &nbsp; / &nbsp; rolling twin &nbsp; · &nbsp; 50 Hz</div>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p>
<div class="layout">
<section id="stage">
<canvas id="board" width="1240" height="1040" aria-label="Overhead view of BOLT, its trail and the direction of the knock. Use the bearing slider to change direction."></canvas>
<div class="row"><button id="play">@@AG:fields:button@@</button><input id="time" type="range" aria-label="Replay tick" min="85" max="295" value="@@AG:initial:time@@"><output id="clock"></output></div>
<small id="read"></small>
</section>
<section>
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-2@@</p>
<label>@@AG:fields:label@@ <select id="mode"><option value="hungry">@@AG:fields:option@@</option><option value="fed">@@AG:fields:option-2@@</option><option value="tired">@@AG:fields:option-3@@</option></select></label>
<label>@@AG:fields:label-2@@ <input type="range" id="angle" min="-180" max="180" value="@@AG:initial:angle@@"><output id="angleText"></output></label>
<label>@@AG:fields:label-3@@ <select id="pattern"><option value="2">@@AG:fields:option-4@@</option><option value="1">@@AG:fields:option-5@@</option><option value="0">@@AG:fields:option-6@@</option></select></label>
<label>@@AG:fields:label-4@@ <input type="range" id="gap" min="6" max="70" value="@@AG:initial:gap@@"><output id="gapText"></output></label>
<label>@@AG:fields:label-5@@ <select id="floor"><option value="nominal">@@AG:fields:option-7@@</option><option value="slick">@@AG:fields:option-8@@</option></select></label>
<div class="row"><button id="again">@@AG:fields:button-2@@</button><button id="save">@@AG:fields:button-3@@</button></div>
<hr>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-5@@</p>
<p>@@AG:fields:p-6@@</p>
<a href="ear.html">Explore the stationary ear</a> · <a href="../journal/#d2026-12-13">Lab notes</a>
<hr>
<h2 id="omission">@@AG:fields:h2-4@@</h2>
<p>@@AG:fields:p-7@@</p>
<p>@@AG:fields:p-8@@</p>
<label>@@AG:fields:label-6@@ <select id="lane"><option>@@AG:fields:option-9@@</option><option selected>@@AG:fields:option-10@@</option><option>@@AG:fields:option-11@@</option></select></label>
<label>@@AG:fields:label-7@@ <select id="path"><option value="baseline">@@AG:fields:option-12@@</option><option selected value="slow">@@AG:fields:option-13@@</option><option value="slowLast">@@AG:fields:option-14@@</option><option value="slowEarlier">@@AG:fields:option-15@@</option></select></label>
<label>@@AG:fields:label-8@@ <select id="pauseTicks"><option value="100">@@AG:fields:option-16@@</option><option value="200">@@AG:fields:option-17@@</option><option value="400">@@AG:fields:option-18@@</option></select></label>
<table style="width:100%;font:14px/1.8 system-ui;text-align:right;font-variant-numeric:tabular-nums">
<thead><tr><th>History</th><th>New</th><th>Copy</th><th>Strong</th><th>Flip</th></tr></thead>
<tbody id="pairs"></tbody></table>
<p id="residue" aria-live="polite"></p>
<p>@@AG:fields:p-9@@</p>
<p>@@AG:fields:p-10@@</p>
</section></div></main>
<script src="disposition-data.js"></script><script src="disposition-view.js"></script>
<script src="../style/pyro.js"></script>
<script src="../arena/parts.js"></script>
<script src="../style/effortcell_parts.js"></script><script src="../style/effortcell.js"></script>
<script src="../decide/decide_parts.js"></script><script src="../decide/brain.js"></script>
<script src="twin.js"></script><script src="tapear.js"></script>
<script src="echo-weights.js"></script><script src="knock-weights.js"></script>
<script src="echo.js"></script><script src="echo-pilot.js"></script>
<script src="echo-arena.js"></script><script src="echo-view.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body></html>
