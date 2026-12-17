<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="bench.css">
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body data-lab>
<main id="bench">
<p class="cc-kicker">@@AG:fields:p@@</p>
<h1 class="cc-title">@@AG:fields:h1@@</h1>
<p class="cc-lede">@@AG:fields:p-2@@</p>
<div class="cc-toy">
<div class="cc-stage">
<div id="plate"><canvas id="ring" width="720" height="510" aria-label="The creature follows the investigation around a ring. Below it are the input, world and copied replies."></canvas></div>
<div class="cc-row">
<button class="cc-btn" id="run">@@AG:fields:button@@</button>
<button class="cc-btn" id="step">@@AG:fields:button-2@@</button>
<button class="cc-btn" id="reset">@@AG:fields:button-3@@</button>
<button class="cc-btn" id="replay">@@AG:fields:button-4@@</button>
<span id="count"></span>
</div>
<output id="note" aria-live="polite"></output>
</div>
<aside class="cc-side">
<section>
<h2>@@AG:fields:h2@@</h2>
<select id="world" aria-label="World to investigate"></select>
<p id="hint"></p>
<label>@@AG:fields:label@@ <select id="arm"><option value="child">@@AG:fields:option@@</option><option value="raw">@@AG:fields:option-2@@</option><option value="cut">@@AG:fields:option-3@@</option></select></label>
<details><summary>@@AG:fields:summary@@</summary><div id="compare"></div><p>@@AG:fields:p-3@@</p></details>
</section>
<section>
<h2>@@AG:fields:h2-2@@</h2>
<p id="questions"></p>
<div id="rows"></div>
</section>
<section>
<h2>@@AG:fields:h2-3@@</h2>
<p id="report" aria-live="polite"></p>
<fieldset id="play" disabled>
<div class="cc-row">
<button class="cc-btn" id="zero">@@AG:fields:button-5@@</button>
<button class="cc-btn" id="one">@@AG:fields:button-6@@</button>
<button class="cc-btn" id="clear">@@AG:fields:button-7@@</button>
</div>
<label>@@AG:fields:label-2@@ <select id="target"></select></label>
<label><input id="damage" type="checkbox"> Cut memory writes to zero</label>
<button class="cc-btn" id="again">@@AG:fields:button-8@@</button>
</fieldset>
</section>
<section>
<h2>@@AG:fields:h2-4@@</h2>
<p>@@AG:fields:p-4@@</p>
<label>@@AG:fields:label-3@@ <select id="alarm"><option value="child">@@AG:fields:option-4@@</option><option value="cutEcho">@@AG:fields:option-5@@</option><option value="cutSplit">@@AG:fields:option-6@@</option><option value="error">@@AG:fields:option-7@@</option></select></label>
<label><input id="compact" type="checkbox" checked> Name states by future answers</label>
<button class="cc-btn" id="retry">@@AG:fields:button-9@@</button>
<p>@@AG:fields:p-5@@</p>
</section>
<details class="cc-more-text">
<summary>@@AG:fields:summary-2@@</summary>
<p>@@AG:fields:p-6@@ <b>pick</b>. The first bit chooses the second when high and the third when low. A search builds a rule for spotting different replies. That rule decides when to separate trails. Each distinct future can then get a state in the copy.</p>
<p>@@AG:fields:p-7@@</p>
<pre id="genome"></pre>
<details><summary>@@AG:fields:summary-3@@</summary>
<pre id="anatomy"></pre></details>
<p><a href="../basis/">Play with the original shelf</a></p>
</details>
<a href="./">Return to the observatory</a>
<section id="panels">
<h2>@@AG:fields:h2-5@@</h2>
<p>@@AG:fields:p-8@@</p>
<label>@@AG:fields:label-4@@ <select id="clock"><option>@@AG:fields:option-8@@</option><option>@@AG:fields:option-9@@</option></select></label>
<label>@@AG:fields:label-5@@ <input id="price" type="number" min="0" max="3000" value="@@AG:initial:price@@"></label>
<p>@@AG:fields:p-9@@</p>
<pre id="profit"></pre>
<p>@@AG:fields:p-10@@</p>
</section>
<a href="metabolism.html">Ouroboros II · Can curiosity pay for itself?</a>
<section id="profiles">
<h2>@@AG:fields:h2-6@@</h2>
<p>@@AG:fields:p-11@@</p>
<label>@@AG:fields:label-6@@ <select id="timing"><option>@@AG:fields:option-10@@</option><option selected>@@AG:fields:option-11@@</option></select></label>
<label>@@AG:fields:label-7@@ <select id="penalty"><option>@@AG:fields:option-12@@</option><option selected>@@AG:fields:option-13@@</option><option>@@AG:fields:option-14@@</option></select></label>
<div style="overflow:auto"><table style="font-variant-numeric:tabular-nums">
<thead><tr><th>Profile</th><th>Spent</th><th>Saved</th><th>Misses</th></tr></thead>
<tbody id="sweep"></tbody></table></div>
<p>@@AG:fields:p-12@@</p>
<a href="dial.html">Try the energy dial</a>
</section>
<section id="family">
<h2>@@AG:fields:h2-7@@</h2>
<p>@@AG:fields:p-13@@</p>
<label>@@AG:fields:label-8@@ <select id="family-clock"><option>@@AG:fields:option-15@@</option><option>@@AG:fields:option-16@@</option></select></label>
<label>@@AG:fields:label-9@@ <b id="how-many">9</b><input style="width:100%" id="children" type="range" min="1" max="12" value="@@AG:initial:children@@"></label>
<label><input id="skip-reads" type="checkbox" checked> Skip comparisons once the decision is clear</label>
<progress id="budget" aria-label="Surplus towards a full search" style="width:100%"></progress>
<output id="funds"></output>
<p>@@AG:fields:p-14@@</p>
<h3>@@AG:fields:h3@@</h3>
<label><input type="checkbox" id="exchange" checked> Exchange the first two wires</label>
<label>@@AG:fields:label-10@@ <select id="scope"><option>@@AG:fields:option-17@@</option><option selected>@@AG:fields:option-18@@</option><option>@@AG:fields:option-19@@</option></select></label>
<p id="fee"></p>
<div class="cc-row"><button class="cc-btn" id="invest">@@AG:fields:button-10@@</button><button class="cc-btn" id="rewind-family">@@AG:fields:button-11@@</button></div>
<output id="settled" aria-live="polite"></output>
<details><summary>@@AG:fields:summary-4@@</summary>
<p>@@AG:fields:p-15@@</p>
<p>@@AG:fields:p-16@@</p>
<a href="https://github.com/trbremm/creepy-crawlers/blob/main/ouroboros/ENERGY.md">Follow the receipts</a>
</details></section>
</aside>
</div>

</main>
<script src="../style/pyro.js"></script>
<script type="module" src="view.js"></script>
<script src="../style/pin.js" data-pin="#plate"></script>
<script type="module">
import {predict} from './panel.js'
const clock=document.querySelector('#clock'), price=document.querySelector('#price')
function compare(){
  const pair=['0011','1100']
  const rows=[]
  for(const mode of ['active','passive','fixed','direct','idle']){
    let net=0
    for(const t of pair){
      const r=predict(pair,x=>+t[x],5000,mode,{immediate:clock.selectedIndex===1,ask:Math.max(0,+price.value)})
      net+=r.credit-5000+r.outputs.reduce((sum,g,i)=>sum+(g===+t[i+1]?500:-500),0)
    }
    rows.push(({active:'Search',passive:'Wait for feedback',fixed:'Always ask 0',direct:'Buy job 1 alone',idle:'Rest'})[mode].padEnd(19)+net/2)
  }
  document.querySelector('#profit').textContent=rows.join('\n')
}
clock.onchange=price.oninput=compare
compare()
</script>
<script type="module" src="dial-lab.js"></script>
<script type="module" src="family-lab.js"></script>
</body></html>
