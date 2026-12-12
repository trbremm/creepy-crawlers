import {experiment} from './moving-eye.js';
import {checkEye} from '../pillbug/lamina.mjs';
import {reference} from '../pillbug/lamina-weights.mjs';

const $=id=>document.getElementById(id);
const arena=$('scene'),ink=Pyro.kit(arena.getContext('2d')),dial=Pyro.kit($('compass').getContext('2d'));
const blue='#195777',amber='#a84215';
const deg=a=>Math.round((a*180/Math.PI+360)%360)%360+'°';
let lamp=[1.49,.42],run,paused=matchMedia('(prefers-reduced-motion: reduce)').matches;
let debt=0,last=performance.now();

function restart(){
  const ref=$('reference').value;
  run=experiment(BoltTwin,BoltSensors,{lamp,mode:$('mode').value,
    magnet:ref==='magnet',offset:ref==='quarter'?90:0});
  debt=0;
  render();
}
function render(){
  const {ball,pilot,trail,energy}=run;
  const [x,y]=ball.pos.map(v=>480*v),[lx,ly]=lamp.map(v=>480*v);
  ink.ground(960,720,3);
  const c=ink.ctx,glow=c.createRadialGradient(lx,ly,0,lx,ly,260);
  glow.addColorStop(0,'#fffade');glow.addColorStop(.4,'#ffc54070');glow.addColorStop(1,'#ffb83b00');
  c.fillStyle=glow;c.fillRect(0,0,960,720);
  for(let i=1;i<8;i++)ink.seg(i*120,0,i*120,720,{a:.09,ends:false});
  for(let i=1;i<6;i++)ink.seg(0,120*i,960,120*i,{a:.09,ends:false});
  if($('reference').value==='magnet'){
    const band=c.createLinearGradient(280,0,630,0);
    band.addColorStop(0,'#37688000');band.addColorStop(.5,'#37688040');band.addColorStop(1,'#37688000');
    c.fillStyle=band;c.fillRect(280,0,350,720);
  }
  for(const radius of [65,110,180])ink.circle(lx,ly,radius,{col:'#a766263f',w:2,wob:.003});
  ink.ball(lx,ly,18,{fill:'#fff6ce',w:2});
  for(let i=0;i<12;i++){
    const a=i*Math.PI/6,dx=Math.cos(a),dy=Math.sin(a);
    ink.seg(lx+dx*25,ly+dy*25,lx+dx*36,ly+dy*36,{col:amber,w:2.5});
  }
  ink.line(trail.map(q=>q.map(v=>v*480)),{col:'#195777aa',w:3});
  ink.circle(480,360,7,{col:blue,w:2});
  ink.ball(x,y,18,{fill:'#fff2d5',w:2.5});
  ink.circle(x,y,13,{col:blue,w:3});
  ink.arrow(x,y,x+40*Math.cos(ball.th),y+40*Math.sin(ball.th),{col:blue,w:3});
  ink.label('25 cm',20,697,{size:21});
  ink.seg(20,663,140,663,{w:2});
  dial.ground(520,296,7);
  const centre=[260,148];
  const tip=(a,r)=>[260+r*Math.cos(a),148+r*Math.sin(a)];
  dial.circle(...centre,113,{w:2,a:.45});
  for(let i=0;i<24;i++)dial.seg(...tip(i*Math.PI/12,103),...tip(i*Math.PI/12,114),{a:.55,ends:false});
  dial.label('0°',392,155,{size:26});
  for(const {angle,value} of pilot.axes){
    dial.seg(...tip(angle,-100),...tip(angle,100),{a:.28,w:2});
    if(Math.abs(value)>.001)dial.arrow(...centre,...tip(angle,96*Math.tanh(7*value)),{col:blue,w:5,head:12});
  }
  const estimate=pilot.axes.length===2?pilot.scans.at(-1)?.bearing:null;
  if(estimate!=null)dial.arrow(...centre,...tip(estimate,118),{col:amber,w:6,head:16});
  dial.ball(...centre,6);
  $('bearing').textContent=estimate!=null?'Bearing '+deg(estimate):pilot.done?'No estimate':'Collecting light';
  $('axes').replaceChildren(...pilot.axes.map(({front,back},i)=>{
    const row=document.createElement('div');
    row.textContent='Sweep '+(i+1)+' · '+Math.round(front)+' ahead / '+Math.round(back)+' behind';
    return row;
  }));
  $('count').textContent=pilot.scans.length+' completed';
  $('stage').textContent=pilot.stage;
  $('time').textContent=run.time.toFixed(1)+' s';
  $('miss').textContent=Math.round(run.miss*100)+' cm away';
  $('energy').textContent=energy.driveJoules.toFixed(1)+' J drive';
  $('lux').textContent=pilot.lux==null?'Reading…':Math.round(pilot.lux)+' lux';
  $('heading').textContent=pilot.heading==null?'':'Heading '+deg(pilot.heading);
  $('pause').textContent=run.done?'Again':paused?'Play':'Pause';
}
function tick(now){
  if(!paused&&!run.done){
    debt+=Math.min(.1,(now-last)/1000)*Number($('speed').value);
    while(debt>=BoltTwin.dt&&!run.done){run.step();debt-=BoltTwin.dt;}
    render();
  }
  last=now;
  requestAnimationFrame(tick);
}
$('pause').onclick=()=>{
  if(run.done){paused=false;restart();}
  else{paused=!paused;render();}
};
$('reset').onclick=restart;
$('mode').onchange=$('reference').onchange=restart;
$('new').onclick=()=>{
  const a=Math.random()*2*Math.PI;
  lamp=[1+.57*Math.cos(a),.75+.57*Math.sin(a)];
  restart();
};
arena.onclick=e=>{
  const r=arena.getBoundingClientRect();
  lamp=[2*(e.clientX-r.left)/r.width,1.5*(e.clientY-r.top)/r.height];
  restart();
};
if(!checkEye(reference))throw Error('Folded eye reference mismatch');
restart();
requestAnimationFrame(tick);
