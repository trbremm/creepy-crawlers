'use strict';
const $=id=>document.getElementById(id), tau=2*Math.PI;
const {edges,weights,runs}=clockData;
const sig=x=>1/(1+Math.exp(-x));
const c=$('tree').getContext('2d'), w=$('waves').getContext('2d');
c.scale(2,2); w.scale(2,2);
const pen=Pyro.kit(c), plot=Pyro.kit(w);
const points=Array.from({length:255},(_,i)=>{
  const d=Math.floor(Math.log2(i+1)), theta=tau*((i+1.5)/2**d-1)-Math.PI/2;
  const r=d?32+36*d:0;
  return [320+r*Math.cos(theta),320+r*Math.sin(theta)];
});
function blank(){
  const h=new Float64Array(255); h[0]=1;
  return {h,pipeline:[],t:0,arrivals:[],active:[]};
}
function advance(s,speed,common=0,shift=0,mute=false,skip=false){
  const a=tau*16*(s.t+.5)/128+common;
  s.pipeline.unshift([a,a+tau*(speed*s.t+.5+shift)/128,mute]);
  s.pipeline.length=Math.min(7,s.pipeline.length);
  const emission=new Float64Array(254), [bias,gain,match]=weights.gate;
  for(let i=0;i<127;i++){
    const bend=s.forks && globalThis.HyperBench?.bank(s.forks[i],s.h.subarray(2*i+1,2*i+3));
    const pair=s.pipeline[Math.floor(Math.log2(i+1))];
    for(let side=0;side<2;side++){
      const angle=side?-.7:.7;
      let power=0;
      if(pair){
        const x=pair[0]+32*angle, y=pair[1]+(32-Math.PI/1.4)*angle;
        power=pair[2] ? .25 : ((Math.cos(x)+Math.cos(y))**2+(Math.sin(x)+Math.sin(y))**2)/4;
      }
      emission[2*i+side]=sig((bend?.[side]??0)+bias+gain*s.h[i]+match*(power>.5));
    }
  }
  s.h.fill(0);s.h[0]=1;
  for(const [i,j,weight] of edges)s.h[j+1]+=emission[i]*weight;
  s.active=[];
  for(let i=1;i<255;i++){
    s.h[i]=sig(weights.read_bias+weights.read_gain*s.h[i]);
    if(i>=127&&s.h[i]>.5)s.active.push(i-127);
  }
  if(!skip)for(const p of s.pipeline){p[0]=(2*p[0])%tau;p[1]=(2*p[1])%tau}
  s.arrivals.unshift(s.active); s.arrivals.length=Math.min(18,s.arrivals.length);s.t++;
}
function verify(){
  for(const speed of [-1,0,1]){
    const s=blank();
    for(const expected of runs[speed]){
      advance(s,speed);
      if(String(s.active)!==String(expected))return 'Replay mismatch. Check the browser calculations.';
    }
  }
  return 'Browser output matches all 402 reference ticks from Python.';
}
let state, timer;
window.addEventListener('davinci-redraw', () => draw());
function draw(){
  pen.ground(640,640);
  pen.circle(320,320,297,{a:.42});pen.circle(320,320,300,{a:.2});
  for(let i=1;i<points.length;i++){
    const [x,y]=points[i], [u,v]=points[(i-1)>>1];
    const lit=state.h[i]>.5;
    pen.seg(u,v,x,y,{w:lit?3:1.25,a:lit?1:.36,ends:false,seed:i});
  }
  state.arrivals.forEach((row,j)=>row.forEach(leaf=>{
    const [x,y]=points[leaf+127];
    pen.seg(x,y,x+(x-320)*.052,y+(y-320)*.052,{w:6,col:Pyro.tint('ember',1-j/18)});
  }));
  points.forEach(([x,y],i)=>{
    if(state.h[i]>.5){
      pen.circle(x,y,10,{col:Pyro.tint('ember',.7),fill:Pyro.tint('ember',.35)});
      pen.knot(x,y,5);
    }else pen.knot(x,y,2,.56);
    if(i>=127 && (i-127)%8===0)
      pen.label(String(i-127),320+(x-320)*1.09,325+(y-320)*1.09,{size:14,align:'center'});
  });
  $('leaf').textContent=state.active.length?'Leaf '+state.active.join(', '):'No arrival';
  $('time').textContent='Tick '+state.t;
  const speed=+$('speed').value, common=+$('phase').value*tau/360, shift=+$('drift').value;
  $('degrees').textContent=$('phase').value+'°';
  $('offset').textContent=(shift*360/128).toFixed(2)+'°';
  plot.ground(440,170);
  for(const [j,label] of ['A','B','Beat'].entries()){
    const y=32+j*52;
    plot.label(label,10,y+5,{size:14});
    const line=[];
    for(let k=0;k<=760;k++){
      const x=k/760, a=tau*16*x+common, b=a+tau*(speed*x+shift/128);
      const v=[Math.cos(a),$('solo').checked?0:Math.cos(b),$('solo').checked?0:Math.sin(b-a)][j];
      line.push([51+x*374,y-19*v]);
    }
    plot.line(line,{w:j===2?2.5:1.4,wob:0,ends:false,col:j===2?Pyro.tint('ember',.95):Pyro.ink(.85)});
  }
  const needle=51+374*(Math.max(0,state.t-1)%128+.5)/128;
  plot.seg(needle,6,needle,162,{a:.55});
}
function step(){
  advance(state,+$('speed').value,+$('phase').value*tau/360,+$('drift').value,$('solo').checked,$('hold').checked);
  draw();
}
function pause(){clearInterval(timer);timer=null;$('run').textContent='Play'}
function reset(){pause();state=blank();state.forks=Array.from({length:127},()=>({}));for(let i=0;i<7;i++)advance(state,+$('speed').value,+$('phase').value*tau/360,+$('drift').value,$('solo').checked,$('hold').checked);draw()}
$('check').textContent=verify();
$('step').onclick=()=>{pause();step()};
$('reset').onclick=reset;
$('run').onclick=()=>{if(timer)return pause();timer=setInterval(step,165);$('run').textContent='Pause'};
for(const id of ['phase','drift','speed','solo','hold'])$(id).oninput=()=>timer?draw():reset();
reset();
