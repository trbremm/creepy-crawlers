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
function advance(s,speed,common=0,shift=0,mute=false,skip=false,carrier=s.t){
  const a=tau*16*(carrier+.5)/128+common;
  s.pipeline.unshift([a,a+tau*(speed*s.t+.5+shift)/128,mute]);
  s.pipeline.length=Math.min(7,s.pipeline.length);
  const emission=new Float64Array(254), [bias,gain,match]=weights.gate;
  for(let i=0;i<127;i++){
    const pair=s.pipeline[Math.floor(Math.log2(i+1))];
    for(let side=0;side<2;side++){
      const angle=side?-.7:.7;
      let power=0;
      if(pair){
        const x=pair[0]+32*angle, y=pair[1]+(32-Math.PI/1.4)*angle;
        power=pair[2] ? .25 : ((Math.cos(x)+Math.cos(y))**2+(Math.sin(x)+Math.sin(y))**2)/4;
      }
      emission[2*i+side]=sig(bias+gain*s.h[i]+match*(power>.5));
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
let state, ctl, target=12, guided=true, timer=null, heardAt=null, dark=0, blinked=false;
function firefly(i) {
  const [x,y]=points[i+127], angle=tau*(i+.5)/128;
  c.save();
  c.translate(x,y);
  c.rotate(angle);
  pen.circle(0,0,10,{col:Pyro.tint('sea',.96),w:3});
  pen.seg(0,10,0,24,{w:2,col:Pyro.tint('sea',.95)});
  c.translate(0,35);
  const flash=.5+.5*Math.sin(ctl.samples*.63);
  pen.smudge(0,8,27,25,{tint:'ochre',a:.6+.4*flash});
  for(const s of [-1,1]){
    pen.line([[s*2,-9],[s*4,-15],[s*9,-19]],{w:1.6});
    pen.ball(s*11,0,10,{ry:5,rot:-s*.65,wash:Pyro.tint('sea',.28),n:28});
    pen.seg(s*4,2,s*9,8,{w:1.4});
  }
  pen.ball(0,6,6,{ry:9,wash:Pyro.tint('ochre',.55+.45*flash),n:10});
  pen.ball(0,-6,5,{wash:Pyro.tint('sea',.85),n:22});
  pen.knot(0,-9,3);
  c.restore();
}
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
  if(guided && target!==null && !blinked)firefly(target);
  $('leaf').textContent=state.active.length?'Leaf '+state.active.join(', '):'No arrival';
  $('time').textContent=guided?'Sample '+ctl.samples:'Tick '+state.t;
  $('hit').textContent=guided?(ctl.heard?'Last sample · light':'Last sample · dark'):'';
  if(guided){
    const waiting=target!==heardAt && !ctl.speed && !blinked;
    $('blink').disabled=target===null || dark>0;
    $('source').textContent=ctl.instant?'Current observation':'Signal held by the relay';
    $('status').textContent=ctl.speed?'Scanning':waiting?'Cue changed':!ctl.heard?'Holding in the dark':'Holding the light';
    $('reserve').value=ctl.level;
    $('level').textContent=Math.round(100*ctl.level)+'%';
    $('number').textContent=target===null?'—':target;
    $('remove').textContent=target===null?'Bring it back':'Remove firefly';
    $('guide').textContent=blinked?'The firefly is dark for three samples. Watch the active leaf.':
      target===null?'The firefly is gone. Tap the rim to bring it back.':
      ctl.instant?'Relay bypassed. A single dark sample restarts the scan.':
      ctl.speed?'The amber trail marks the last 18 samples. Only a visit to the firefly can fill the relay.':
      waiting?'The firefly moved. Watch how long the old signal lasts.':'Watch the two waves run together. Remove the firefly and see how long the tree waits.';
  }
  const speed=guided?ctl.speed:+$('speed').value, common=guided?0:+$('phase').value*tau/360;
  const shift=guided?ctl.phase:+$('drift').value, mute=!guided && $('solo').checked;
  $('caption').textContent=guided?
    'Next sweep if the pace holds · 16 and '+(16+speed)+' cycles per 128 samples. Amber shows the power difference at the root.':
    'Amber shows the power difference between the two root sockets.';
  $('degrees').textContent=$('phase').value+'°';
  $('offset').textContent=(shift*360/128).toFixed(2)+'°';
  plot.ground(440,170);
  for(const [j,label] of ['A','B','Beat'].entries()){
    const y=32+j*52;
    plot.label(label,10,y+5,{size:14});
    const line=[];
    for(let k=0;k<=760;k++){
      const x=k/760;
      const a=tau*16*(x+(guided ? .5/128 : 0))+common;
      const b=a+tau*(speed*x+(shift+(guided ? .5 : 0))/128);
      const v=[Math.cos(a),mute?0:Math.cos(b),mute?0:Math.sin(b-a)][j];
      line.push([51+x*374,y-19*v]);
    }
    plot.line(line,{w:j===2?2.5:1.4,wob:0,ends:false,col:j===2?Pyro.tint('ember',.95):Pyro.ink(.85)});
  }
  const needle=51+374*(guided?0:(Math.max(0,state.t-1)%128+.5)/128);
  plot.seg(needle,6,needle,162,{a:.55});
}
function sample(){
  blinked=dark>0;
  if(blinked)dark--;
  heardAt=blinked?null:target;
  listen(state,ctl,heardAt);
}
function manualTick(){
  advance(state,+$('speed').value,+$('phase').value*tau/360,+$('drift').value,$('solo').checked,$('hold').checked);
}
function step(){
  if(guided)sample();else manualTick();
  draw();
}
function pause(){clearInterval(timer);timer=null;$('run').textContent='Play'}
function play(){pause();timer=setInterval(step,1000/+$('rate').value);$('run').textContent='Pause'}
function reset(){
  pause();state=blank();
  if(guided){
    dark=0;ctl=newAttention();ctl.instant=$('instant').checked;sample();
  }else{
    for(let i=0;i<7;i++)manualTick();
  }
  draw();
}
function switchMode(next){
  if(guided===next)return;
  const resume=timer!==null;
  guided=next;
  $('guided').setAttribute('aria-pressed',guided);
  $('manual').setAttribute('aria-pressed',!guided);
  $('free').hidden=guided;$('cue').hidden=!guided;
  $('step').textContent=guided?'One sample':'One tick';
  $('tree').style.cursor=guided?'crosshair':'default';
  $('intro').textContent=guided?'Tap the rim to move the firefly. Can two rhythms find it and hold it in place?':
    'Two rhythms enter the root. Seven forks later, one of 128 leaves answers.';
  reset();
  if(resume)play();
}
function placeTarget(index){
  dark=0;blinked=false;
  target=index;
  if(index!==null)$('target').value=index;
  draw();
}
$('tree').onclick=e=>{
  if(!guided)return;
  const rect=$('tree').getBoundingClientRect();
  const x=(e.clientX-rect.left)/rect.width-.5, y=(e.clientY-rect.top)/rect.height-.5;
  if(Math.hypot(x,y)<.25)return;
  placeTarget(Math.floor(128*(Math.atan2(y,x)/tau+1.25))%128);
};
$('target').oninput=e=>placeTarget(+e.target.value);
$('remove').onclick=()=>placeTarget(target===null?+$('target').value:null);
$('blink').onclick=()=>{dark=3;step()};
$('instant').onchange=()=>{const resume=timer!==null;reset();if(resume)play()};
$('manual').onclick=()=>switchMode(false);
$('guided').onclick=()=>switchMode(true);
$('check').textContent=verify();
$('step').onclick=()=>{pause();step()};
$('reset').onclick=reset;
$('run').onclick=()=>timer?pause():play();
$('rate').onchange=()=>{if(timer)play()};
for(const id of ['phase','drift','speed','solo','hold'])$(id).oninput=()=>timer?draw():reset();
reset();
if(!matchMedia('(prefers-reduced-motion: reduce)').matches)play();
