<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>@@AG:fields:title@@</title>
<style>
body{margin:0 auto 0;padding:0 4%;max-width:980px;font-size:17px}
h1{font:700 clamp(30px,5vw,50px)/1.05 var(--serif);margin:18px 0 8px}p{color:var(--mute);line-height:1.55;max-width:68ch}
canvas{width:100%;border-radius:12px;box-shadow:0 1px 0 var(--line),0 10px 30px -18px rgba(58,34,21,.55)}input{width:100%}
button,select{cursor:pointer;font:inherit;padding:7px 14px;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:999px;margin:4px}
button:hover{border-color:var(--acc);color:var(--acc)}output{white-space:nowrap}
</style>
<script src="../style/pyro.js"></script>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
<a href="./#two-palms">← Biped experiments</a><h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p>
<select disabled aria-label="Movement"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option></select>
<button disabled id="play">@@AG:fields:button@@</button><button disabled id="first">@@AG:fields:button-2@@</button><button disabled id="check">@@AG:fields:button-3@@</button><button disabled id="peak">@@AG:fields:button-4@@</button> <output></output>
<canvas width="960" height="490"></canvas>
<input disabled aria-label="Replay time" type="range" min="0" max="700" value="@@AG:initial:range@@">
<p id="reading" aria-live="polite"></p>
<p><b>Try the knee check.</b> At 4.348 seconds, switch between the two left-first runs. Only the planted shoulder offset during the first landing changed. At 3° the left knee still carries 6.4% of body weight. At 4° it briefly carries none. Both runs end on four supports.</p>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<p><a href="third-lift.html">What happens on the third lift? →</a></p>
<script src="two-palms-data.js"></script>
<script src="palm-replay.js"></script>
