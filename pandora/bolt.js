import * as engine from '/engine.mjs';
import {createBrain,drawMotorBrain} from '/brain.mjs';

const $=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d');
ctx.scale(2,2);
const P=Pyro.kit(ctx);
const label=(s,x,y,size=19)=>P.label(s,x,y,{align:'center',size,bold:true});
const cm=x=>Math.round(x*100)+' cm';
const goals={patrol:'Patrol',reach:'Cross and stop',return:'Out and home'};
let watching=false, running=false, board, step, frames=[], x=0, velocity=0, generation=0, following=true;
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
function drawLight(row,values){
  const end=Math.max(.1,frames.at(-1).t);
  const x=f=>98+579*f.t/end;
  const low=Math.floor(Math.min(...values)),high=Math.max(low+1,Math.ceil(Math.max(...values)));
  const peak=Math.max(.1,...frames.map(f=>f.mm));
  const cursor=x(row);
  P.seg(cursor,50,cursor,301,{w:2,a:.5});
  for(const [name,title,base,min,max] of [['mm','Distance from start · mm',145,0,peak],['light','Ambient light · sensor reading',297,low,high]]){
    label(title,365,base-113,22);
    label(max.toFixed(1),49,base-77,17);label(min.toFixed(1),49,base,17);
    P.seg(98,base,677,base);P.seg(98,base-88,98,base);
    let prev;
    for(const f of frames){
      if(!Number.isFinite(f[name])){prev=null;continue}
      const xy=[x(f),base-85*(f[name]-min)/(max-min)];
      if(prev)P.seg(...prev,...xy,{w:2});
      P.knot(...xy,2);
      if(f===row)P.ball(...xy,8,{wash:Pyro.tint('ember',.88)});
      prev=xy;
    }
  }
  label('0 s',98,332,18);label(end.toFixed(2)+' s',649,332,18);
  label('Recorded · '+row.t.toFixed(2)+' s',360,332,18);
}
function draw(row,history){
  P.ground(720,360,32);
  if(!row){label('Waiting for observations',360,174,26);return}
  if(!row.mind){
    const light=frames.map(f=>f.light).filter(Number.isFinite);
    if(light.length)return drawLight(row,light);
    const ceiling=Math.max(.25,...frames.map(f=>f.mm));
    const end=Math.max(.1,frames.at(-1).t);
    label('Locator distance from start',360,48,25);
    P.seg(88,86,88,275);P.seg(88,275,670,275);
    label(ceiling.toFixed(2),45,92,16);label('mm',45,116,15);
    label('0 s',88,306,17);label(end.toFixed(2)+' s',649,306,17);
    let previous;
    for(const f of history){
      const x=88+580*f.t/end,y=275-189*f.mm/ceiling;
      if(previous)P.seg(...previous,x,y,{w:2});
      if(f.motor)P.ball(x,260,5,{wash:Pyro.tint('ember',.75)});
      P.knot(x,y,2);previous=[x,y];
    }
    P.ball(...previous,8,{wash:Pyro.tint('ochre',.6)});
    label('Dots below the curve mark roll requests',360,341,16);
    return;
  }
  drawMotorBrain(P,row,history);
}
function display(i){
  const r=frames[i];
  draw(r,frames.slice(0,i+1));
  if(!r){
    for(const id of ['position','motors','memory','frame']) $(id).textContent='—';
    $('thought').textContent=watching?'No controller frames yet':'Preparing the clock…';
    $('detail').textContent=$('observed').textContent=$('sent').textContent='';
    return;
  }
  if(!r.mind){
    $('frame').textContent='Frame '+r.frame+' · '+r.t.toFixed(2)+' s';
    $('position').textContent=r.mm.toFixed(3)+' mm';
    $('motors').textContent=r.motor!=null?'Roll '+r.motor:r.applied?.left!=null?r.applied.left+' / '+r.applied.right:'—';
    $('memory').textContent=r.pending==null?'—':r.pending?'Pending':'Clear';
    $('thought').textContent=r.pending?'Waiting for evidence of travel':'Recorded body observations';
    $('detail').textContent='Reported speed '+r.speed.toFixed(2)+' mm/s'+
      (Number.isFinite(r.light)?' · Ambient light '+r.light.toFixed(2)+' (raw)':'');
    $('observed').textContent=$('sent').textContent='';
    return;
  }
  const m=r.mind,s=m.settings;
  $('frame').textContent='Frame '+r.frame+' · '+r.t.toFixed(2)+' s';
  $('position').textContent=cm(r.x);
  $('motors').textContent=r.left+' / '+r.right;
  $('memory').textContent=m.done?'Stopped':m.reverse?'Reverse':'Forward';
  $('thought').textContent=m.done?'Goal reached. Motor requests stay at zero.':
    m.tick?(m.reverse?'Push back toward the lower mark.':'Push toward the upper mark.'):
    'Waiting for the next positive pulse.';
  $('detail').textContent=(m.high?'Above the upper mark':m.low?'Below the lower mark':'Within the current limits')+
    ' · '+(m.tick?'Clock fired':'Clock circulating')+' · '+s.period+' frames per push';
  if(watching){
    $('observed').textContent=goals[s.goal]+' · '+s.distance+' cm · '+s.power+' units · brain '+m.sha256.slice(0,10)+
      (m.sha256===board?.sha256?' (matches preview)':' (different from preview)');
    $('sent').textContent='Host applied '+r.applied.left+' / '+r.applied.right+' · '+r.lag+' ms from sample to return';
  } else {
    $('sense').value=Math.round(r.x*100); $('reading').textContent=cm(r.x);
  }
}
function play(on){
  running=on;
  $('pause').textContent=on?'Pause':'Play';
}
function advance(){
  if(!step || watching)return;
  const frame=(frames.at(-1)?.frame??-1)+1;
  const r={frame,t:frame/10,x,...step({position:[x]},frame)};
  frames.push(r);
  if(frames.length>20)frames.shift();
  display(frames.length-1);
  velocity=.72*velocity+.0025*r.left;
  x=Math.max(-.6,Math.min(.6,x+velocity));
}
function reset(auto){
  if(!board || watching)return;
  frames=[];x=velocity=0;step=createBrain(board,engine);
  advance();play(auto);
}
function settings(){
  return {goal:$('goal').value,distance:+$('distance').value,period:+$('period').value,power:+$('power').value};
}
function describe(){
  const s=settings();
  $('cm').textContent=s.distance+' cm';$('units').textContent=s.power+' units';
  $('rule').textContent={
    patrol:'Reverse beyond +'+s.distance+' cm. Go forward again below −'+s.distance+' cm.',
    reach:'After crossing +'+s.distance+' cm, keep both motors off until reset.',
    return:'Beyond +'+s.distance+' cm, reverse. Stop after crossing back below zero.'
  }[s.goal];
}
async function build(){
  describe();
  const id=++generation;
  play(false);board=step=null;
  $('save').disabled=true;$('identity').textContent='Checking both motor outputs…';
  try{
    const reply=await fetch('/bolt/build',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(settings())});
    if(!reply.ok) throw Error('Could not compile this behavior.');
    const data=await reply.json();
    if(id!==generation)return;
    board=data;
    reset(!reduced);
    $('identity').textContent='Replay passed · '+board.sha256.slice(0,12);
    $('save').disabled=false;
  }catch(e){if(id===generation){board=step=null; $('identity').textContent=e.message;}}
}
for(const id of ['goal','distance','period','power']){
  $(id).oninput=()=>{describe();play(false);$('save').disabled=true;generation++};
  $(id).onchange=build;
}
$('pause').onclick=()=>play(!running);
$('step').onclick=()=>{play(false);advance()};
$('reset').onclick=()=>reset(false);
$('sense').oninput=()=>{play(false);x=+$('sense').value/100;velocity=0;advance()};
$('save').onclick=()=>{
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([JSON.stringify(board)],{type:'application/json'}));
  link.download='frankenbolt-'+board.sha256.slice(0,10)+'.json';
  link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1000);
};
const messages={
  unbound:'No log selected. Open the connection instructions below.',
  waiting:'Waiting for the selected session file. No samples yet.',
  invalid:'Cannot read this session. Select a hardware recording.',
  receiving:'Receiving frames from the selected deployment log.',
  stale:'No recent frames. The last observation is frozen.',
  ended:'Session ended. These are recorded observations.',
  failed:'Session interrupted or blocked. Check the robot before retrying.',
  offline:'Pandora is unreachable. The display is frozen.'
};
let polling=false;
const recording = /^#run-(\d+)$/.exec(location.hash)?.[1];
let replay;
function showBody(b){
  $('bodyReport').hidden=!b;
  if(!b)return;
  $('condition').textContent=(b.nickname?b.nickname+' · ':'')+b.mode+' · Battery '+b.battery+(b.volts==null?'':' · '+b.volts.toFixed(2)+' V')+
    ' · Charger '+b.charger+(b.power_ok?'':' · Power clearance missing');
  $('timing').textContent=b.samples+' samples · '+(b.median_ms??'—')+' ms median · Pitch '+(b.pitch??'—')+'°';
  $('response').textContent=b.response+' · '+b.peak_mm.toFixed(3)+' mm peak';
  $('prediction').textContent=(b.forecast?'Twin predicted '+b.forecast.predicted_mm.toFixed(2)+' mm. ':'')+
    (b.previous==null?'':b.previous+' earlier sessions. ')+(b.stop_requested?'Stop requested. Physical stop unconfirmed.':'');
  $('alternatives').textContent=b.hypotheses.join(' · ');
  $('observer').textContent=b.observer?'Passive observer · '+b.observer.board:'';
  $('nextCheck').textContent=(b.need?'Need #'+b.need+' · ':'')+b.next;
}
async function poll(){
  if(!watching || polling)return;
  polling=true;
  try{
    let data=replay;
    if(!data){
      const res=await fetch(recording?'/recording/'+recording:'/bolt/trace',{cache:'no-store'});
      if(!res.ok) throw Error();
      data=await res.json();
      if(recording)replay=data;
    }
    if(!watching)return;
    frames=data.frames;
    showBody(data.body);
    $('connection').textContent=messages[data.status];
    $('source').textContent=(recording?'Recording '+recording:'Deployment log')+' · '+data.status;
    $('history').hidden=!frames.length;
    $('scrub').max=Math.max(0,frames.length-1);
    if(following)$('scrub').value=$('scrub').max;
    display(+$('scrub').value);
  }catch{
    if(watching){$('source').textContent='Unavailable';$('connection').textContent=recording?'Recording missing or changed. Return to the workbench to select another.':messages.offline;}
  }finally{polling=false}
}
function switchView(on){
  if(watching===on)return;
  watching=on;play(false);following=true;frames=[];
  $('preview').setAttribute('aria-pressed',String(!on));$('watch').setAttribute('aria-pressed',String(on));
  $('editor').hidden=$('controls').hidden=on;$('monitor').hidden=!on;$('history').hidden=true;
  $('source').textContent=on?'Reading deployment log…':'Preview · no device';
  display(0);
  if(on)poll();else build();
}
$('watch').onclick=()=>switchView(true);
$('preview').onclick=()=>switchView(false);
$('scrub').oninput=()=>{following=false;display(+$('scrub').value)};
$('follow').onclick=()=>{following=true;poll()};
setInterval(()=>{if(running&&$('pilot').hidden)advance()},100);
if(!recording)setInterval(poll,150);
if(recording)switchView(true);else build();
