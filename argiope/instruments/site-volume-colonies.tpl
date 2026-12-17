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
canvas{touch-action:none;cursor:grab;aspect-ratio:760/540}
@media(min-width:851px){canvas{max-height:calc(100vh - 360px);object-fit:contain}}
canvas:active{cursor:grabbing}
#signals{display:grid;grid-template-columns:repeat(12,1fr);background:#fff7e6;padding:8px 10px 11px;gap:3px}
#signals span{text-align:center;border-radius:4px;padding:3px 0;font:700 21px Georgia;color:#563316;background:#f0e2c9}
#signals span.lit{background:#d9b677}
#signals span.go{outline:2px solid #944524}
input{width:100%;accent-color:#873f18}
aside button{min-width:76px}
#answer{margin-left:auto;font-weight:700}
#translated{display:block;padding:6px 12px;font:700 18px Georgia;text-align:center}
.row input{width:18px;height:18px;vertical-align:middle}
.row label{font-size:18px}
#code{display:block;margin:10px 0;font:16px monospace}
@media(max-width:500px){#answer{width:100%;text-align:center}}
</style>
<main>
<header><div><small>DrFrankenstein &nbsp; / &nbsp; growth in three dimensions</small><h1>@@AG:fields:h1@@</h1></div>
<button id="grow">@@AG:fields:button@@</button></header>
<section>
<figure id="stage">
<canvas width="1520" height="1080" aria-label="Drag to turn the growing neural populations"></canvas>
<div id="signals" aria-label="Activity at the original cell, starting at tick zero"></div>
<output id="translated" aria-live="polite">No messenger</output>
<footer><button id="send" class="primary">@@AG:fields:button-2@@</button><button id="play">@@AG:fields:button-3@@</button><button id="step">@@AG:fields:button-4@@</button><output id="answer"></output></footer>
</figure>
<aside>
<div data-material="Dividing ear">Send both again. The same 32 sites carry their bends into the next burst.</div>
<small>Two flashes at once</small>
<h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p@@</p>
<div class="row"><button id="a">@@AG:fields:button-5@@</button><button id="b">@@AG:fields:button-6@@</button><button id="reset">@@AG:fields:button-7@@</button></div>
<article id="splice"><h2>@@AG:fields:h2-2@@</h2>
<p>@@AG:fields:p-2@@</p>
<div class="row"><label><input id="late" type="checkbox" checked>Tick 11</label>
<label><input id="early" type="checkbox">Tick 10</label>
<label><input id="invert" type="checkbox">Flip</label></div>
<output id="code"></output>
<button id="express" class="primary">@@AG:fields:button-8@@</button>
<p>@@AG:fields:p-3@@ <b>Send both</b> to flash again without a message.</p></article>
<article><label for="height">@@AG:fields:label@@ &nbsp; <output id="heightVal"></output></label>
<input id="height" type="range" min="-3" max="3" step=".05" value="@@AG:initial:height@@">
<p>@@AG:fields:p-4@@</p></article>
<article><label for="reach">@@AG:fields:label-2@@ &nbsp; <output id="reachVal"></output></label>
<input id="reach" type="range" min="1.65" max="3.35" step=".05" value="@@AG:initial:reach@@">
<p>@@AG:fields:p-5@@</p></article>
<details><summary>@@AG:fields:summary@@</summary><p>@@AG:fields:p-6@@</p>
<p>@@AG:fields:p-7@@</p>
<p><a href="genome.html">Try the folded pulse clock</a></p></details>
</aside></section></main>
<script src="../style/pyro.js"></script>
<script src="../style/hyper-slice.js"></script><script src="../style/hyper-bench.js"></script>
<script>
'use strict';
const {sin,cos,PI,abs,max,min,tanh,hypot}=Math;
const N=32,T=12,threshold=.08;
const fields=[[2.9,.35,1.15],[-2.65,-.75,-1.3]];
const add=(a,b)=>a.map((x,i)=>x+b[i]);
const vector=(r,a,b)=>[r*cos(a)*cos(b),r*sin(a)*cos(b),r*sin(b)];
const distance=(a,b)=>hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]);
function link(g,a,b){
  const d=distance(a.p,b.p),delta=a.phase-b.phase;
  if(d>g.reach*(.8+.28*cos(delta+g.match)))return;
  b.inputs.push({from:a.id,weight:cos(a.phase+b.phase+g.polarity),
    delay:1+Math.floor(1.499*(1+sin(delta+g.lag)))});
}
function cell(id,p,phase){
  return {id,p,phase,age:0,children:0,inputs:[]};
}
// Copy every cell and its developmental state. Remap local endpoints.
// An external neighbour is not part of the reproductive unit.
function duplicate(parent,shift,first){
  const ids=new Map(parent.cells.map((c,i)=>[c.id,first+i]));
  return parent.cells.map(c=>({...c,id:ids.get(c.id),p:add(c.p,shift),
    inputs:c.inputs.filter(e=>ids.has(e.from)).map(e=>({...e,from:ids.get(e.from)}))}));
}
function develop(g,opt={}){
  const b=g.bud,d=g.copy;
  const cells=[cell(0,[0,0,0],b.phase)];
  const groups=[{cells:[cells[0]],fuel:N-1,mark:0,axis:d.yaw,elevation:d.pitch}];
  const events=[];
  function install(newborn){
    for(const c of newborn)for(const o of cells){
      link(g.dock,c,o);link(g.dock,o,c);
    }
    cells.push(...newborn);
    if(opt.stage)opt.stage(cells.length);
  }
  // Each living population gets one developmental turn per round.
  for(let round=1;groups.some(q=>q.fuel);round++){
    for(const q of groups.slice()){
      if(!q.fuel) continue;
      const n=q.cells.length;
      for(const c of q.cells)c.age++;
      if(!opt.noCopy && n>=Math.floor(d.mature) && q.fuel>=n+4){
        const shift=vector(d.distance,q.axis,q.elevation);
        const newborn=duplicate(q,shift,cells.length);
        const fuel=Math.floor((q.fuel-n)/2);
        q.fuel-=n+fuel;
        if(opt.audit)opt.audit(q.cells,newborn,shift);
        const daughter={cells:newborn,fuel,mark:q.mark+(opt.unmarked?0:d.mark),
          axis:q.axis+d.next+d.mark,elevation:q.elevation+d.tilt};
        events.push({round,source:groups.indexOf(q),daughter:groups.length,
          original:q.cells.map(c=>c.id),copy:newborn.map(c=>c.id),shift,
          internal:newborn.reduce((s,c)=>s+c.inputs.length,0)});
        q.axis+=d.next;q.elevation-=d.tilt;
        install(newborn);groups.push(daughter);
        continue;
      }
      // A local race for the next growth token. Congested buds lose priority.
      let root=null,best=-Infinity;
      for(const c of q.cells){
        const bid=cos(c.phase+b.priority+q.mark)-.38*c.children+.015*c.age;
        if(bid>best){best=bid;root=c}
      }
      const yaw=b.yaw+b.turn*n+q.mark+root.phase;
      const pitch=1.35*sin(b.pitch+b.twist*n+q.mark+root.children);
      const child=cell(cells.length,add(root.p,vector(b.stride,yaw,pitch)),
        root.phase+b.step+b.branch*root.children+q.mark);
      root.children++;q.fuel--;
      install([child]);q.cells.push(child);
    }
  }
  if(cells.length!==N)throw Error('Growth budget did not balance');
  const owners=[],marks=[];
  groups.forEach((q,i)=>q.cells.forEach(c=>{owners[c.id]=i;marks[c.id]=q.mark}));
  const nodes=cells.map(c=>{
    const f=g.fire, tune=cos(c.phase+marks[c.id]+f.tune);
    return {...c,sense:f.sense*tune,hold:f.hold*sin(c.phase+marks[c.id]),
      gain:f.gain/max(1,c.inputs.length)};
  });
  return {nodes,owners,events,groups:groups.map(q=>({ids:q.cells.map(c=>c.id),mark:q.mark})),
    links:nodes.reduce((s,c)=>s+c.inputs.length,0)};
}
const words=[[-1,-1],[-1,1],[1,-1],[1,1]];
function signal(net,word,scene,cut={}){
  const history=new Float64Array(T*N);
  const points=scene.points;
  for(const c of net.nodes){
    const p=c.p;
    let v=0;
    for(let i=0;i<2;i++){
      const r=distance(p,points[i]);
      v+=word[i]*scene.amp[i]*max(0,1-r/1.65);
    }
    history[c.id]=tanh(c.sense*v);
  }
  const out=[history[0]];
  for(let t=1;t<T;t++){
    const bend=cut.material?.sites(net,history.subarray((t-1)*N,t*N),
      ()=>net.nodes.slice().sort((a,b)=>a.id-b.id).map(({p:[x,y,z]})=>({x,y,z})));
    for(const c of net.nodes){
      let sum=0;
      for(const e of c.inputs){
        const k=t-(cut.sync?1:e.delay);
        if(k<0)continue;
        const source=net.owners[e.from],external=source!==net.owners[c.id];
        if(external && (cut.cross||cut.out===source))continue;
        const tape=external && source===cut.replace ? cut.tape : history;
        sum+=tape[k*N+e.from]*e.weight;
      }
      let drive=c.hold*history[(t-1)*N+c.id]+c.gain*sum;
      // Optional second flash, with the same receptive field as at birth.
      const pulse=scene.pulse;
      if(pulse && pulse.tick===t)
        drive+=c.sense*pulse.value*max(0,1-distance(c.p,pulse.point)/1.65);
      history[t*N+c.id]=tanh(drive+.1*(bend?.[c.id]??0));
    }
    out.push(history[t*N]);
  }
  if(cut.record)cut.record.history=history;
  return out;
}
const quantize=x=>x>threshold?1:x< -threshold?-1:0;

const SUM=32,DIFF=33,PRODUCT=34,NEG=35,EMIT=36;
const names={32:'mean',33:'difference',34:'multiply',35:'negate',36:'emit'};
const patterns={sign:'10001',relation:'11101',other:'01011'};
const symbol=x=>x<32?(x&16?'-':'+')+'t'+(x&15):names[x];
function splice(locus,mask){
  if(!/^[01]+$/.test(mask)||mask.length!==locus.length)throw Error('invalid mask');
  return locus.filter((_,i)=>mask[i]==='1');
}
function translate(code){
  const taps=[];
  let fold=null,negative=false;
  for(const op of code.slice(0,-1)){
    if(!Number.isInteger(op)||op<0||negative)throw Error('invalid instruction');
    if(op<32 && (op&15)<T && taps.length<2 && !fold)
      taps.push({at:op&15,sign:op&16?-1:1});
    else if([SUM,DIFF,PRODUCT].includes(op)&&taps.length===2&&!fold)fold=op;
    else if(op===NEG)negative=true;
    else throw Error('bad splice');
  }
  if(code.at(-1)!==EMIT || taps.length!==(fold?2:1))throw Error('incomplete transcript');
  return {taps,fold,negative};
}
function execute(program,samples){
  if(program.taps.some((_,i)=>samples[i]===undefined))return 0;
  let [x,y]=samples;
  if(program.fold===SUM)x=(x+y)/2;
  if(program.fold===DIFF)x=(x-y)/2;
  if(program.fold===PRODUCT)x*=y;
  return program.negative?-x:x;
}
class Port{
  constructor(){this.last=-Infinity;this.clear()}
  clear(){this.program=null;this.samples=[];this.until=-Infinity}
  install(code,until){
    const program=translate(code);
    this.clear();this.program=program;this.until=until;
  }
  expire(now){if(now>=this.until)this.clear()}
  step(now,phase,v){
    if(now<=this.last)throw Error('clock must advance');
    this.last=now;
    this.expire(now);
    if(phase===0)this.samples=[];
    if(!this.program)return 0;
    this.program.taps.forEach(({at,sign},i)=>{if(phase===at)this.samples[i]=sign*v});
    return phase===T-1?quantize(execute(this.program,this.samples)):0;
  }
}
// Find a writer outside the founder group using incoming contacts.
// The simulator routes the packet. Sensing and the choice of cue are external.
function route(net){
  const q=[[0]],seen=new Set();
  while(q.length){
    const path=q.shift(),j=path[0];
    if(net.owners[j]!==net.owners[0])return path;
    if(seen.has(j))continue;
    seen.add(j);
    for(const e of net.nodes[j].inputs)q.push([e.from,...path]);
  }
  throw Error('No delivery path');
}
function channel(net,path,packet,blocked=false){
  // Pipeline one six-bit symbol per tick. The first is a five-bit cell ID
  // in a six-bit frame. Transport uses the same delay as the chosen contact.
  let flight=0;
  for(let i=1;i<path.length;i++){
    const edge=net.nodes[path[i]].inputs.find(e=>e.from===path[i-1]);
    if(!edge)throw Error('Broken route');
    flight+=edge.delay;
  }
  const end=path.at(-1),arrival=flight+packet.length-1;
  const port=new Port(),buffer=[];
  for(let t=0;t<=arrival;t++){
    if(t<flight||blocked)continue;
    const token=packet[t-flight];
    if(!Number.isInteger(token)||token<0||token>=64)throw Error('Invalid frame');
    buffer.push(token);
    if(token===EMIT && buffer[0]===end){
      port.install(buffer.slice(1),arrival+1+T);
      buffer.length=0;
    }
  }
  return {port,arrival,flight,bits:6*packet.length};
}
function transmit(net,path,code,opt={}){
  return channel(net,path,[opt.address??0,...code],opt.blocked);
}
function report(delivery,trace){
  let y=0;
  for(let t=0;t<T;t++)y=delivery.port.step(delivery.arrival+1+t,t,trace[t]);
  return y;
}

const locus=@@AG:measurements:locus@@;
const winner={"g": {"bud": {"stride": 1.55, "yaw": 1.90856093721239, "turn": 1.2709238942358496, "pitch": 0.65759731086536, "twist": -2.6388761457475565, "phase": 2.685406374032161, "step": 0.326475643678373, "branch": -2.6821348956526974, "priority": 1.459758131684716}, "copy": {"mature": 5.153918582586199, "distance": 1.65, "yaw": -0.3090452346659309, "pitch": -0.4749505800306797, "next": -0.8332062271298286, "tilt": 2.00165472236164, "mark": 3.141592653589793}, "dock": {"reach": 1.5340338243991138, "match": -2.950533136720878, "polarity": 0.7573634230372979, "lag": -1.6465479212221212}, "fire": {"gain": 6, "sense": 3, "hold": -0.03785766565147792, "tune": -3.141592653589793}}, "read": [{"score": 0.9888496445392411, "t": 11, "sign": 1}, {"score": 0.996106447022723, "t": 10, "sign": 1}], "score": 1.9401160915619642, "links": 107, "groups": 4};
const el=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d');
ctx.scale(2,2);
const pen=Pyro.kit(ctx),colors=['ochre','plum','ash','moss'];
const mark=v=>v<0?'−':v>0?'+':'·';
let net,steps,stage,tick,trace,tape,playing=true,az=.38,alt=.26,word=[1,-1],drag;
let scale=83;
function project([x,y,z]){
  const X=x*cos(az)-y*sin(az),Y=y*cos(az)+x*sin(az);
  return [380+X*scale,267-scale*((z+.4)*cos(alt)-Y*sin(alt)),Y*cos(alt)+(z+.4)*sin(alt)];
}
function draw(){
  pen.ground(760,540,72);
  scale=1;
  const bounds=[...fields,...net.nodes.map(c=>c.p)].map(project);
  scale=min(92,...bounds.map(([x,y])=>min(290/abs(x-380),193/abs(y-267))));
  const n=steps[stage],cells=net.nodes.slice(0,n),points=cells.map(c=>project(c.p));
  const groups=new Set(net.owners.slice(0,n)).size;
  const title=tick<0?'Growing  ·  '+n+' cells':'Listening  ·  tick '+tick;
  pen.label(title,23,37,{size:23,bold:true});
  pen.label('Drag to turn',737,37,{size:19,align:'right'});
  for(const c of cells)for(const e of c.inputs){
    if(e.from>=n)continue;
    const local=net.owners[c.id]===net.owners[e.from];
    const hot=tick>=e.delay && abs(tape[(tick-e.delay)*N+e.from]*e.weight)>.08;
    pen.thread(points[e.from],points[c.id],{w:hot?1.9:local?1.35:.8,a:hot?.72:local?.48:.23,
      sag:3,seed:1+c.id*N+e.from});
  }
  for(const c of cells.sort((a,b)=>points[a.id][2]-points[b.id][2])){
    const [x,y,z]=points[c.id],level=tick<0?0:tape[tick*N+c.id];
    const radius=max(6,8+z*.55)+4*abs(level),col=colors[net.owners[c.id]];
    if(abs(level)>.08)pen.smudge(x,y,30,30,{tint:col,a:.5});
    pen.ball(x,y,radius,{seed:c.id+12,wash:Pyro.tint(col,.54)});
    if(!c.id)pen.circle(x,y,radius+6,{w:2.6});
    if(abs(level)>.08)pen.label(mark(level),x,y+5,{align:'center',bold:true,size:19});
  }
  for(const [i,p] of fields.entries()){
    const [x,y]=project(p);
    pen.circle(x,y,19,{w:2.5});
    pen.ball(x,y,6,{wash:Pyro.tint('ember',.55)});
    pen.label('AB'[i]+' '+mark(word[i]),x+(x<380?-38:38),y+7,{size:23,align:x<380?'right':'left',bold:true});
  }
  for(let i=0;i<groups;i++){
    const x=44+i*184;
    pen.ball(x,507,9,{wash:Pyro.tint(colors[i],.6)});
    pen.label(['Original','Copy 1','Copy 2','Copy 3'][i],x+19,514,{size:21});
  }
  el('signals').replaceChildren(...Array.from({length:T},(_,i)=>{
    const s=document.createElement('span');
    s.textContent=i<=tick?mark(trace[i]):' ';
    s.className=(i===tick?'lit ':'')+(winner.read.some(a=>a.t===i)?'go':'');
    return s;
  }));
  el('answer').textContent=tick<0?n+' cells · '+groups+' groups':
    winner.read.map(({sign,t},i)=>'AB'[i]+' '+(tick>=t?mark(trace[t]*sign):'?')).join('    ');
  el('play').textContent=playing?'Pause':'Play';
  canvas.setAttribute('aria-label',title+' · '+el('answer').textContent);
}
let delivery;
function draft(){
  const [a,b,n]=['late','early','invert'].map(k=>el(k).checked);
  const code=splice(locus,[a,b,a&&b,n,true].map(Number).join(''));
  el('express').disabled=!a&&!b;
  el('code').value=a||b?code.map(symbol).join(' → '):'Keep at least one tick';
  return code;
}
function readTick(){
  if(!delivery)return;
  const result=delivery.port.step(delivery.arrival+1+tick,tick,tape[tick*N]);
  el('translated').value=delivery.label+' · '+(tick===T-1?'Reply '+mark(result):'Listening…');
}
function launch(withMessage=false){
  stage=steps.length-1;
  const record={};
  trace=signal(net,word,{points:fields,amp:[1,1]},{record,material:globalThis.HyperBench}).map(quantize);
  tape=record.history;tick=0;
  el('translated').value='No messenger';
  if(withMessage){
    let path;
    try{path=route(net)}catch(e){el('translated').value=e.message;delivery=null;return}
    delivery=transmit(net,path,draft());
    delivery.label=path.join(' → ')+' · '+delivery.bits+' bits';
  }else if(delivery){
    delivery.port.expire(delivery.arrival+1+T);
    delivery=null;
    el('translated').value='Message expired';
  }
  readTick();
}
function advance(){
  if(stage<steps.length-1)stage++;
  else if(tick<0||tick===T-1)launch();
  else {tick++;readTick()}
  if(tick===T-1)playing=false;
  draw();
}
function grow(){
  delivery=null;el('translated').value='No messenger';
  steps=[1];stage=0;tick=-1;
  const g=JSON.parse(JSON.stringify(winner.g));
  g.copy.distance=+el('reach').value;
  el('reachVal').value=g.copy.distance.toFixed(2);
  net=develop(g,{stage:n=>steps.push(n)});
  playing=true;draw();
}
function send(){launch();playing=true;draw()}
function sources(){
  fields[0][2]=+el('height').value;
  el('heightVal').value=fields[0][2].toFixed(2);
  word.forEach((v,i)=>el('ab'[i]).textContent='AB'[i]+' '+mark(v));
}
for(const [i,k] of ['a','b'].entries())el(k).onclick=()=>{word[i]*=-1;sources();send()};
el('height').oninput=()=>{sources();send()};
el('reach').oninput=grow;
el('send').onclick=send;
for(const id of ['late','early','invert'])el(id).onchange=draft;
el('express').onclick=()=>{launch(true);playing=true;draw()};
el('play').onclick=()=>{playing=!playing;draw()};
el('step').onclick=()=>{playing=false;advance()};
el('grow').onclick=grow;
el('reset').onclick=()=>{
  el('late').checked=true;el('early').checked=el('invert').checked=false;draft();
  az=.38;alt=.26;word=[1,-1];el('reach').value='1.65';el('height').value='1.15';sources();grow();
};
canvas.onpointerdown=e=>{drag=e;canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{
  if(!drag)return;
  az+=(e.clientX-drag.clientX)*5/canvas.clientWidth;
  alt=max(-1.5,min(1.5,alt+(e.clientY-drag.clientY)*4/canvas.clientHeight));
  drag=e;draw();
};
canvas.onlostpointercapture=()=>{drag=null};
draft();sources();grow();
setInterval(()=>{if(playing)advance()},360);
</script>
<script src="../style/pin.js" data-pin="#stage"></script>
</body></html>
