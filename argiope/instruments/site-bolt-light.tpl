<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css"><link rel="icon" href="icon.png">
<style>
*{box-sizing:border-box}body{background:var(--bg);color:var(--ink);font:17px/1.45 Georgia,serif;margin:0}
main{width:min(870px,93%);margin:1.6rem auto}a{color:var(--acc)}
h1{font-size:clamp(2rem,6vw,3.6rem);margin:.6em 0 .25em;line-height:1}
section{padding:clamp(12px,3vw,24px);background:var(--panel);border:1px solid var(--line);border-radius:16px}
.row{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px}
button,input,output,small,.row{font:14px/1.4 system-ui,sans-serif}
button,input::file-selector-button{border:1px solid var(--line);border-radius:6px;padding:8px;color:inherit;background:var(--bg);cursor:pointer}
input{max-width:100%}#at{width:100%;accent-color:var(--acc);margin:10px 0}
canvas{display:block;width:100%;height:auto;border-radius:10px}
h2{font-size:1.3rem}small{color:var(--dim)}#error{color:var(--acc)}
output{font-variant-numeric:tabular-nums}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
<nav><a href="senses.html">← Sensor bench</a> · <a href="https://github.com/trbremm/creepy-crawlers/blob/main/sphero/LIGHT.md">Recording guide</a></nav>
<h1>@@AG:fields:h1@@</h1>
<p><a href="moving-eye.html">Try the moving eye</a> · Watch a simulated BOLT search for a lamp.</p>
<p>@@AG:fields:p@@</p>
<section>
<div class="row"><input type="file" id="file" aria-label="Open a light and yaw recording" accept=".jsonl,.ndjson"><button id="demo">@@AG:fields:button@@</button></div>
<p id="error" role="alert"></p>
<h2 id="source"></h2>
<canvas id="trace" width="900" height="360" aria-label="Light in lux and relative turn in degrees, by time"></canvas>
<input type="range" min="0" max="119" value="@@AG:initial:at@@" id="at" aria-label="Sample">
<div class="row"><output id="time"></output><output id="light"></output><output id="yaw"></output></div>
<p id="reference"></p>
<small>Files remain in this tab. The example crosses the signed yaw boundary. The curve unfolds it so a small turn stays small.</small>
</section>
<p>@@AG:fields:p-2@@</p>
</main><script src="../style/pyro.js"></script><script src="light.js"></script></body></html>
