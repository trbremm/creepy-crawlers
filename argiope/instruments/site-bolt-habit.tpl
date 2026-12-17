<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="icon" href="icon.png">
<style>
*{box-sizing:border-box}body{margin:0;background:#f6efdf;color:#352b21;font:16px/1.5 system-ui,sans-serif}
main{width:min(920px,94%);margin:2rem auto}h1,h2{font:normal clamp(2rem,6vw,3.8rem)/1.1 Georgia,serif;margin:16px 0}
h2{font-size:1.55rem}a,summary{color:#754229}summary{cursor:pointer}p{max-width:76ch}
header,.controls,.nav,.facts{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
header{justify-content:space-between;font-size:.88rem}label{flex:1;min-width:145px;font-size:.86rem}
select,button{background:#fffcf6;color:inherit;border:1px solid #bcad94;border-radius:6px;padding:8px;font:inherit;cursor:pointer}
select{display:block;width:100%;margin-top:4px}button:hover,select:hover{border-color:#754229}
section{margin:20px 0;padding:clamp(10px,2vw,22px);background:#fffaf0;border-radius:12px;border:1px solid #deceb2}
#blocks,#columns{display:grid;grid-template-columns:repeat(24,minmax(0,1fr));gap:2px}
#blocks span{font-size:.8rem;text-align:center;padding:5px 0;background:#eee3cf;border-radius:4px}
#blocks .slick{background:#d6e8ed;color:#264859}
#columns button{position:relative;padding:0;border:0;border-radius:3px;height:165px;background:transparent;font-size:12px;min-width:0}
#columns button::before{content:'';position:absolute;inset:auto 4% 24px;height:var(--height);background:var(--color);border-radius:3px 3px 0 0}
#columns button::after{content:'';position:absolute;left:0;right:0;bottom:var(--base);border-top:2px solid #423225}
#columns button[aria-pressed=true]{outline:2px solid #392e21;background:#efe2c7;z-index:1}
#columns button:hover{background:#ebdcc0}
#columns small{position:absolute;bottom:3px;left:0;right:0;font:inherit}
#columns b{position:absolute;top:2px;left:0;right:0}
.key{font-size:.82rem;margin:10px 0 14px}.front{color:#9e4b29}.back{color:#186256}
.nav input{flex:1;min-width:65px;accent-color:#844122}.facts{align-items:flex-start}
.facts div{flex:1;min-width:120px;font-size:.82rem}.facts strong{display:block;font:normal 1.6rem Georgia,serif;margin:4px 0}
#note{min-height:3em}footer{margin-top:1.5em;font-size:.9rem}
@media(max-width:580px){#columns button{font-size:10px}#columns button:nth-child(even):not([aria-pressed=true]) small{display:none}main{margin:1rem auto}.nav{gap:6px}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<main>
<header><a href="./">← BOLT arena</a><span>Recorded simulation · 24 returns</span></header>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p>
<div class="controls">
<label>@@AG:fields:label@@<select id="target"></select></label>
<label>@@AG:fields:label-2@@<select id="seed"><option>@@AG:fields:option@@</option><option>@@AG:fields:option-2@@</option><option>@@AG:fields:option-3@@</option></select></label>
<label>@@AG:fields:label-3@@<select id="floor"><option value="change">@@AG:fields:option-4@@</option><option value="steady">@@AG:fields:option-5@@</option></select></label>
</div>
<section>
<div id="blocks"></div>
<div class="key"><b class="front">■ Original end</b> &nbsp; <b class="back">■ Other end</b> &nbsp; ━ Frozen habit &nbsp; ? Recheck next &nbsp; ↺ First memory</div>
<div id="columns" aria-label="Modeled supply joules for each return"></div>
<div class="nav"><button id="prev" aria-label="Previous visit">@@AG:fields:button@@</button><input id="step" type="range" min="1" max="24" value="@@AG:initial:step@@" aria-label="Visit"><button id="next" aria-label="Next visit">@@AG:fields:button-2@@</button></div>
<div aria-live="polite"><h2 id="heading"></h2><p id="note"></p></div>
<div class="facts">
<div>Supply cost<strong id="cost"></strong></div><div>Heard progress<strong id="progress"></strong></div>
<div>Power changes<strong id="surge"></strong></div><div>Endpoint error<strong id="miss"></strong></div>
</div>
<p id="running"></p></section>
<p><strong>Try visits 11, 12, 19 and 20</strong> on the first route. Then switch to always firm, or try another thumper. A probe costs energy even when it teaches the ball to keep its old habit.</p>
<details><summary>@@AG:fields:summary@@</summary>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<p id="survey"></p></details>
<footer><a href="https://github.com/trbremm/creepy-crawlers/blob/main/sphero/first-habit.mjs">Experiment source</a> · <a href="taps.html">Listen to the thumper</a></footer>
</main>
<script src="habit-runs.js"></script>
<script>
const $=id=>document.getElementById(id);
for(const s of new Set(habitRuns.map(r=>r.source.join(', ')))) $('target').add(new Option(s,s));
const end=e=>e?'Other end':'Original end';
let run;
function load(){
  run=habitRuns.find(r=>r.source.join(', ')===$('target').value&&r.seed===Number($('seed').value)&&r.swap===($('floor').value==='change'));
  $('blocks').innerHTML=run.swap?'<span style="grid-column:span 10">Firm</span><span class="slick" style="grid-column:span 8">Slick</span><span style="grid-column:span 6">Firm</span>':'<span style="grid-column:span 24">Firm</span>';
  $('columns').replaceChildren();
  const scale=110/Math.max(...run.trips.flatMap(v=>[v[1],v[6]]));
  run.trips.forEach(([e,j,,,action,,base],i)=>{
    const b=document.createElement('button');
    b.style.setProperty('--height',j*scale+'px');
    b.style.setProperty('--base',(24+base*scale)+'px');
    b.style.setProperty('--color',e?'#287968':'#c57244');
    b.innerHTML='<b>'+['','?','↺'][action]+'</b><small>'+(i+1)+'</small>';
    b.title='Visit '+(i+1)+' · '+end(e)+' · '+j.toFixed(2)+' J';
    b.setAttribute('aria-label',b.title);
    b.onclick=()=>show(i+1);
    $('columns').append(b);
  });
  $('survey').textContent='The initial map survey cost '+run.survey.toFixed(2)+' J for both policies, outside the return totals. No physical battery data was used.';
  show(Number($('step').value));
}
function show(n){
  $('step').value=n;
  $('prev').disabled=n===1;
  $('next').disabled=n===24;
  Array.from($('columns').children).forEach((b,i)=>b.setAttribute('aria-pressed',String(i===n-1)));
  const [e,j,p,s,a,d,b,other]=run.trips[n-1];
  $('heading').textContent='Visit '+n+' · '+end(e);
  $('note').textContent=n===1?'Start with the trained choice.':n===2?'Try the opposite end to learn its cost.':
    a===1?'Effort was unexpectedly high. Try the other end on the next visit.':
    a===2?'The cost and power changes feel familiar. Restore the first pair of memories.':
    run.trips[n-2][4]===1?'Testing the other end after a surprise. Both costs now inform the next visit.':
    'Follow the remembered preference and update its cost.';
  $('cost').textContent=j.toFixed(2)+' J';
  $('progress').textContent=(100*p).toFixed(1)+' cm';
  $('surge').textContent=s.toFixed(3);
  $('miss').textContent=(100*d).toFixed(1)+' cm';
  const diff=run.trips.slice(0,n).reduce((sum,v)=>sum+v[1]-v[6],0);
  $('running').textContent='Frozen on this trip · '+end(other)+' · '+b.toFixed(2)+' J. Through visit '+n+' the adapting pilot spent '+(Math.abs(diff)<.005?'the same amount as':Math.abs(diff).toFixed(2)+' J '+(diff>0?'more':'less')+' than')+' the frozen pilot.';
}
for(const id of ['target','seed','floor']) $(id).onchange=load;
$('step').oninput=e=>show(Number(e.target.value));
$('prev').onclick=()=>show(Number($('step').value)-1);
$('next').onclick=()=>show(Number($('step').value)+1);
load();
</script></body></html>
