<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}
body{margin:0;background:#19130f;color:#f6e5c4;font:16px/1.5 system-ui,sans-serif;--gold:#ffba76}
main,header{width:min(1160px,94%);margin:auto}
header,nav,.row{display:flex;align-items:center;justify-content:space-between;gap:12px}
header{padding:18px 0}
a{color:var(--gold);text-underline-offset:4px}
header a{text-decoration:none}
a:hover{text-decoration:underline}
.cc-home{display:inline-flex;align-items:center;gap:7px}
.cc-home svg{width:17px}
h1,h2{font:normal clamp(34px,4vw,55px)/1.1 Georgia,serif;margin:0;letter-spacing:-.035em}
h2{font-size:clamp(28px,3vw,42px)}
small,time{color:var(--gold);text-transform:uppercase;letter-spacing:.16em;font:600 12px/1.6 system-ui}
#stage{position:relative;background:#633f26}
canvas{display:block;width:100%;height:clamp(290px,44vh,540px);cursor:crosshair;touch-action:pan-y}
.cc-pinned canvas{height:100%}
#stage:after{content:'';position:absolute;inset:0;pointer-events:none;box-shadow:inset 0 0 35px #190e08ad}
button{color:inherit;background:none;border:0;cursor:pointer;font:inherit;min-height:44px}
:focus-visible{outline:3px solid #ffcb88;outline-offset:3px}
#still{border:1px solid #785739;border-radius:30px;font-size:14px;padding:0 16px}
.row{margin:12px 0;color:#e3caa9;font-size:14px}
nav{gap:0;position:relative;margin:10px 0 20px}
nav:before{content:'';position:absolute;top:21px;left:4%;right:4%;height:1px;background:#986439}
nav button{position:relative;flex:1;padding:0 0 6px;font:18px Georgia;color:#d4b895}
nav button:before{display:block;content:'';margin:15px auto 12px;width:11px;height:11px;border:1px solid #cf935e;border-radius:52% 43% 48% 46%;background:#291b12;box-shadow:0 0 0 5px #19130f}
nav button[aria-current]:before,nav button:hover:before{background:#ffb561;box-shadow:0 0 0 5px #19130f,0 0 0 6px #c57944,0 0 20px #ff9034}
nav button[aria-current],button:hover{color:var(--gold)}
article{border-top:1px solid #583e2d;padding:25px 0 36px;display:grid;grid-template-columns:40% 1fr;gap:5%}
p{margin:0 0 12px;color:#eddbc2;font:20px/1.45 Georgia}
article a{margin-right:20px;display:inline-block;padding:6px 0}
footer{padding:14px 0 24px;color:#c6a889;font-size:14px;border-top:1px solid #493528}
@media(max-width:700px){
header{flex-wrap:wrap;padding:10px 0;gap:6px}
h1{order:3;width:100%} canvas{height:clamp(245px,67vw,355px)}
article{display:block;padding:15px 0}h2{margin-bottom:12px}
nav button{font-size:16px}nav{margin:0 0 12px}p{font-size:18px}
#still{min-width:92px;padding:0 8px}main,header{width:92%}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<header>
<a class="cc-home" href="../" title="Back to the home page"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M2 7.5 8 2.5l6 5M4 6.5V13.5h3V10h2v3.5h3V6.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>Home</a>
<h1>@@AG:fields:h1@@</h1>
<small>December 2026</small>
</header>
<div id="stage"><canvas tabindex="0" aria-label="Cave wall" aria-describedby="hint"></canvas></div>
<main>
<div class="row"><span id="hint">Tap the wall or use arrow keys on it to guide the moth with light. Choose a day below.</span><button id="still">@@AG:fields:button@@</button></div>
<div data-material="Light on stone">Hold the light still and drag it away. Warm marks show where the wall is still bent. Pause to freeze them.</div>
<nav aria-label="December 2026 timeline"></nav>
<article aria-live="polite">
<div><time></time><h2></h2></div>
<div><p id="story"></p><a id="visit"></a><a id="source">Day’s journal ↗</a></div>
</article>
<footer>Seven paintings from the lab notebook. The moth follows a simple steering rule drawn for this wall. The links lead to the experiments and their records.</footer>
</main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script>
<script src="paint.js"></script>
<script src="cave.js"></script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body></html>
