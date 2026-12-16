'use strict';
const el=id=>document.getElementById(id);
const field=Pyro.kit(el('arena').getContext('2d')), circuit=Pyro.kit(el('brain').getContext('2d'));
const fmt=(x,n=2)=>Number.isFinite(x)?x.toFixed(n):'—';
const point=(p,x,y,label,size=22)=>p.label(label,x,y,{align:'center',size,bold:true});
let rows=[], angle=35*Math.PI/180, timer, tick=0, run, liveId, pending=false;
function draw(i){
  if(!rows.length)return;
  tick=Math.min(rows.length-1,Math.max(0,i));
  const r=rows[tick],sim=!run;
  el('frame').max=rows.length-1;el('frame').value=tick;
  el('clock').textContent='Frame '+tick+' · '+fmt(r.time??tick*.02)+' s';
  const P=field,B=circuit;
  P.ground(720,570,37);B.ground(720,570,39);
  const a=sim?angle:run.angle*Math.PI/180;
  const scale=210/Math.max(.24,...rows.map(v=>Math.hypot(...v.pos)));
  const xy=([x,y])=>[360-y*scale,280-x*scale];
  const [x,y]=xy(r.pos);
  for(const rad of [72,144,216])P.circle(360,280,rad,{a:.23});
  P.seg(360,53,360,509,{a:.28});P.seg(124,280,596,280,{a:.28});
  const sx=360-238*Math.sin(a),sy=280-238*Math.cos(a);
  if(sim?el('pattern').value!=='quiet':['tap','live'].includes(run.stage)){
    P.knot(sx,sy,7);
    for(const rad of [16,27,38])P.circle(sx,sy,rad,{a:r.pulse?1:.45});
  }
  if(tick>0)P.line(rows.slice(0,tick+1).map(v=>xy(v.pos)),{w:4});
  if(r.direction)P.arrow(x,y,x-75*r.direction[1],y-75*r.direction[0],{w:3});
  const goal=sim?r.target:r.goal;
  if(goal){const [gx,gy]=xy(goal);P.circle(gx,gy,12);P.knot(gx,gy,3)}
  P.ball(x,y,29,{wash:Pyro.tint('ember',.38),seed:11});
  P.circle(x,y,32);P.knot(x,y,5);
  point(P,360,552,sim?'Simulated position':'Yin · measured position');
  function node(x,y,label,value){
    const v=Math.min(1,Math.abs(Number(value)||0));
    if(v>.2)B.smudge(x,y,64,64,{tint:'ember',a:.32*v});
    B.ball(x,y,24,{wash:Pyro.tint('ember',.07+v*.85),seed:x+y});
    B.circle(x,y,29,{a:.56});
    point(B,x,y+7,Math.round(v*100).toString(),18);point(B,x,y+59,label,23);
  }
  for(const [x1,y1,x2,y2] of [[100,65,315,65],[315,65,560,65],[315,65,315,200],
      [560,65,315,200],[315,65,100,200],[560,65,100,200],[100,200,315,200],
      [560,200,315,200],[560,200,560,335],[100,335,315,200],
      [315,200,315,335],[560,335,315,335],[315,335,205,470],[315,335,475,470]]){
    const len=Math.hypot(x2-x1,y2-y1);
    B.arrow(x1,y1,x2-(x2-x1)*29/len,y2-(y2-y1)*29/len,{w:2});
  }
  node(100,65,'Knock',r.pulse);node(315,65,'Recent',r.recent);node(560,65,'Older',r.older);
  node(100,200,'Prior',r.prior);node(315,200,'Flee',r.flee);node(560,200,'Fatigue',r.fatigue);
  node(100,335,'Hunger',r.hunger);node(315,335,r.motor<0?'Retreat':r.motor>0?'Approach':'Idle',r.motor/100);node(560,335,'Rest',r.rest);
  node(205,470,'Left',r.wheels[0]/255);node(475,470,'Right',r.wheels[1]/255);
  const pos=r.pos;
  el('position').textContent=fmt(1000*Math.hypot(...pos),1)+' mm from start · '+(r.direction?'bearing '+fmt(Math.atan2(r.direction[1],r.direction[0])*180/Math.PI,0)+'°':'listening');
  el('motors').textContent='Requested '+r.wheels.join(' / ')+' · '+(sim?'twin only':r.applied?'Sent '+r.applied.left+' / '+r.applied.right:'motors isolated');
  el('details').textContent='Acceleration '+r.acc.map(v=>fmt(v,3)).join(' / ')+' g · Memory '+(r.prior?'prior knock':'no prior knock')+
    ' · Goal '+(goal?goal.map(v=>fmt(1000*v,0)).join(' / ')+' mm':'none')+' · Circles show intensity from 0 to 100.';
}
function pause(){clearInterval(timer);timer=null;el('play').textContent='Play'}
function simulate(){
  pause();run=null;liveId=null;
  const pattern=el('pattern').value,mode=el('mood').value;
  const taps={one:[105],quick:[105,141],spaced:[105,164],quiet:[]}[pattern];
  rows=EchoArena.arena({angle,mode,taps,length:250,seed:Number(el('seed').value),history:el('memory').value==='on'});
  const end=rows[(taps.at(-1)??105)+80];
  el('status').textContent='Twin · '+mode+' · '+(taps.length?'1.6 s after knock · '+fmt(end.projection*1000,1)+' mm along knock direction':'no knock');
  draw((taps.at(-1)??0)+5);
}

async function json(url){
  const res=await fetch(url);
  if(!res.ok)throw Error('Could not load recording');
  return res.json();
}
async function follow(){
  if(pending)return;
  pending=true;
  const source=el('source'), selected=source.value;
  try{
    const ids=await json('/original/runs');
    if(source.value!==selected)return;
    for(const id of ids)if(![...source.options].some(o=>o.value===id))source.add(new Option('Yin · '+id.slice(-8),id));
    if(!selected)return;
    const id=selected==='latest'?ids[0]:selected;
    if(!id){el('status').textContent='Waiting for the first Yin recording';return}
    const data=await json('/original/'+id);
    if(source.value!==selected)return;
    const changed=id!==liveId || data.frames.length!==rows.length;
    liveId=id;run=data;rows=data.frames;
    el('status').textContent='Yin · '+data.stage+' · '+data.mode+' · '+data.state;
    const s=data.summary;
    el('note').textContent='';
    if(s && data.stage==='rate' && rows.length>1){
      const gaps=rows.slice(1).map((r,i)=>(r.time-rows[i].time)*1000);
      const hz=gaps.length/rows.at(-1).time;
      el('status').textContent='Yin · Sensor check · '+data.state+' · '+fmt(hz)+' Hz';
      el('note').textContent=rows.length+' samples · '+gaps.filter(g=>g>30).length+' gaps over 30 ms · Longest '+fmt(Math.max(...gaps))+' ms · Required 50 Hz with no gap over 30 ms. No motor commands.';
    }else if(s)el('note').textContent='Mean interval '+fmt(s.mean_ms)+' ms · Longest '+fmt(s.max_ms)+' ms · Knocks '+(s.hits??'—')+
      ' · Travel '+fmt(s.travel_mm)+' mm · Floor mark '+fmt(s.external_mm)+' mm '+(s.error||'');
    if(changed)draw(selected==='latest'?rows.length-1:0);
  }catch(e){el('status').textContent=e.message}
  finally{pending=false}
}
el('source').onchange=()=>{
  pause();rows=[];liveId=null;run=null;
  const physical=!!el('source').value;
  el('settings').hidden=physical;
  for(const key of ['clock','position','motors','details','note'])el(key).textContent='';
  for(const p of [field,circuit])p.ground(720,570,37);
  el('frame').max=0;
  el('intro').textContent=physical?'Read-only recording. No commands are sent.':'Try the same knock before and after a meal.';
  if(physical){el('status').textContent='Loading Yin…';follow()}else simulate();
};
el('frame').oninput=e=>{pause();draw(+e.target.value)};
el('step').onclick=()=>{pause();draw(tick+1)};
el('play').onclick=()=>{
  if(timer)return pause();
  if(!rows.length)return;
  if(tick>=rows.length-1)draw(0);
  el('play').textContent='Pause';
  timer=setInterval(()=>{draw(tick+1);if(tick===rows.length-1)pause()},40);
};
for(const id of ['mood','pattern','memory','seed'])el(id).onchange=simulate;
el('feed').onclick=()=>{el('mood').value='fed';simulate()};
el('reset').onclick=()=>{for(const id of ['mood','pattern','memory','seed'])el(id).selectedIndex=0;
  angle=35*Math.PI/180;simulate();draw(0)};
el('arena').onclick=e=>{
  if(el('source').value)return;
  const box=e.currentTarget.getBoundingClientRect();
  angle=Math.atan2(360-(e.clientX-box.left)*720/box.width,280-(e.clientY-box.top)*570/box.height);
  simulate();
};
simulate();follow();
setInterval(()=>{if(!document.hidden && el('source').value==='latest')follow()},300);

