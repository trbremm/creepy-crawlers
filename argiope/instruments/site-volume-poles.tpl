<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@@AG:fields:title@@</title>
<link rel="stylesheet" href="../style/pyro.css">
<style>
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.48 Georgia,serif}
main{width:min(1190px,94%);margin:1rem auto 4rem}h1{font-size:clamp(36px,5vw,62px);letter-spacing:-.04em;margin:0;line-height:1.1}header p{font-size:20px;margin:.4rem 0 1.4rem}
.layout{display:grid;grid-template-columns: minmax(0,2.4fr) minmax(300px,1fr);gap:24px;align-items:start}
#stage{position:sticky;top:10px;background:var(--panel);border:1px solid var(--line);border-radius:16px;overflow:hidden}
canvas{width:100%;display:block;cursor:pointer}h2{margin:0 0 .4em;font-size:23px}
p{margin:.5em 0 1em}section{border-top:1px solid var(--line);padding:16px 0}
button,select{font:600 15px system-ui;color:var(--ink);background:var(--panel);border:1px solid var(--dim);padding:9px 13px;border-radius:20px;cursor:pointer;margin:3px 1px}
button:hover,button:focus-visible{outline:2px solid var(--acc)}button:first-child{background:var(--ink);color:var(--bg)}
footer{padding:12px 18px;font:15px/1.6 system-ui}#outcome{font-weight:bold;color:var(--acc)}
#bar{display:flex;height:9px;border-radius:9px;overflow:hidden;background:var(--line);margin:8px 0}
#bar i{transition:width .18s}#bar i:nth-child(1){background:var(--ember)}#bar i:nth-child(2){background:var(--ash)}#bar i:nth-child(3){background:var(--ok)}
small{color:var(--dim)}.row{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
@media(max-width:850px){.layout{display:block}#stage{position:relative;top:0;margin-bottom:12px}header p{font-size:17px}}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head>
<body>
<style id="cc-home-style">.cc-home{display:inline-flex;align-items:center;gap:6px;margin:10px 0 0 12px;padding:5px 12px 5px 10px;border:1px solid #ddd2bf;border-radius:999px;background:#fbf8f1;color:#7a3b1e;font:600 14px/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;text-decoration:none;position:relative;z-index:50}.cc-home:hover{background:#7a3b1e;color:#fbf8f1;border-color:#7a3b1e}.cc-home svg{width:15px;height:15px}@media (prefers-color-scheme:dark){.cc-home{background:#211c16;border-color:#3a3128;color:#d9925f}.cc-home:hover{background:#d9925f;color:#211c16}}</style>
<main><header><h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p></header>
<div class="layout"><div id="stage">
<canvas id="board" aria-label="Select a knot in the web to follow its two readings. The same selection is available in the knot menu."></canvas>
<footer><div class="row"><strong id="prediction"></strong><span id="tick"></span></div>
<div id="bar"><i></i><i></i><i></i></div>
<div class="row"><span id="counts"></span><span id="outcome" aria-live="polite"></span></div></footer>
</div><aside>
<section><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-2@@&rsquo; @@AG:fields:p-3@@</p>
<div><button id="shake">@@AG:fields:button@@</button> <button id="pause">@@AG:fields:button-2@@</button> <button id="settle">@@AG:fields:button-3@@</button></div>
<p>@@AG:fields:p-4@@</p></section>
<section><h2>@@AG:fields:h2-2@@</h2>
<label>@@AG:fields:label@@ <select id="pick"></select></label>
<p>@@AG:fields:p-5@@</p>
<div><button id="one">@@AG:fields:button-4@@</button> <button id="many">@@AG:fields:button-5@@</button></div>
<p>@@AG:fields:p-6@@&rsquo;@@AG:fields:p-7@@</p></section>
<section><h2>@@AG:fields:h2-3@@</h2>
<div><button id="third">@@AG:fields:button-6@@</button> <button id="rewire">@@AG:fields:button-7@@</button></div>
<p>@@AG:fields:p-8@@ &ldquo;@@AG:fields:p-9@@&rdquo; @@AG:fields:p-10@@</p>
<small>Local averaging with fixed signals. No learning. The wire pattern shapes how much each letter matters. Moving the drawing would change nothing.</small></section>
</aside></div></main>
<script src="../style/pyro.js"></script><script src="poles.js"></script>
<script>
'use strict';
const $=id=>document.getElementById(id), canvas=$('board'), ctx=canvas.getContext('2d'), pen=Pyro.kit(ctx);
const colors=['ember','ash','moss'], letters=['A','B','C'];
let seed=29,g=Poles.graph(seed), pins=Poles.sources.slice(0,2), chosen=10;
let readings,positions,ticks,paused=false,counts,path=[],scatterSeed=329,rand=Poles.random(1087);
const W=900,H=476;
function layout(){
  // Drawing only. These coordinates never enter the update or the walk.
  const roll=Poles.random(seed+40), pts=g.map(()=>[roll()*300,roll()*300]);
  for(let n=0;n<450;n++){
    const forces=pts.map(([x,y],i)=>{
      let u=(150-x)*.04,v=(150-y)*.04;
      pts.forEach(([a,b],j)=>{
        if(i===j)return;
        const dx=x-a,dy=y-b,r=Math.max(1,Math.hypot(dx,dy));
        const f=540/(r*r) - (g[i].includes(j)?.085:0);
        u+=dx*f;v+=dy*f;
      });
      return [u,v];
    });
    pts.forEach((p,i)=>forces[i].forEach((v,j)=>p[j]+=Math.max(-5,Math.min(5,v))*.45));
  }
  for(let j=0;j<2;j++){
    const values=pts.map(p=>p[j]),lo=Math.min(...values),hi=Math.max(...values);
    pts.forEach(p=>p[j]=(j?74:36)+363*(p[j]-lo)/(hi-lo));
  }
  return pts;
}
function resetWalk(){
  counts=[0,0,0];path=[];$('outcome').textContent='';
  $('pick').replaceChildren();
  g.forEach((_,i)=>{if(!pins[i])$('pick').add(new Option(i,i));});
  if(pins[chosen])chosen=10;
  $('pick').value=chosen;
  tally();
}
function tally(){
  const total=counts.reduce((s,n)=>s+n,0);
  $('counts').textContent=total?pins.map((_,i)=>letters[i]+'  '+counts[i]+' ('+(100*counts[i]/total).toFixed(1)+'%)').join('   ·   '):'No walks yet';
  document.querySelectorAll('#bar i').forEach((e,i)=>e.style.width=(100*counts[i]/(total||1))+'%');
}
function scatter(){
  readings=Poles.scatter(g,pins,scatterSeed++);ticks=0;paused=false;$('pause').textContent='Pause';draw();
}
function advance(n){
  for(let k=0;k<n;k++){readings=Poles.step(g,readings,pins);ticks++;}
}
function draw(){
  pen.ground(W,H,17);
  pen.label('The wires',28,38,{size:26,bold:true});
  pen.label('The readings',483,38,{size:26,bold:true});
  pen.thread([447,24],[447,452],{a:.35});
  g.forEach((links,i)=>links.forEach(j=>{if(j>i)pen.thread(positions[i],positions[j],{w:1.7,a:.58,seed:i*50+j});}));
  if(path.length>1)pen.line(path.map(i=>positions[i]),{w:4,a:.8,seed:80});
  const chart=([x,y])=>[672+181*x,254-181*y];
  for(let j=-1;j<=1;j++){
    pen.thread(chart([j,-1]),chart([j,1]),{a:.24,sag:0});
    pen.thread(chart([-1,j]),chart([1,j]),{a:.24,sag:0});
  }
  const dots=readings.map(chart);
  for(let i=0;i<pins.length;i++)for(let j=0;j<i;j++)
    pen.thread(dots[i],dots[j],{a:.32,sag:0,w:1.2});
  for(const points of [positions,dots]){
    const order=g.map((_,i)=>i).filter(i=>!pins[i]&&i!==chosen).concat(pins.map((_,i)=>i),chosen);
    for(const i of order){
      const [x,y]=points[i],pin=!!pins[i],selected=i===chosen;
      const r=pin?14:points===positions?8:5;
      pen.ball(x,y,r,{seed:i+3,n:pin?3:7,wash:pin?Pyro.tint(colors[i],.56):undefined});
      if(pin)pen.label(letters[i],x,y+6,{size:19,bold:true,align:'center'});
      if(selected){
        pen.circle(x,y,13,{w:2.4,seed:4});
        pen.label(String(i),x,y-17,{size:18,bold:true,align:'center'});
      }
    }
  }
  const p=Poles.fraction(readings[chosen],pins);
  $('prediction').textContent='Knot '+chosen+'   ·   '+(pins.length===2?
    'Position toward B   '+(100*p).toFixed(1)+'%':'Two dials   '+readings[chosen].map(v=>v.toFixed(3)).join('  /  '));
  $('tick').textContent='Tick '+ticks;
}
function walk(n){
  for(let k=0;k<n;k++){path=Poles.walk(g,chosen,pins,rand);counts[path.at(-1)]++;}
  $('outcome').textContent='Last walk reached '+letters[path.at(-1)]+'   ·   Was it B? '+(path.at(-1)===1?'Yes':'No');
  tally();draw();
}
$('one').onclick=()=>walk(1);$('many').onclick=()=>walk(1000);
$('shake').onclick=scatter;
$('pause').onclick=()=>{paused=!paused;$('pause').textContent=paused?'Resume':'Pause';};
$('settle').onclick=()=>{advance(3000);draw();};
$('third').onclick=()=>{
  pins=Poles.sources.slice(0,pins.length===2?3:2);
  pins.forEach((p,i)=>readings[i]=p);
  $('third').textContent=pins.length===3?'Remove C':'Add C';
  ticks=0;resetWalk();draw();
};
$('rewire').onclick=()=>{g=Poles.graph(++seed);positions=layout();resetWalk();scatter();};
$('pick').onchange=()=>{chosen=+$('pick').value;resetWalk();draw();};
canvas.onclick=e=>{
  const box=canvas.getBoundingClientRect(),x=(e.clientX-box.left)*W/box.width,y=(e.clientY-box.top)*H/box.height;
  let distance=24;
  positions.forEach(([a,b],i)=>{const d=Math.hypot(x-a,y-b);if(!pins[i]&&d<distance){chosen=i;distance=d;}});
  if(distance<24){resetWalk();draw();}
};
positions=layout();resetWalk();
canvas.width=2*W;canvas.height=2*H;ctx.scale(2,2);
scatter();
setInterval(()=>{if(!paused&&ticks<3000){advance(ticks<15?1:ticks<70?3:25);draw();}},85);
</script>
<script src="../style/pin.js" data-pin="#stage"></script></body></html>
