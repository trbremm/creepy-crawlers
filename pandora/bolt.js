import * as engine from '/engine.mjs';
import {createBrain} from '/brain.mjs';

const $=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d');
ctx.scale(2,2);
const P=Pyro.kit(ctx);
const label=(s,x,y,size=19)=>P.label(s,x,y,{align:'center',size,bold:true});
const cm=x=>Math.round(x*100)+' cm';
const goals={patrol:'Patrol',reach:'Cross and stop',return:'Out and home'};
let watching=false, running=false, board, step, frames=[], x=0, velocity=0, generation=0, following=true;
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
function draw(row,history){
  P.ground(720,360,32);
  if(!row){label('Waiting for observations',360,174,26);return}
  const {cells,settings:s,reverse,done,tick}=row.mind;
  const n=cells.length;
  const pts=cells.map((_,i)=>[162+90*Math.sin(i*Math.PI*2/n),139-90*Math.cos(i*Math.PI*2/n)]);
  P.circle(162,139,125,{a:.42});
  for(let i=0;i<n;i++){
    const [a,b]=pts[i], [c,d]=pts[(i+1)%n];
    P.tube([[a,b],[c,d]],5,{seed:i});
    P.arrow(a*.6+c*.4,b*.6+d*.4,a*.4+c*.6,b*.4+d*.6,{w:1.6});
  }
  cells.forEach((v,i)=>{
    const [a,b]=pts[i];
    if(v) P.smudge(a,b,37,37,{a:.6,tint:v>0?'ember':'ash'});
    P.ball(a,b,18,{wash:Pyro.tint(v<0?'ash':'ember',v?.76:.06),seed:i+2});
    if(i===0) P.circle(a,b,23,{w:2});
    if(v) label(v>0?'+':'−',a,b+8,26);
    else P.knot(a,b,3);
  });
  label(tick?'Beat':'Clock',162,137,23);
  label(n*2+' frames',162,162,16);
  label('Direction memory',493,38,21);
  const dir=reverse?-1:1;
  P.arrow(492-dir*67,86,492+dir*67,86,{w:3});
  P.ball(492,86,25,{wash:Pyro.tint(done?'ash':'ochre',.4)});
  P.knot(492+dir*10,82,3);
  label(done?'Brake latched':reverse?'Back to start':'Outward',492,136,21);
  label('Recent requests',493,177,19);
  for(let i=0;i<20;i++){
    const a=341+i*16, v=history[history.length-20+i]?.left;
    P.knot(a,214,1.8);
    if(v)P.ball(a,214-Math.sign(v)*16,6,{wash:Pyro.tint(v>0?'ember':'ash',.8)});
  }
  P.seg(42,294,678,294,{w:2});
  const project=z=>360+Math.max(-.6,Math.min(.6,z))*520;
  for(let i=-6;i<=6;i++)P.seg(360+i*52,294,360+i*52,302);
  for(const z of [s.goal==='patrol'?-s.distance/100:0,s.distance/100]){
    const a=project(z);
    P.seg(a,257,a,307,{w:2});P.knot(a,257,4);label(cm(z),a,332,17);
  }
  const pos=project(row.x);
  P.smudge(pos,293,25,6,{a:.45});
  P.ball(pos,275,18,{wash:Pyro.tint('ochre',.4)});
  P.circle(pos,275,13,{a:.6});
  P.knot(pos+dir*7,273,3);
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
  invalid:'Cannot read this session. Use a direct deployment log with the Pandora controller.',
  receiving:'Receiving frames from the selected deployment log.',
  stale:'No recent frames. The last observation is frozen.',
  ended:'Host logged a stop request. The display shows recorded frames, not current motion.',
  offline:'Pandora is unreachable. The display is frozen.'
};
let polling=false;
async function poll(){
  if(!watching || polling)return;
  polling=true;
  try{
    const res=await fetch('/bolt/trace',{cache:'no-store'});
    if(!res.ok) throw Error();
    const data=await res.json();
    if(!watching)return;
    frames=data.frames;
    $('connection').textContent=messages[data.status];
    $('source').textContent='Deployment log · '+data.status;
    $('history').hidden=!frames.length;
    $('scrub').max=Math.max(0,frames.length-1);
    if(following)$('scrub').value=$('scrub').max;
    display(+$('scrub').value);
  }catch{
    if(watching){$('source').textContent='Disconnected';$('connection').textContent=messages.offline;}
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
setInterval(()=>{if(running)advance()},100);
setInterval(poll,150);
build();
