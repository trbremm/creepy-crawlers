<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<style>
body{background:#f8ecd5;color:#422915;max-width:1120px;margin:3vh auto;padding:0 4vw;font:17px/1.48 Georgia,serif}
header,section,label,button,select,output,small{font:600 14px/1.5 system-ui}
header{border-bottom:1px solid #ae906c;padding:10px 0;letter-spacing:.14em;text-transform:uppercase}
h1{font-size:clamp(34px,5vw,56px);font-weight:400;line-height:1.04;margin:20px 0 8px}
main{display:grid;grid-template-columns:1.45fr 1fr;gap:4%;margin-top:20px}
canvas{display:block;width:100%;border-radius:12px}
button,select{background:#fff7e6;color:inherit;border:1px solid #98714c;border-radius:6px;padding:7px 12px;cursor:pointer}
button:hover,select:hover{background:#eddbb9}button:first-child{background:#50311b;color:#fff4db}
input{accent-color:#934624}input[type=range]{width:100%;margin:7px 0 12px}
section,nav{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin:12px 0}
nav button{flex:auto}p{margin:8px 0 16px}details{margin:18px 0}summary{cursor:pointer}
small{font-weight:400}a{color:inherit}output{color:#8e3915}aside{min-width:0}
@media(max-width:820px){main{display:block}aside{margin-top:14px}}
</style>
<header>Creepy Crawlers &nbsp; / &nbsp; Curved volumes</header>
<h1>@@AG:fields:h1@@</h1>
Two rhythms enter the root. Seven forks later, one of 128 leaves answers.
<main><div>
<canvas id="tree" width="1280" height="1280" aria-label="Radial schematic of 128 leaves, with active nodes and a fading history of leaf arrivals"></canvas>
<section><span id="time"></span><output id="leaf"></output></section>
<nav><button id="run">@@AG:fields:button@@</button><button id="step">@@AG:fields:button-2@@</button><button id="reset">@@AG:fields:button-3@@</button></nav>
</div>
<aside>
<div data-material="Listening forks">Step through the tree. Each sibling pair bends separately. The reference check runs disconnected.</div>
<canvas id="waves" width="880" height="340" aria-label="Two root waves and the interference envelope over one cycle"></canvas>
<small>Amber shows the power difference between the two root sockets.</small>
<section><label for="speed">@@AG:fields:label@@</label>
<select id="speed"><option value="1">@@AG:fields:option@@ &amp; @@AG:fields:option-2@@</option><option value="0">@@AG:fields:option-3@@ &amp; @@AG:fields:option-4@@</option><option value="-1">@@AG:fields:option-5@@ &amp; @@AG:fields:option-6@@</option></select></section>
<label for="phase">@@AG:fields:label-2@@ &nbsp; <output id="degrees"></output></label>
<input id="phase" type="range" min="0" max="360" value="@@AG:initial:phase@@">
<label for="drift">@@AG:fields:label-3@@ &nbsp; <output id="offset"></output></label>
<input id="drift" type="range" min="0" max="127" value="@@AG:initial:drift@@">
<section><label><input id="solo" type="checkbox"> Mute second wave</label>
<label><input id="hold" type="checkbox"> Skip doubling</label></section>
<p>@@AG:fields:p@@</p>
<p>@@AG:fields:p-2@@</p>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
<small id="check"></small></details>
<a href="router.html">Compare with the bit-addressed router</a>
</aside></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script><script src="moire_data.js"></script>
<script src="moire.js"></script></html>
