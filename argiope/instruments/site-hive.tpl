<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>@@AG:fields:title@@</title>
<style>
*{box-sizing:border-box}body{margin:0 auto;padding:32px 5%;max-width:1160px;background:#f5f2e9;color:#162e34;font:16px/1.5 system-ui}h1{font:normal clamp(32px,5vw,56px)/1.1 Georgia;margin:12px 0}
h2{font-size:19px;margin:0 0 12px}small,footer{color:#456066}button,select{font:inherit;color:inherit;background:#fffdf7;border:1px solid #aeb9af;padding:6px 12px;border-radius:6px;cursor:pointer}
button:hover,button[aria-pressed=true]{background:#154f51;color:white}section{display:grid;grid-template-columns:1fr 1.15fr;gap:22px;margin:24px 0}article{padding:22px;border:1px solid #cccfc3;background:#fffdf7;border-radius:14px;min-width:0}
nav,.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:10px 0}label{margin-right:8px}pre{background:#152e34;color:#ebf4ef;padding:14px;border-radius:9px;font:14px/1.35 Consolas,monospace;white-space:pre-wrap;max-height:350px;overflow:auto}strong{color:#03756a}
table{width:100%;text-align:left;border-collapse:collapse;font-variant-numeric:tabular-nums}th,td{padding:6px;border-bottom:1px solid #e0dfd5}tr[data-i]{cursor:pointer}tr[data-i]:hover,.chosen{background:#e2eee8}td button{font:15px monospace;padding:3px 8px}meter{width:100%;height:18px}td.bad{color:#a73524;font-weight:bold}#choice{font:22px Georgia}footer{font-size:14px} @media(max-width:750px){section{grid-template-columns:1fr}article{padding:14px}body{padding:20px 4%}}
nav{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0}
#answer{background:#fff9e9;padding:12px;border:1px solid #ac8d61;border-radius:8px}
@media(min-width:751px){article:first-child{position:sticky;top:15px;align-self:start}}
body{background:#f6ebd6;color:#482f1d}article{min-width:0}button:hover,button[aria-pressed=true]{background:#704128}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script><body>
<small>LOCAL HIVE &nbsp; / &nbsp; SmolLM2 · 135M &nbsp; / &nbsp; EXPLORATORY REPLAY</small>
<h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@ <b>Reverse</b> to swap the two examples above it. Watch the choice change while B stays the same.</p>
<nav><label>@@AG:fields:label@@ <select id="count"></select></label><label>@@AG:fields:label-2@@ <select id="seq"></select></label><button id="reverse">@@AG:fields:button@@</button><button id="reset">@@AG:fields:button-2@@</button></nav>
<nav><button id="demo">@@AG:fields:button-3@@</button><button id="long">@@AG:fields:button-4@@</button></nav>
<section><article><h2>@@AG:fields:h2@@</h2><small id="meta"></small><pre id="context"></pre>
<div id="answer"><div id="choice" aria-live="polite"></div><p id="free"></p><small>Chance of 1 after restricting the answer to 0 or 1</small><meter id="meter" min="0" max="1"></meter><div id="prob"></div></div>
</article><article><h2 id="score"></h2>
<small>Pick a row to inspect the exact input. Red answers disagree with B.</small>
<table><thead><tr><th>ABC</th><th>B</th><th>Choice</th><th>Odds¹</th><th>Free²</th></tr></thead><tbody id="grid"></tbody></table>
<p id="effect"></p><small>¹ Natural log odds for 1 against 0. Positive favors 1.<br>² Most likely next token with no restriction. ↵ means newline.</small>
</article></section>
<footer>These are recorded predictions. Each prompt count includes the final question. Earlier answers were supplied as correct examples. Reset removes all examples. The menus include only measured histories. The effect of flipping a bit is the average change in log odds over four matched pairs.</footer>
<script>
const data=@@AG:measurements:messages@@;
const el=id=>document.getElementById(id), count=el('count'), seq=el('seq');
let selected=6;
for(let n=1;n<=8;n++)count.add(new Option(n,n));
const fmt=x=>(x>=0?'+':'')+x.toFixed(2), token=t=>t==='\n'?'↵':t;
function set(s){count.value=s.length+1;seq.replaceChildren();for(const k of Object.keys(data).sort())if(k.length===s.length)seq.add(new Option(k||'None',k));seq.value=s;render()}
function render(){
 const d=data[seq.value], i=selected, r=d.raw[i], yes=r.logit>0, p=r.p1/(r.p0+r.p1);
 el('meta').textContent=r.length+' tokens · '+(d.text[i].length-1)+' answered examples';
 el('context').textContent=d.text[i].join('');el('context').scrollTop=el('context').scrollHeight;
 el('choice').textContent='B is '+((i>>1)&1)+'. The reader chose '+Number(yes)+'.';
 el('free').textContent='Free continuation: '+token(r.top)+'  ·  Combined probability of 0 and 1: '+((r.p0+r.p1)*100).toFixed(1)+'%';
 el('meter').value=p;el('prob').textContent=(p*100).toFixed(1)+'%';
 el('score').textContent=d.hit+' of 8 correct with two choices';
 el('grid').replaceChildren();
 d.z.forEach((v,j)=>{const tr=el('grid').insertRow(),bit=(j>>1)&1;tr.dataset.i=j;tr.className=j===i?'chosen':'';
 const b=document.createElement('button');b.textContent=j.toString(2).padStart(3,'0');b.setAttribute('aria-pressed',j===i);tr.insertCell().append(b);
 tr.insertCell().textContent=bit;const choice=tr.insertCell();choice.textContent=Number(v>0);choice.className=(v>0)==bit?'':'bad';
 tr.insertCell().textContent=fmt(v);tr.insertCell().textContent=token(d.raw[j].top);tr.onclick=()=>{selected=j;render()};});
 el('effect').textContent='Flip B from 0 to 1: '+fmt(2*d.b)+'. Flip the irrelevant C: '+fmt(2*d.c)+'.';
}
count.onchange=()=>set('0'.repeat(count.value-1));seq.onchange=render;
el('reverse').onclick=()=>set([...seq.value].reverse().join(''));el('reset').onclick=()=>set('');
el('demo').onclick=()=>{selected=6;set(seq.value==='01'?'10':'01')};
el('long').onclick=()=>{selected=1;set(seq.value==='0111111'?'1111110':'0111111')};
set('01');
</script>
<script src="../style/pin.js" data-pin="#answer"></script>
</body></html>
