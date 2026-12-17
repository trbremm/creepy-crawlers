<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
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

input{width:100%;accent-color:var(--acc);cursor:pointer}label{font-weight:bold}output{color:var(--acc);font:600 16px system-ui}
canvas{cursor:default}#reading{font:600 18px system-ui;color:var(--acc)}#stage{top:8px}a{color:var(--acc)}
</style>
<link rel="stylesheet" href="../style/site.css">
<script src="../style/site.js" defer></script></head><body>


<main><header><h1>@@AG:fields:h1@@</h1>
<p>@@AG:fields:p@@</p></header>
<div class="layout"><div id="stage">
<canvas id="board" aria-label="On the left, a fan of responses over time. On the right, each starting pulse plotted against its current reading."></canvas>
<footer><div class="row"><strong id="reading"></strong><span id="event"></span></div>
<div class="row"><label for="time">@@AG:fields:label@@</label><output id="clock"></output></div>
<input type="range" min="0" max="400" value="@@AG:initial:time@@" id="time">
<div><button id="play">@@AG:fields:button@@</button> <button id="start">@@AG:fields:button-2@@</button> <button id="end">@@AG:fields:button-3@@</button></div></footer>
</div><aside>
<section><h2>@@AG:fields:h2@@</h2>
<p>@@AG:fields:p-2@@</p>
<div class="row"><label for="gain">@@AG:fields:label-2@@</label><output id="strength"></output></div>
<input type="range" min="80" max="125" value="@@AG:initial:gain@@" id="gain">
<p>@@AG:fields:p-3@@</p></section>
<section><h2>@@AG:fields:h2-2@@</h2>
<div class="row"><label for="pulse">@@AG:fields:label-3@@</label><output id="input"></output></div>
<input id="pulse" type="range" min="-1000" max="1000" value="@@AG:initial:pulse@@">
<div><button id="tiny">@@AG:fields:button-4@@</button> <button id="zero">@@AG:fields:button-5@@</button> <button id="flip">@@AG:fields:button-6@@</button></div>
<p>@@AG:fields:p-4@@</p></section>
<section><h2>@@AG:fields:h2-3@@</h2>
<p>@@AG:fields:p-5@@</p>
<div><button id="weak">@@AG:fields:button-7@@</button> <button id="hard">@@AG:fields:button-8@@</button> <button id="clear">@@AG:fields:button-9@@</button></div>
<p>@@AG:fields:p-6@@</p></section>
<section><h2>@@AG:fields:h2-4@@</h2><p>@@AG:fields:p-7@@ &times; @@AG:fields:p-8@@ &minus; @@AG:fields:p-9@@</p>
<small>The volume compiler supplied the schedule. The browser runs its additions and multiplications. Time advances in ticks. Readings are continuous in the mathematical model. The browser uses floating point arithmetic.</small></section>
</aside></div></main>
<script src="../style/pyro.js"></script><script src="smooth-program.js"></script>
<script>
'use strict';
const $=id=>document.getElementById(id),canvas=$('board'),ctx=canvas.getContext('2d'),P=Pyro.kit(ctx);
canvas.width=1760;canvas.height=1000;ctx.scale(2,2);
const program=smoothProgram, out=program.outputs.reading[0];
function rational(text){const [n,d=1]=text.split('/');return n/d;}
const steps=program.steps.map(([i,op,args])=>[i,op,args.map(([j,d,v])=>[j,d,rational(v)])]);
function tick(previous,pulse,gain){
  const values=[];
  values[program.inputs.gain[0]]=gain;values[program.inputs.pulse[0]]=pulse;
  for(const [i,op,args] of steps){
    const [a,b]=args.map(([j,d,v])=>j<0?v:d?previous:values[j]);
    values[i]=op==='add'?a+b:a*b;
  }
  return values[out];
}
let gain=1.16, pulse=.001, push=0, time=12,playing=false,fan=[],focus=[];
function simulate(x,kick=0){
  const r=[tick(0,x,gain)];
  for(let t=1;t<=400;t++) r.push(tick(r[t-1],t===200?kick:0,gain));
  return r;
}
function rebuild(){
  fan=Array.from({length:201},(_,i)=>simulate((i-100)/100));
  follow();
}
function follow(){
  focus=simulate(pulse,pulse<0?push:-push);draw();
}
const X=t=>58+417*Math.sqrt(t/400), Y=v=>256-174*v, Z=x=>694+154*x;
function text(v){return v===0?'0':Math.abs(v)<.0001?v.toExponential(2):v.toFixed(5);}
function draw(){
  P.ground(880,500,91);
  P.label('Traces through time',31,38,{size:25,bold:true});
  P.label('Pulse to reading',539,38,{size:25,bold:true});
  for(const v of [-1,-.5,0,.5,1]){
    P.thread([58,Y(v)],[475,Y(v)],{a:v===0?.6:.18,sag:0});
    P.thread([540,Y(v)],[848,Y(v)],{a:v===0?.6:.18,sag:0});
    P.label(String(v),48,Y(v)+5,{align:'right',size:16});
  }
  for(const t of [0,10,50,100,200,400]){
    P.thread([X(t),82],[X(t),430],{sag:0,a:.18});
    P.label(String(t),X(t),454,{align:'center',size:16});
  }
  for(const v of [-1,0,1]){
    P.thread([Z(v),82],[Z(v),430],{sag:0,a:.3});
    P.label(String(v),Z(v),454,{align:'center',size:16});
  }
  P.label('Tick · early time enlarged',265,483,{align:'center',size:16});
  P.label('Starting pulse',694,483,{align:'center',size:16});
  function trace(r,color,w){
    ctx.beginPath();for(let t=0;t<=time;t++)ctx.lineTo(X(t),Y(r[t]));
    ctx.strokeStyle=color;ctx.lineWidth=w;ctx.stroke();
  }
  fan.forEach((r,i)=>{
    if(i%5===0)trace(r,Pyro.ink(.28),1.1);
    P.knot(Z(r[0]),Y(r[time]),1.65,.62);
  });
  P.thread([X(time),72],[X(time),431],{w:1.6,sag:0,a:.58});
  trace(focus,Pyro.tint('ember',.96),3.7);
  for(const x of [X(time),Z(pulse)])P.ball(x,Y(focus[time]),7,{wash:Pyro.tint('ember',.78),n:4});
  $('clock').textContent='Tick '+time;
  $('reading').textContent='Reading   '+text(focus[time]);
  $('event').textContent=push?'Push '+push+' at tick 200':'One pulse at tick 0';
  $('time').value=time;$('strength').textContent=gain.toFixed(2);$('input').textContent=text(pulse);
  $('play').textContent=playing?'Pause':'Play';
}
function seek(t){time=t;playing=false;draw();}
$('time').oninput=e=>seek(+e.target.value);
$('gain').oninput=e=>{gain=e.target.value/100;rebuild();};
function select(x){pulse=x;$('pulse').value=Math.round(x*1000);follow();}
$('pulse').oninput=e=>select(e.target.value/1000);
$('tiny').onclick=()=>select(1e-12);$('zero').onclick=()=>select(0);$('flip').onclick=()=>select(-pulse);
$('start').onclick=()=>seek(0);$('end').onclick=()=>seek(400);
$('play').onclick=()=>{if(time===400)time=0;playing=!playing;draw();};
function nudge(v){push=v;if(v){time=185;playing=true;}follow();}
$('weak').onclick=()=>nudge(.1);$('hard').onclick=()=>nudge(.9);$('clear').onclick=()=>nudge(0);
setInterval(()=>{if(playing){time=Math.min(400,time+(time<60?1:3));if(time===400)playing=false;draw();}},55);
rebuild();
</script><script src="../style/pin.js" data-pin="#stage"></script></body></html>
