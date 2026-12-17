<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;background:#f6ebd5;color:#422611;font:17px/1.5 system-ui,sans-serif}
main{width:min(1190px,94%);margin:18px auto 55px}
header,.row,footer{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
header{justify-content:space-between;margin-bottom:22px;border-bottom:1px solid #c9ab7c;padding-bottom:18px}
h1,h2{font-family:Georgia,serif;margin:0;line-height:1.1}h1{font-size:clamp(36px,5vw,58px);letter-spacing:-.04em}
h2{font-size:26px;margin-top:8px}p{margin:10px 0 18px}
small,.tag{font:700 12px/1.4 system-ui;letter-spacing:.14em;text-transform:uppercase;color:#824120}
section{display:grid;grid-template-columns: minmax(0,2.25fr) minmax(275px,1fr);gap:30px}
figure{margin:0;position:sticky;top:10px;align-self:start;border-radius:18px;overflow:hidden;background:#efdbb6;border:1px solid #b99869;box-shadow:0 6px 20px #59300c14}
canvas{display:block;width:100%;aspect-ratio:760/540}
footer{padding:12px;background:#fff7e6;border-top:1px solid #c9ab7c}
button,select{font:bold 16px system-ui;color:#582d18;background:#fff9e9;border:1px solid #a87c52;border-radius:22px;padding:9px 16px;cursor:pointer}
button:hover,select:hover{background:#f5d6a1}button:disabled{opacity:.5;cursor:default}
.primary{color:#fff7e6;background:#843912;border-color:#843912}.primary:hover{background:#602608}
label{font:22px Georgia,serif}select{font-size:19px;padding:6px 10px}
#note{min-height:2em}#contact{margin-left:auto}
aside{padding:10px 0}article{border-top:1px solid #c9ab7c;padding-top:16px;margin-top:20px}
a{color:#813911}output{font-variant-numeric:tabular-nums}details{font-size:15px}summary{cursor:pointer;font-weight:bold}
@media(max-width:850px){section{display:block}figure{position:relative;top:0}aside{margin-top:12px}main{margin-top:8px}header{gap:16px}footer{gap:5px;padding:8px}button{padding:8px 11px;font-size:14px}#note{min-height:0}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>

<style>
header{margin-bottom:14px}h1{font-size:clamp(34px,4.6vw,55px)}aside{padding:0}
footer{padding:10px 12px;gap:8px}footer label,aside label{font:600 15px system-ui}
footer select,aside select{font-size:15px;max-width:100%}#note{margin-left:auto;max-width:100%;font-size:14px;min-height:0}
figure{top:6px}aside p{font-size:16px}article{margin-top:14px}
@media(max-width:850px){footer{gap:6px}#note{margin-left:0}figure{top:0}}
</style>
<main><header><div><small>DrFrankenstein &nbsp; / &nbsp; Development lab</small>
<h1>@@AG:fields:h1@@</h1></div>
<div class="row"><label for="seed">@@AG:fields:label@@</label><select id="seed"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option></select></div></header>
<section><figure id="stage">
<canvas width="1520" height="1080" aria-label="Forager in a current, with a magnified view of both organs"></canvas>
<footer><button class="primary" id="play">@@AG:fields:button@@</button><button id="step">@@AG:fields:button-2@@</button>
<button id="restart">@@AG:fields:button-3@@</button><button id="mirror">@@AG:fields:button-4@@</button></footer>
<footer><label for="mode">@@AG:fields:label-2@@</label>
<select id="mode"><option value="normal">@@AG:fields:option-4@@</option><option value="cold">@@AG:fields:option-5@@</option>
<option value="attach">@@AG:fields:option-6@@</option><option value="retain">@@AG:fields:option-7@@</option>
<option value="blind">@@AG:fields:option-8@@</option><option value="flip">@@AG:fields:option-9@@</option></select>
<output id="note" aria-live="polite"></output></footer></figure>
<aside>
<div data-material="Growing nose">Play until the scent arrives. Each new receptor starts fresh.</div><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p@@</p>
<p>@@AG:fields:p-2@@ <b>Play</b>. Watch the new nose take over when its second feeler buds. The two feelers sample different parts of the scent trail and steer the swimmer across the current.</p>
<article><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-3@@ <b>Start empty</b> to give the new nose its default taste, red. Try <b>Keep old memory</b> to connect the feelers directly to the juvenile instead. Changing the choice after maturity takes you back to the growing animal.</p>
<p>@@AG:fields:p-4@@</p>
<label for="supply">@@AG:fields:label-3@@</label>
<select id="supply"><option value="normal">@@AG:fields:option-10@@</option><option value="slow">@@AG:fields:option-11@@</option><option value="fast">@@AG:fields:option-12@@</option></select>
<p>@@AG:fields:p-5@@</p></article>
<details><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@</p>
<a href="lifecycle-lab.html">Let the nose grow old</a> · <a href="organ-lab.html">Try a pulse organ instead</a></details>
</aside></section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script><script src="development-host.js"></script>
<script src="development-lab.js"></script><script src="../style/pin.js" data-pin="#stage"></script>
</body></html>
