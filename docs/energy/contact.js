"use strict";
const $=q=>document.querySelector(q), canvas=$("canvas"), c=canvas.getContext("2d"), p=Pyro.kit(c);
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0), unit=a=>a.map(x=>x/Math.hypot(...a));
const cross=([x,y,z],[a,b,d])=>[y*d-z*b,z*a-x*d,x*b-y*a];
const north=[0,0,1], initial=[1,0,0], origin=[0,0];
let n=north,u=initial,trace=[origin],drawing=false,queue=[],last=[],size=.65;
const paths=[];
const angles=Array.from({length:16},(_,i)=>i*Math.PI/8);
const lining=[{r:angles.map(()=>.6),th:angles,z:angles.map(()=>.5)}];
const projections=angles.map(a=>[Math.cos(a),Math.sin(a)]);
const pressure=new Float64Array(16);
let actual=[origin];
function advance(v){
  const length=Math.hypot(...v);
  projections.forEach((dir,i)=>pressure[i]=dot(dir,v)/Math.max(1,length));
  const drive=HyperBench.volume(pressure,pressure,lining);
  const shifted=v.map((x,k)=>x+length*drive.reduce((sum,d,i)=>sum+d*projections[i][k],0)/8);
  actual.push(shifted);
  const next=unit([...shifted,1]),axis=cross(n,next),a=cross(axis,u),b=cross(axis,a);
  u=unit(u.map((x,i)=>x+a[i]+b[i]/(1+dot(n,next))));
  n=next;
  trace.push(v);
}
globalThis.addEventListener?.('davinci-redraw', () => display());
function display(){
  p.ground(820,610,23);
  const text=(s,x,y,style="20px Georgia")=>{c.font=style;c.fillStyle=Pyro.ink(.95);c.fillText(s,x,y)};
  text("I.  Bend the joint",49,51,"italic 28px Georgia");
  text("II.  Read the fibre",459,51,"italic 28px Georgia");
  const extent=Math.max(1,size,...trace.map(v=>Math.max(...v.map(Math.abs))));
  const screen=([x,y])=>[211+x*158/extent,250-y*158/extent];
  for(const x of [211,608]){
    p.circle(x,250,159);p.circle(x,250,150);
    p.thread([x-148,250],[x+148,250]);p.thread([x,102],[x,398]);
    for(let i=0;i<32;i++){const a=i*Math.PI/16;p.knot(x+154*Math.cos(a),250+154*Math.sin(a),i%4?1.2:3)}
  }
  p.line(trace.map(screen),{w:1.5,a:.35});
  p.line(actual.map(screen),{w:2.6,a:.85});
  const [x,y]=screen(actual.at(-1));
  p.ball(x,y,11);p.knot(x,y,4);
  const a=608+132*u[0], b=250-132*u[1];
  p.tube([[1216-a,500-b],[608,250],[a,b]],[3,9,3]);
  p.ball(a,b,11);p.knot(a,b,5);p.ball(608,250,14);
  p.knot(608,250,5);p.thread([a,b],[a,250]);p.thread([a,b],[608,b]);
  text("extension →",243,439);text("hinge ↑",51,439);text("sideways "+u[1].toFixed(3),531,439);
  const gap=148*u[0]**2;
  for(let sign of [-1,1]){
    p.tube([[410+sign*350,520],[410+sign*235,516],[410+sign*(gap+8),520]],[7,12,6]);
    p.ball(410+sign*(gap+8),520,8);
  }
  text("Opening  "+(100*u[0]**2).toFixed(1)+"%",304,578,"italic 26px Georgia");
  $("#read").textContent="Fibre angle "+(Math.atan2(u[1],u[0])*180/Math.PI).toFixed(1)+"°   ·   "+(drawing||queue.length?"Bending":"At rest");
  $("#scale").textContent=size.toFixed(2);
}
function go(path,remember=true){
  if(drawing||queue.length||!path.length)return;
  actual=[origin];trace=[origin];queue=path.slice(1);
  if(remember){last=path.slice(); paths.push(last)}
  function frame(){
    if(!queue.length)return;
    for(let i=0;i<Math.max(1,Math.floor(path.length/56))&&queue.length;i++)advance(queue.shift());
    display();
    if(queue.length)requestAnimationFrame(frame);
  }
  frame();
}
$("#circle").onclick=()=>go([origin,...Array.from({length:64},(_,i)=>[size*Math.cos(i*Math.PI/32),size*Math.sin(i*Math.PI/32)]),[size,0],origin]);
$("#again").onclick=()=>go(last);
$("#back").onclick=()=>{if(paths.length&&!drawing&&!queue.length)go(paths.pop().slice().reverse(),false)};
$("#clear").onclick=()=>{HyperBench.clear();n=north;u=initial;actual=[origin];trace=[origin];queue=[];last=[];paths.length=0;drawing=false;display()};
$("#gain").oninput=e=>{size=e.target.value/100;display()};
function move(e){
  if(!drawing)return;
  const r=canvas.getBoundingClientRect(),x=((e.clientX-r.left)*820/r.width-211)/158,y=(250-(e.clientY-r.top)*610/r.height)/158;
  const k=size/Math.max(1,Math.hypot(x,y));
  advance([x*k,y*k]);display();
}
canvas.onpointerdown=e=>{
  if(queue.length||drawing||e.offsetX>canvas.clientWidth/2)return;
  canvas.setPointerCapture(e.pointerId);drawing=true;actual=[origin];trace=[origin];move(e);
};
canvas.onpointermove=move;
canvas.onpointerup=canvas.onpointercancel=()=>{
  if(!drawing)return;
  drawing=false;advance(origin);last=trace.slice();paths.push(last);display();
};
display();
