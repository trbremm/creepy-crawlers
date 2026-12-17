<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.45 system-ui,sans-serif}
main{width:min(1280px,95vw);margin:0 auto 60px}
header,.row,nav{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
header,.row{justify-content:space-between}
header{margin:8px 0 18px}
h1,h2{font:normal 50px/1.1 Georgia,serif;margin:0}
h2{font-size:27px}
small,.tag{font:bold 11px/1.6 system-ui;letter-spacing:.14em;text-transform:uppercase;color:var(--dim)}
p{margin:8px 0 14px;color:var(--dim);font-size:15px}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 325px;gap:24px;align-items:start}
#stage{position:sticky;top:8px}
canvas{display:block;width:100%;border-radius:16px;box-shadow:0 0 0 1px var(--line)}
#pond{touch-action:none;cursor:crosshair}
button{color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:22px;padding:9px 14px;font:600 14px system-ui;cursor:pointer}
button:hover{border-color:var(--acc)}
button[aria-pressed=true],#pause{background:var(--ink);color:var(--bg)}
section{padding:14px 0;border-top:1px solid var(--line)}
section:first-child{padding-top:0;border:0}
#signals button,#names button{flex:1;padding:9px 6px}
#brain{margin:12px 0}
#clock,#count,#reads{font:600 14px monospace}
#reads{color:var(--acc)}
#bar{padding:12px 0}
strong{color:var(--ink)}
#hint{font:italic 17px Georgia,serif}
@media(min-width:950px){.layout{grid-template-columns:minmax(0,min(100% - 349px,130vh)) 325px;justify-content:center}}
@media(max-width:949px){.layout{display:block}#stage{position:relative;top:0}header{margin:10px 0}h1{font-size:38px}aside{max-width:620px;margin:auto}#brain{max-width:400px}#hint{font-size:15px}#bar{gap:4px}button{padding:8px 11px}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>

<main>
<header><div><small>Moiré cells &nbsp; / &nbsp; a brain nursery</small><h1>@@AG:fields:h1@@</h1></div>
<nav><button id="pause">@@AG:fields:button@@</button><button id="speed">@@AG:fields:button-2@@</button><button id="reset">@@AG:fields:button-3@@</button></nav></header>
<div class="layout"><div id="stage">
<canvas id="pond" width="1200" height="795" aria-label="Four stem cells chase lettered fruit. Drag a fruit or tap the pool to move the chosen fruit."></canvas>
<div class="row" id="bar"><span id="hint">Drag a fruit or tap the pool to move the target.</span><span id="clock"></span></div>
</div><aside>
<div data-material="Four listeners">Switch words. Each swimmer carries eight bends in its listener.</div>
<section><div class="row"><small>Three signals</small><span id="reads"></span></div>
<p>@@AG:fields:p@@</p>
<nav id="signals"><button>@@AG:fields:button-4@@</button><button>@@AG:fields:button-5@@</button><button>@@AG:fields:button-6@@</button><button id="auto">@@AG:fields:button-7@@</button></nav>
<p id="call"></p>
<button id="reverse">@@AG:fields:button-8@@</button>
</section>
<section><div class="row"><h2 id="who">@@AG:fields:h2@@</h2><span id="count"></span></div>
<canvas id="brain" width="640" height="340" aria-label="Eight regulators and the selected cell’s learned map of the current"></canvas>
<nav id="names"><button>@@AG:fields:button-9@@</button><button>@@AG:fields:button-10@@</button><button>@@AG:fields:button-11@@</button><button>@@AG:fields:button-12@@</button></nav>
<p id="status"></p>
</section>
<section><small>Inside a stem cell</small>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<p>@@AG:fields:p-4@@</p>
</section></aside></div></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script><script src="dish.js"></script><script src="view.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script></body></html>
