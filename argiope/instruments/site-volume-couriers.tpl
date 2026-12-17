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
canvas{display:block;width:100%;aspect-ratio:760/485}
footer{padding:12px;background:#fff7e6;border-top:1px solid #c9ab7c}
button,select{font:bold 16px system-ui;color:#582d18;background:#fff9e9;border:1px solid #a87c52;border-radius:22px;padding:9px 16px;cursor:pointer}
button:hover,select:hover{background:#f5d6a1}button:disabled{opacity:.5;cursor:default}
.primary{color:#fff7e6;background:#843912;border-color:#843912}.primary:hover{background:#602608}
label{font:22px Georgia,serif}select{font-size:19px;padding:6px 10px}
#note{min-height:4.6em}#contact{margin-left:auto}
aside{padding:10px 0}article{border-top:1px solid #c9ab7c;padding-top:16px;margin-top:20px}
a{color:#813911}output{font-variant-numeric:tabular-nums}details{font-size:15px}summary{cursor:pointer;font-weight:bold}
@media(max-width:850px){section{display:block}figure{position:relative;top:0}aside{margin-top:12px}main{margin-top:8px}header{gap:16px}footer{gap:5px;padding:8px}button{padding:8px 11px;font-size:14px}#note{min-height:0}}
</style><link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script>
</head><body>

<style>
canvas{cursor:crosshair;touch-action:none;aspect-ratio:760/480}
#notes{display:grid;grid-template-columns:1fr 1fr;background:#fff7e6}
#notes div{padding:9px 14px;border-top:1px solid #c9ab7c}
#notes div+div{border-left:1px solid #c9ab7c}
#notes output{display:block;font:19px Georgia;margin-top:3px}
#count{margin-left:auto;font-weight:600}
@media(max-width:600px){#count{width:100%}#notes output{font-size:16px}#notes small{letter-spacing:0}}
</style>
<main>
<header><div><small>DrFrankenstein &nbsp; / &nbsp; a moving ear</small><h1>@@AG:fields:h1@@</h1></div>
<button id="reset">@@AG:fields:button@@</button></header>
<section><figure id="stage">
<canvas width="1520" height="960" aria-label="Tap the field to place food ahead of the four-cell swimmer"></canvas>
<div id="notes"><div><small id="e0"></small><output id="m0"></output></div><div><small id="e1"></small><output id="m1"></output></div></div>
<footer><button class="primary" id="play">@@AG:fields:button-2@@</button><button id="step">@@AG:fields:button-3@@</button><button id="new">@@AG:fields:button-4@@</button><output id="count"></output></footer>
</figure>
<aside>
<div data-material="Two muscles">Step through the trail. Each muscle carries a trace of its own speed.</div>
<small>One meal at a time</small><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p@@</p>
<p>@@AG:fields:p-2@@</p>
<p>@@AG:fields:p-3@@</p>
<article><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-4@@</p>
<p><b>Motion</b> keeps a push going. <b>Scent</b> pushes in the positive direction if the smell grew stronger or stayed level. <b>Match</b> checks if those signs agree. A minus in front reverses the instruction.</p>
<p>@@AG:fields:p-5@@</p></article>
<details><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-6@@ <a href="colonies.html">dividing ear</a>. Only the writers’ local choices evolved on meals. The swimmer here uses the first of three lineages.</p></details>
</aside></section></main>
<script src="../style/pyro.js"></script>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script>
'use strict';
const {cos,sin,PI}=Math;
function assert(ok){if(!ok)throw Error('invalid food field')}
function random(seed) {
  let s=seed;
  return () => ((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);
}
const each=(n,f)=>Array.from({length:n},(_,i)=>f(i));
function worlds(seed,n,paired=false) {
  const r=random(seed), out=[];
  for(let i=0;i<n;i++) {
    // At least 4.5 units per food item, so 12 entries cover 80 ticks.
    const w=each(12,()=>{const a=2*PI*r(), d=4.5+3*r();return [d*cos(a),d*sin(a)]});
    assert(w.flat().every(Number.isFinite));
    out.push(w);
    if(paired) out.push(w.map(([x,y])=>[x,-y]));
  }
  return out;
}
const frames=48,stock=12;
function writer(g,dx,dy,motion,energy){
  if(energy<=0)return 0;
  const bin=v=>v<-.035?0:v>.035?2:1;
  return g[bin(dx)+3*bin(dy)+9*Number(motion>=0)+18*Number(energy<=stock/2)];
}
function animal(world){
  return {x:0,y:0,v:[0,0],target:world[0].slice(),world,food:0,
    energy:[stock,stock],last:[0,0],t:0};
}
function step(s,genes,opt={},record=null){
  const {x,y,v,target,t}=s;
  function scent(a,b){
    const dx=target[0]-x-a,dy=target[1]-y-b;
    return 1/(1+.045*(dx*dx+dy*dy));
  }
  const input=[],packets=[],action=[0,0];
  for(let w=0;w<2;w++){
    const a=w===0?.25:0,b=w===1?.25:0,c=scent(a,b);
    input.push(2*Number(v[w]>=0)+Number(c>=s.last[w]));
    s.last[w]=c;
    const dx=scent(a+.55,b)-scent(a-.55,b),dy=scent(a,b+.55)-scent(a,b-.55);
    let p=opt.replay?opt.replay[t][w]:writer(genes[w],dx,dy,v[w],s.energy[w]);
    if(opt.regular){
      if(p)s.pending[w]=p;
      p=t%4===0?s.pending[w]:0;
    }
    if(p){
      if(--s.energy[w]<0)throw Error('overdraft');
      const address=opt.route?.[w]??Math.floor((p-1)/6);
      const code=opt.code?.[w]??((p-1)%6);
      p=1+6*address+code;
    }
    packets.push(p);
  }
  for(const p of packets)if(p&&!opt.block){
    const dst=Math.floor((p-1)/6),k=(p-1)%6;
    action[dst]+=opt.constant?opt.constant[k]:opt.direct?read(k,input[dst]):table[k][input[dst]];
  }
  const recoil=opt.material?.bank(s,v.map(x=>x/1.6));
  for(let j=0;j<2;j++)v[j]=.69*v[j]+.49*Math.sign(action[j])-.1*(recoil?.[j]??0);
  s.x+=v[0];s.y+=v[1];s.t++;
  const ate=Math.hypot(target[0]-s.x,target[1]-s.y)<.92;
  if(ate){
    const [dx,dy]=s.world[++s.food];
    s.target=[s.x+dx,s.y+dy];
  }
  if(record)record.push({t,x,y,target,input,packets,action,v:v.slice(),energy:s.energy.slice(),ate});
  return packets;
}
function scenes(seed,n){
  // The maximum stride is below 1.59, so 48 placements suffice.
  const base=worlds(seed,n*4);
  return Array.from({length:n},(_,i)=>base.slice(4*i,4*i+4).flat());
}
const table=@@AG:measurements:table@@,genes=@@AG:measurements:genes@@;
const el=id=>document.getElementById(id),canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
ctx.scale(2,2);
const pen=Pyro.kit(ctx),courses=scenes(810081,192),colors=['plum','moss'];
let index=0,s,playing=false,history=[],scale,cx,cy;
function draw(){
  const last=history.at(-1),packets=last?.packets||[0,0];
  const [fx,fy]=s.target;
  cx=(s.x+fx)/2;cy=(s.y+fy)/2;
  scale=Math.min(32,560/(1+Math.abs(fx-s.x)),305/(1+Math.abs(fy-s.y)));
  const xy=(x,y)=>[380+scale*(x-cx),240+scale*(y-cy)];
  pen.ground(760,480,81);
  const [x,y]=xy(s.x,s.y),[u,v]=xy(fx,fy);
  for(let i=1;i<history.length;i++){
    const a=history[i-1],b=history[i];
    pen.thread(xy(a.x,a.y),xy(b.x,b.y),{w:2,a:.42,seed:i});
  }
  if(last)pen.thread(xy(last.x,last.y),[x,y],{w:2});
  pen.smudge(u,v,35,35,{tint:'ember',a:.48});
  pen.ball(u,v,15,{wash:Pyro.tint('ember',.88)});
  pen.circle(u,v,20,{w:1.6});
  const ends=[[x+38,y],[x,y+38]];
  for(let i=0;i<2;i++){
    const p=packets[i],a=i?x:x-38,b=i?y-38:y;
    pen.leg([[a,b],[x,y],ends[i]],4);
    pen.ball(a,b,13,{wash:Pyro.tint(colors[i],.8)});
    pen.label('AB'[i],a,b+6,{size:17,bold:true,align:'center'});
    const [mx,my]=ends[i];
    pen.ball(mx,my,10,{wash:Pyro.tint('ash',.9)});
    const sign=Math.sign(last?.action[i]||0);
    if(sign)pen.arrow(mx,my,mx+(i?0:sign*33),my+(i?sign*33:0),{w:2});
    const k=(p-1)%6,d=Math.floor((p-1)/6);
    if(p)pen.thread([a,b],ends[d],{w:3.3,sag:i?-18:18,a:.9});
    el('e'+i).textContent='Writer '+'AB'[i]+' · '+s.energy[i]+' left';
    const reply=p&&table[k][last.input[d]]>0?' +':' −';
    el('m'+i).textContent=p?['Motion','−Motion','Scent','−Scent','Match','−Match'][k]+reply+' → '+['across','down'][d]:s.energy[i]?'Quiet':'Empty';
  }
  pen.ball(x,y,16,{wash:Pyro.tint('ochre',.6)});
  pen.label('Trail '+(index+1),22,36,{size:23,bold:true});
  pen.label(last?.ate?'Meal!':'Tap to move food',738,36,{align:'right',size:21});
  el('count').value='Beat '+s.t+' / '+frames+'  ·  Meals '+s.food;
  el('play').textContent=playing?'Pause':s.t===frames?'Again':'Swim';
  el('step').disabled=s.t===frames;
}
function reset(){s=animal(courses[index]);history=[];playing=false;draw()}
function advance(){if(s.t<frames)step(s,genes,{material:globalThis.HyperBench},history);if(s.t>=frames)playing=false;draw()}
canvas.onpointerdown=e=>{
  if(s.t===frames)reset();
  const r=canvas.getBoundingClientRect();
  s.target=[cx+((e.clientX-r.left)*760/r.width-380)/scale,cy+((e.clientY-r.top)*480/r.height-240)/scale];
  draw();
};
el('step').onclick=()=>{playing=false;advance()};
el('play').onclick=()=>{if(s.t===frames)reset();playing=!playing;draw()};
el('new').onclick=()=>{index=(index+1)%courses.length;reset()};
el('reset').onclick=reset;
reset();setInterval(()=>{if(playing)advance()},360);
</script>
<script src="../style/pin.js" data-pin="#stage"></script></body></html>
