<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;background:#f8efdf;color:#43270f;font:16px/1.5 system-ui}
main{width:min(1190px,94%);margin:18px auto 80px}h1,h2{font: bold 2em/1.1 Georgia;margin:.4em 0}
h1{font-size:clamp(34px,5vw,58px);letter-spacing:-.04em}h2{font-size:1.55em}
section{display:grid;grid-template-columns:1.6fr 1fr;gap:3%;align-items:start}
figure{margin:0;position:sticky;top:10px;background:#fffaef;border:1px solid #c9ab7c;border-radius:16px;overflow:hidden}
canvas{display:block;width:100%}footer,details{padding:12px;border-top:1px solid #cfb78e}
small,a,summary{color:#804622;font-weight:650}summary{cursor:pointer}button,input,select{font:inherit;color:inherit;background:#fff9ed;border:1px solid #b69263;border-radius:8px;padding:8px;max-width:100%}
input{width:100%;margin:4px 0 12px}button{cursor:pointer;font-weight:600;margin:3px 4px 3px 0}
button:hover{background:#f6d5aa}button.main{background:#843912;color:white;padding:9px 18px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}aside{min-width:0}p{margin:.65em 0 1em}
#out{background:#eee0c7;padding:12px;border-radius:8px}#status{font-size:14px}label{display:block}
@media(max-width:820px){section{display:block}figure{position:relative;top:0;margin-bottom:16px}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>

<main><small>CRAWLER NOTEBOOK　/　140</small><h1>@@AG:fields:h1@@</h1>
<section><figure id="stage"><canvas width="820" height="510"></canvas>
<footer><button id="again">@@AG:fields:button@@</button><button id="next">@@AG:fields:button-2@@</button> <span id="clock"></span>
<div id="stats"></div></footer></figure>
<aside>
<div data-material="Scent patches">Replay a chase. Four samples per scent bend before the two gradients are read. The 32-world tally uses the original sensors.</div>
<div id="toy"><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p@@</p>
<label>@@AG:fields:label@@<input id="a" list="words" maxlength="160" value="It pursues food but flees predators"></label>
<label>@@AG:fields:label-2@@<input id="b" list="words" maxlength="160" value="Widely spaced nerves with faint signals"></label>
<datalist id="words"></datalist>
<button id="grow" class="main">@@AG:fields:button-3@@</button><button id="flip">@@AG:fields:button-4@@</button><button id="both">@@AG:fields:button-5@@</button>
<p id="status" role="status"></p></div>
<div id="lab" hidden><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-2@@</p>
<label>@@AG:fields:label-3@@ <select id="team"></select></label>
<label>@@AG:fields:label-4@@ <select id="source"></select></label>
<button id="change">@@AG:fields:button-6@@</button><button id="bypass">@@AG:fields:button-7@@</button>
<p id="wire"></p><button id="review">@@AG:fields:button-8@@</button>
<p id="answers"></p></div>
<div id="out"></div>
<h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-3@@</p>
<div id="edits"></div><p id="lesson"></p>
<details><summary>@@AG:fields:summary@@</summary>
<a id="download" hidden download>Save the grown controller as Python</a>
<pre id="genes"></pre></details>
<details><summary>@@AG:fields:summary-2@@</summary><p id="how"></p>
<p>@@AG:fields:p-4@@</p>
<p>@@AG:fields:p-5@@</p></details>
<p><a id="switch" href="?lab">Open the message lab →</a></p>
</aside></section></main>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script src="../style/pyro.js"></script><script src="reread-engine.js"></script>
<script>
const $=id=>document.getElementById(id), E=labEngine, lab=location.search.includes('lab'),live=location.host==='127.0.0.1:8140'
const names=['Food','Hunter','Stride','Copy distance','Reach','Gain'], worlds=E.scenes(140073,16,true)
const ctx=document.querySelector('canvas').getContext('2d'),P=Pyro.kit(ctx)
let bits,net,stages,m,trace,world=0,start,frame,source,shift=0,bypass=false,request=0
function compile(b){
 if(b.length!==6||b.some(v=>v!==0&&v!==1))throw Error('Expected six binary fields')
 return E.compile([[0,b[0]*2],[1,b[1]*2]],b.slice(2).map(x=>.2+.6*x))
}
function run(b){
 bits=b;const g=compile(b);stages=[1];net=E.develop(g[0].net,{stage:k=>stages.push(k)});m=E.moves(g)
 if(!lab)$('switch').href='?lab&growth='+parseInt(b.slice(2).join(''),2)
 const stats=worlds.map(w=>E.run(m,w))
 $('stats').textContent=net.links+' food links · '+stats.reduce((s,t)=>s+t.n,0)+' meals · '+stats.reduce((s,t)=>s+t.alive,0)+' survivors in 32 chases'
 $('out').textContent='Accepted '+bits.join('')+' · '+bits.slice(0,2).map((v,i)=>(v?'avoid ':'approach ')+['food','hunters'][i]).join(', ')+'. '+net.events.length+' copy events.'
 $('genes').textContent=JSON.stringify(g,null,2)
 $('download').hidden=!live
 $('download').href='/crawler-'+bits.join('')+'.py'
 $('edits').replaceChildren()
 bits.forEach((v,i)=>{let btn=document.createElement('button');btn.textContent=names[i]+' '+v
 btn.onclick=()=>{let next=bits.slice();next[i]^=1;run(next)};$('edits').append(btn)})
 const target=E.moves(compile(source))
 const diff=(a,b)=>a.filter(([x,y],i)=>Math.hypot(x-b[i][0],y-b[i][1])>1e-8).length
 const miss=diff(m,target), fixes=bits.flatMap((v,i)=>{let b=bits.slice();b[i]^=1;return diff(E.moves(compile(b)),target)?[]:[names[i]]})
 $('lesson').textContent=miss?miss+'/81 actions differ from the source. One-bit reversals restoring its actions: '+(fixes.join(', ')||'none')+'.':bits.join('')===source.join('')?'All 81 actions match the source design. The checker cannot judge your English.':'Every action matches, yet the genes differ. Try changing stride in both.'
 replay()
}
function replay(){
 trace=[];E.run(m,worlds[world],false,'live',trace,.012,globalThis.HyperBench);start=performance.now();cancelAnimationFrame(frame);frame=requestAnimationFrame(draw)
}
function draw(t){
 const step=Math.floor((t-start)/88),k=Math.min(stages.length-1,step),u=Math.max(0,step-stages.length),n=Math.min(trace.length,u)
 P.ground(820,510);P.seg(328,22,328,486,{a:.25});P.label('Food tissue',22,35,{size:21});P.label('The chase',350,35,{size:21})
 const pts=net.nodes.map(({p:[x,y,z]})=>[x-.48*z,y+.33*z])
 function project(points,cx,cy,width,height){
 const bounds=[0,1].map(i=>[Math.min(...points.map(p=>p[i])),Math.max(...points.map(p=>p[i]))])
 const s=Math.min(...bounds.map(([a,b],i)=>(i?height:width)/Math.max(1,b-a)))
 return ([x,y])=>[cx+s*(x-(bounds[0][0]+bounds[0][1])/2),cy+s*(y-(bounds[1][0]+bounds[1][1])/2)]
 }
 const organ=project(pts,163,250,265,350)
 for(let i=0;i<stages[k];i++)for(const a of net.nodes[i].inputs)if(a.from<stages[k])P.thread(organ(pts[i]),organ(pts[a.from]),{a:.19,seed:i})
 for(let i=0;i<stages[k];i++)P.ball(...organ(pts[i]),i===stages[k]-1?8:5,{seed:i})
 P.label(stages[k]+' of 32 cells',22,480,{size:18})
 const w=worlds[world],r=trace[n-1]||{x:0,y:0,px:w.px,py:w.py}
 let foods=[w.w[0]];for(let e of trace)if(e.ate){let [x,y]=w.w[foods.length];foods.push([x+e.x,y+e.y])}
 const map=project([[0,0],[w.px,w.py],...foods,...trace.flatMap(e=>[[e.x,e.y],[e.px,e.py]])],575,252,385,340)
 const path=trace.slice(0,n),[x,y]=map([r.x,r.y]),[h,j]=map([r.px,r.py]),[f,g]=map(foods[path.filter(e=>e.ate).length])
 if(n>1){P.line(path.map(e=>map([e.x,e.y])),{w:2,a:.65});P.line(path.map(e=>map([e.px,e.py])),{w:1,a:.36})}
 P.circle(f,g,10);P.circle(f,g,6);P.stipple(f,g,5)
 for(let i=0;i<12;i++){let a=i*Math.PI/6;P.seg(h,j,h+16*Math.cos(a),j+16*Math.sin(a))}
 P.ball(h,j,9);P.stipple(h,j,9)
 ctx.save();ctx.translate(x,y);ctx.rotate(Math.atan2(r.v||0,r.u||0))
 for(let i=-1;i<=1;i++)for(let d of [-1,1])P.leg([[i*7,0],[i*9,d*10],[i*12+3*Math.sin(n+i),d*15]],1.6)
 for(let i=-1;i<=1;i++)P.ball(i*8,0,6);for(let d of [-1,1])P.seg(11,0,21,7*d)
 ctx.restore()
 P.label(r.dead?'Caught':n===trace.length?'Survived':n?'In pursuit':'Growing',350,480,{size:18})
 $('clock').textContent='World '+(world+1)+' · tick '+n
 if(n<trace.length)frame=requestAnimationFrame(draw)
}

$('again').onclick=replay;$('next').onclick=()=>{world=(world+1)%32;replay()}
function fromId(id){return Array.from(id.toString(2).padStart(6,'0'),Number)}
function send(){
 $('answers').textContent=''
 const a=Number($('source').value),pair=shelf.teams[$('team').value],symbol=pair.sent[a],b=bypass?a:pair.decoded[symbol]
 $('wire').textContent='Source '+a+(bypass?' → direct':' → symbol '+symbol+' → reader '+b)+(shift?' · stride flipped on both':'')
 $('bypass').textContent=bypass?'Use pair':'Bypass pair'
 source=fromId(a^shift);run(fromId(b^shift))
}
async function translate(){
 const token=++request,parts=[$('a').value.trim(),$('b').value.trim()]
 try{
 if(parts.some(t=>!t))throw Error('Both sentences are needed. The last child remains on screen.')
 let rows=parts.map(t=>shelf.rows[t])
 if(rows.some(r=>!r)){
 if(!live)throw Error('Choose phrases from the lists here. For free wording run serve.py with the dish Python on port 8140.')
 $('status').textContent='Reading both sentences locally…'
 const res=await fetch('/read',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(parts)})
 if(!res.ok)throw Error('Reader rejected this input. Try two shorter sentences.')
 rows=await res.json()
 }
 if(token!==request)return
 const scores=shelf.bias.map((b,i)=>b+rows[0][0][i]+rows[1][1][i])
 $('status').textContent='Ridge scores in field order · '+scores.map(v=>v.toFixed(2)).join('  ')+'. Positive gives 1. '+(live?'Free wording enabled.':'Use the phrase lists offline.')
 source=scores.map(v=>Number(v>0));run(source.slice())
 }catch(e){$('status').textContent=e.message}
}
$('lab').hidden=!lab;$('toy').hidden=lab
if(lab){
 $('switch').href='reread.html';$('switch').textContent='Return to the prose writer'
 $('how').textContent='These are frozen sender and reader outputs for all 16 inputs. Their roles and four-bit channel were supplied. Now learned from current actions, future from current and edited actions, direct from design IDs. Manual edits change the child only.'
 for(let key in shelf.teams)if(!key.startsWith('single'))$('team').add(new Option(key,key))
 for(let i=0;i<16;i++)$('source').add(new Option(i+' · '+fromId(i).slice(2).join(''),i))
 $('source').value=new URLSearchParams(location.search).get('growth')||'4'
 if(!$('source').value)$('source').value='4'
 $('team').onchange=$('source').onchange=send
 $('review').onclick=()=>{
   const a=Number($('source').value),key=$('team').value,pair=shelf.teams[key]
   if(bypass||!shelf.questions[key]){$('answers').textContent='The direct channel already preserves every design.';return}
   let group=pair.sent.flatMap((s,i)=>s===pair.sent[a]?[i]:[]),notes=['Possible designs '+group.join(', ')]
   while(group.length>1){
     let node=shelf.questions[key].find(t=>t.inputs.includes(group[0]))
     while(node.inputs.length>group.length)node=node.children.find(t=>t.inputs.includes(group[0]))
     const [mask,q]=node.ask.split('/').map(Number)
     const observe=id=>E.moves(compile(fromId(id^mask)))[q], [x,y]=observe(a)
     group=group.filter(i=>{const [u,v]=observe(i);return Math.hypot(x-u,y-v)<=1e-8})
     notes.push((mask?'Flip '+names[5-Math.log2(mask)]+' on a copy, then read':'Read')+' cue '+q+' → ('+x.toFixed(3)+', '+y.toFixed(3)+') leaves '+group.join(', '))
   }
   $('answers').textContent=notes.join('. ')+'. External checker restored the source before applying any stride edit. The Buds stay frozen.'
   run(fromId(group[0]^shift))
 }
 $('change').onclick=()=>{shift^=8;send()};$('bypass').onclick=()=>{bypass=!bypass;send()};send()
}else{
 $('how').textContent='Frozen SmolLM2 block 12 supplies each sentence vector relative to Wait. One linear writer adds the two projected vectors and a bias. The source is its initial guess. The lab carries over only the four growth bits and fixes both senses at approach.'
 for(const t in shelf.rows)$('words').append(new Option(t,t))
 $('grow').onclick=translate;$('flip').onclick=()=>{[$('a').value,$('b').value]=[$('b').value,$('a').value];translate()}
 $('both').onclick=()=>{$('a').value='It seeks both food and hunters';$('b').value='An expansive body with weak firing';translate()};translate()
}
</script><script src="../style/pin.js" data-pin="#stage"></script></body></html>
