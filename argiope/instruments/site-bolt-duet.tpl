<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="icon" href="icon.png"><link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--bg);font:16px/1.45 Georgia,serif}
main{width:min(1060px,94%);margin:1.4rem auto}header,.row{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
a,summary{color:var(--acc)}h1{font-size:clamp(2rem,6vw,3.8rem);letter-spacing:-.04em;line-height:1;margin:.9rem 0 .45rem}
p{margin:.5rem 0 .9rem}h2{font-size:1.25rem;margin:0}header,.stats,button,select,label,output,small{font:14px/1.4 system-ui,sans-serif}
.grid{display:grid;grid-template-columns:1.8fr 1fr;gap:16px;align-items:start}
section,aside{min-width:0;background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:14px}
canvas{display:block;width:100%;height:auto;border-radius:10px;touch-action:none;cursor:grab}
canvas:active{cursor:grabbing}.stats{display:flex;justify-content:space-between;gap:6px;padding:10px 0;flex-wrap:wrap;font-variant-numeric:tabular-nums}
button,select{color:inherit;background:var(--bg);border:1px solid var(--line);border-radius:7px;min-height:38px;padding:6px 9px;cursor:pointer}
button:hover,select:hover{border-color:var(--acc)}.primary{background:var(--acc);color:var(--panel);min-width:74px}
label{display:block;margin:10px 0;color:var(--dim)}label select{display:block;width:100%;margin-top:3px;color:var(--ink)}
#status{font:600 1.13rem Georgia;min-height:1.4em}
small{display:block;color:var(--dim);margin-top:9px;font-size:13px}
article{border-top:1px solid var(--line);padding:10px 0}article output{display:block;font-variant-numeric:tabular-nums;margin:4px 0}
#name0{color:var(--ash)}#name1{color:var(--ember)}
meter{width:100%;height:13px}#meter0{accent-color:var(--ash)}#meter1{accent-color:var(--ember)}
details{margin-top:16px}summary{cursor:pointer}details p{max-width:76ch}
@media(max-width:740px){.grid{grid-template-columns:1fr}section,aside{padding:10px}main{margin:.8rem auto}.row{gap:5px}button,select{font-size:13px;padding:6px}.stats{font-size:12px}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
<header><a href="./">← BOLT arena</a><span>Two-body simulation · 2 × 1.5 m</span></header>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p>
<div class="grid"><section>
<canvas id="arena" width="960" height="720" aria-label="Two rolling spheres, their paths and spreading knocks. Drag to move either starting point."></canvas>
<div class="stats"><strong id="apart"></strong><span id="steps"></span><span id="time"></span><span id="energy"></span></div>
<div class="row"><button id="pause" class="primary">@@AG:fields:button@@</button><button id="reset">@@AG:fields:button-2@@</button><button id="shuffle">@@AG:fields:button-3@@</button>
<select aria-label="Playback speed" id="speed"><option value="1">@@AG:fields:option@@</option><option value="4">@@AG:fields:option-2@@</option><option selected value="8">@@AG:fields:option-3@@</option><option value="16">@@AG:fields:option-4@@</option></select></div>
<small>Drag a shell to set a new start. Changing the floor or rhythm replays the same positions. Rings show emitted knocks.</small>
</section>
<aside>
<div id="status" role="status"></div>
<label>@@AG:fields:label@@<select id="protocol"><option value="hold">@@AG:fields:option-5@@</option><option value="trade">@@AG:fields:option-6@@</option></select></label>
<label>@@AG:fields:label-2@@<select id="surface"><option value="smooth">@@AG:fields:option-7@@</option><option value="uneven">@@AG:fields:option-8@@</option><option value="flat">@@AG:fields:option-9@@</option><option value="silent">@@AG:fields:option-10@@</option></select></label>
<label>@@AG:fields:label-3@@<select id="first"><option value="0">@@AG:fields:option-11@@</option><option value="1">@@AG:fields:option-12@@</option></select></label>
<article><div class="row"><h2 id="name0">@@AG:fields:h2@@</h2><span id="note0"></span></div><meter id="meter0" min="0" max="1" aria-label="BOLT received strength"></meter><output id="heard0"></output><small id="choice0"></small></article>
<article><div class="row"><h2 id="name1">@@AG:fields:h2-2@@</h2><span id="note1"></span></div><meter id="meter1" min="0" max="1" aria-label="SPRK+ received strength"></meter><output id="heard1"></output><small id="choice1"></small></article>
<button id="odd">@@AG:fields:button-4@@</button>
<small id="case"></small>
</aside></div>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
</details></main>
<script src="../style/pyro.js"></script><script src="../arena/parts.js"></script>
<script src="../style/effortcell_parts.js"></script><script src="../style/effortcell.js"></script>
<script src="twin.js"></script><script src="taps.js"></script>
<script type="module" src="duet-view.js"></script>
</body></html>
