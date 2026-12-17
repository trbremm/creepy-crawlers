<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box;min-width:0}
body{margin:0;color:var(--ink);background:var(--bg);font:17px/1.48 "Alegreya Sans",system-ui,sans-serif}
main{width:min(1210px,93%);margin:18px auto 64px}
h1,h2{font-family:Alegreya,Georgia,serif;line-height:1.08;letter-spacing:-.015em;margin:0}
h1{font-size:clamp(32px,4vw,48px)}
h2{font-size:26px;margin:1.1em 0 .4em}
p{margin:.5em 0 1em;max-width:66ch}a{color:var(--acc)}
.lede,small{color:var(--dim)}.lede{margin-bottom:18px}
.stage{display:grid;grid-template-columns:1.8fr 1fr;gap:clamp(18px,3vw,40px);align-items:start}
.view{position:sticky;top:10px}
#plate{border-radius:11px;overflow:hidden;background:var(--wood);border:1px solid var(--line);aspect-ratio:760/580}
canvas{display:block;width:100%;height:100%;touch-action:none;cursor:grab}canvas:active{cursor:grabbing}
.row{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:10px 0}
button{color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:7px;min-height:40px;padding:5px 13px;font:inherit;cursor:pointer}
button:hover,button:focus-visible{border-color:var(--acc)}button[aria-pressed=true]{color:var(--bg);background:var(--ink)}
input{accent-color:var(--acc);width:100%;margin:12px 0}
fieldset{border:0;padding:0;margin:0 0 12px}legend,b{font-weight:700}
output{color:var(--acc);font-variant-numeric:tabular-nums}
#status{margin-left:auto}aside{font-size:16px}
aside>p{margin-top:0}hr{border:none;border-top:1px solid var(--line);margin:20px 0}
@media(max-width:850px){.stage{display:block}.view{position:static}main{margin-top:12px}.row{gap:6px}button{padding:5px 10px}aside{margin-top:15px}#status{font-size:14px}}
@media(max-height:680px){.view{position:static}}
</style>
<script src="../style/hyper-slice.js"></script>
<script src="../style/hyper-places.js"></script>
<script src="../style/hyper-bench.js"></script>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>

<main>
<h1>@@AG:fields:h1@@</h1>
<p class="lede">@@AG:fields:p@@</p>
<div class="stage">
<div class="view">
<div id="plate"><canvas aria-label="Live flight seen from above. Drag a lamp or tap the wood to move the nearest lamp. Use the lamp buttons to pass the beat."></canvas></div>
<div class="row"><button id="pause">@@AG:fields:button@@</button><button id="launch">@@AG:fields:button-2@@</button><button id="reset">@@AG:fields:button-3@@</button><output id="status"></output></div>
<div class="row"><button id="lift">@@AG:fields:lift@@</button><button id="lower">@@AG:fields:lower@@</button><output id="height"></output></div>
<small>@@AG:fields:disturb@@</small>
</div>
<aside>
      <div data-material="Flight adders">Pass the flash from one lamp to the other.</div>
<fieldset><legend>Who flashes next?</legend>
<div class="row" id="modes">
<button data-mode="A" aria-pressed="true">@@AG:fields:button-4@@</button><button data-mode="B" aria-pressed="false">@@AG:fields:button-5@@</button>
<button data-mode="split" aria-pressed="false">@@AG:fields:button-6@@</button><button data-mode="dark" aria-pressed="false">@@AG:fields:button-7@@</button>
</div>
<small>Switch lamps during a chase. The clock keeps going.</small>
<label class="row"><input type="checkbox" id="hungry" checked> @@AG:fields:hunger@@</label>
<small>Untick before a flight. Let the light build a strong signal, then tick again. Watch when the fly leaves its starting place.</small>
<label class="row"><input type="checkbox" id="forget"> Forget the rhythm when the other lamp takes over</label></fieldset>
<p><b>Drag either lamp</b> or tap the wood to move the nearer one. A new flight starts after a catch.</p>
<label for="gap"><b>Time between flashes</b> &nbsp; <output id="timing">65 / 135 ms</output></label>
<input id="gap" type="range" min="35" max="100" step="1" value="@@AG:initial:gap@@">
<small>Try two equal gaps of 100 ms. The fly still gives chase. How far can you stretch the rhythm?</small>
<div class="row"><label for="speed">@@AG:fields:label@@</label><select style="font:inherit;color:var(--ink);background:var(--panel);padding:4px" id="speed"><option value=".15">@@AG:fields:option@@</option><option value=".35" selected>@@AG:fields:option-2@@</option><option value="1">@@AG:fields:option-3@@</option></select></div>
<hr>
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-2@@ <b>Take turns</b>. Each lamp blinks every 200 ms. Together they can make the uneven rhythm the fly follows. The little scratches below the flight show the flashes from each lamp. The arrow shows the direction the eyes are asking for.</p>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@ <b>Forget the rhythm</b> and switch lamps mid-chase. The fly now stalls for about a third of a second while its memory hears three new gaps, then turns. In the earlier flight with the original pilot, on 12 new lamp layouts and timings with three readers and three bodies, the second lamp took over in 108 of 108 flights. Forgetting at the switch made every one of them later, by 0.30 to 0.43 s. When the second lamp kept the beat in the wrong order (short, short, long, long) the fly reached it in 0 of 108. <a href="../journal/#two-lamp">Journal</a>.</p>
<h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-5@@ <a href="index.html#rhythm-handoff">rhythm fly</a>. Its twelve eye columns see the lamps from its moving body. Frozen parts detect flashes, read the rhythm and estimate direction. A colony of 32 sites weighs hunger and the strength of the signal. Its output blends pursuit with hovering. A second colony learned how to steer and climb from the earlier pilot. Two memory channels keep track of drift. Five trained adders control the wings.</p>
<p>@@AG:fields:p-6@@</p>
<p><a href="rhythm-lab.html">Visit the lab and read the committee’s notebook</a> to try a single flash on a still head and see what the fly remembers in the dark.</p>
</aside>
</div>
</main>
<script src="../style/pyro.js"></script>
<script src="fly_parts.js"></script>
<script src="fly_calib.js"></script>
<script src="adder.js"></script>
<script src="rhythm-board.js"></script>
<script src="rhythm-world.js"></script>
<script src="rhythm-view.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script>
</body></html>

