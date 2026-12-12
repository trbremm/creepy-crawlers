import { centerMotor } from './center-motor.js';
import { targetTolerance } from './target.js';
import { Runner, patch, onIce } from './course.js';
import experience from './experience-school.js';
import { approachScene, practiceOnce, randomStream } from './experience.js';

const banks={fresh:[0,0],ahead:experience.memories.ahead.slice(),behind:experience.memories.behind.slice()};
const practiceCount={ahead:0,behind:0};
const baselines={ahead:0,behind:0};
let practicing=false;

const $ = id=>document.getElementById(id);
const ports = {anticipate:true, ...BoltTwin, SensorRig:BoltSensors.SensorRig, MotorVolume:BoltMotorVolume.MotorVolume,
  weights:centerMotor(BoltMotorWeights.find(m=>m.recurrent && m.relief && m.seed===11))};
let pilots, course, running=false, last=0, debt=0, frame;
const storageKey='bolt.drive-and-practice.v1';
let savedResponse=[1,1],lastSavedAt=0, storageAvailable=true;
const validPair=(v,min,max)=>Array.isArray(v)&&v.length===2&&v.every(n=>Number.isFinite(n)&&n>=min&&n<=max);
try{
  const saved=JSON.parse(localStorage.getItem(storageKey));
  if(saved){
    if(validPair(saved.response,0.45,1.3))savedResponse=saved.response;
    for(const side of ['ahead','behind']){
      if(saved.centerPractice && validPair(saved.banks?.[side],-0.3,0.3))banks[side]=saved.banks[side];
      if(saved.centerPractice && Number.isFinite(saved.baselines?.[side]))baselines[side]=saved.baselines[side];
      if(saved.centerPractice && Number.isSafeInteger(saved.count?.[side])&&saved.count[side]>=0)practiceCount[side]=saved.count[side];
    }
    if(['balanced','left','right'].includes(saved.body))$('drive-body').value=saved.body;
    if(['learn','freeze','off'].includes(saved.mode))$('drive-mode').value=saved.mode;
    if(saved.history==='auto'||Object.hasOwn(banks,saved.history))$('history').value=saved.history;
  }
}catch{ /* Missing or unreadable storage starts a fresh session. */ }
function save(){
  if(!pilots)return;
  savedResponse=pilots[0].tuner.response.slice();
  try{
    localStorage.setItem(storageKey,JSON.stringify({centerPractice:true,response:savedResponse,banks,baselines,count:practiceCount,
      body:$('drive-body').value,mode:$('drive-mode').value,history:$('history').value}));
  }catch{storageAvailable=false;}
  $('save-status').textContent=storageAvailable?'Training saved in this browser.':'Training retained for this session only.';
}
function configureDrive(){
  const body=$('drive-body').value;
  for(const pilot of pilots)pilot.bodyResponse=[body==='left'?0.65:1,body==='right'?0.65:1];
  pilots[0].calibrate=$('drive-mode').value!=='off';
  pilots[0].freezeCalibration=$('drive-mode').value==='freeze';
}
for(const id of ['drive-body','drive-mode'])$(id).onchange=()=>{configureDrive();save();draw();};
window.addEventListener('pagehide',save);
function message(text){$('status').textContent=text;}
function reset(){
  stop();
  if(pilots)save();
  pilots=[new Runner(ports,true,savedResponse),new Runner(ports,false)];
  configureDrive();
  applyHistory();
  course=[];debt=0;
  $('swap').setAttribute('aria-pressed','false');$('swap').textContent='Swap outcomes';
  $('run').textContent='Start run';$('run').disabled=true;message('Choose a target');draw();
}
function stop(){
  running=false;cancelAnimationFrame(frame);
}
function toggle(){
  if(running){stop();$('run').textContent='Resume';message('Paused');return;}
  if(pilots.every(p=>p.index===course.length))return;
  running=true;last=performance.now();$('run').textContent='Pause';message('Running');
  frame=requestAnimationFrame(tick);
}
function tick(now){
  if(!running)return;
  debt+=Math.min(0.1,(now-last)/1000);last=now;
  while(debt>=ports.dt){
    for(const pilot of pilots){
      const before=pilot.index;
      pilot.step(course);
      if(before!==pilot.index)message((pilot===pilots[0]?'Memory pilot':'Ghost')+
        (pilot.index===course.length?' finished in '+pilot.time.toFixed(2)+' s':' cleared beacon '+pilot.index));
    }
    debt-=ports.dt;
  }
  draw();
  if(now-lastSavedAt>=1000){save();lastSavedAt=now;}
  if(pilots.every(p=>p.index===course.length)){
    stop();$('run').disabled=true;$('run').textContent='Start run';message('Both arrived. Choose another target.');
  }else frame=requestAnimationFrame(tick);
}

function board(){
  const canvas=$('arena'),ctx=canvas.getContext('2d'), w=canvas.width,h=canvas.height,scale=w/ports.arena.width;
  const px=pos=>pos.map(v=>v*scale);
  const circle=(x,y,r)=>{ctx.beginPath();ctx.arc(x,y,r,0,Math.PI*2);};
  ctx.fillStyle='#efe3c9';ctx.fillRect(0,0,w,h);
  ctx.strokeStyle='#decfb2';ctx.lineWidth=1;
  for(let x=0;x<w;x+=scale/4){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,h);ctx.stroke();}
  for(let y=0;y<h;y+=scale/4){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();}
  ctx.save();ctx.beginPath();ctx.ellipse(patch.x*scale,patch.y*scale,patch.rx*scale,patch.ry*scale,0,0,Math.PI*2);
  ctx.fillStyle='#c2d5ce';ctx.fill();ctx.clip();ctx.strokeStyle='#9fbab2';ctx.lineWidth=2;
  for(let x=-h;x<w;x+=13){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x+h,h);ctx.stroke();}ctx.restore();
  ctx.beginPath();course.forEach((g,i)=>{const [x,y]=px(g);if(i)ctx.lineTo(x,y);else ctx.moveTo(x,y);});
  ctx.strokeStyle='#938575';ctx.setLineDash([4,8]);ctx.stroke();ctx.setLineDash([]);
  for(const [i,g] of course.entries()){
    const [x,y]=px(g),active=pilots.some(p=>i===p.index),cleared=pilots.every(p=>i<p.index);
    const r=targetTolerance*scale;
    circle(x,y,r);ctx.fillStyle=active?'#ffde8dbb':cleared?'#56786d':'#e6d9bf';ctx.fill();
    ctx.strokeStyle=active?'#aa5729':'#918371';ctx.lineWidth=active?3:1.5;ctx.stroke();
    ctx.fillStyle=cleared?'#fff5df':'#503b26';ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.font='bold 20px system-ui';ctx.fillText(String(i+1),x,y-r-10);
  }
  for(const [i,p] of pilots.entries()){
    const ghost=i===1;
    const tone=ghost?'#395774':'#296558';
    ctx.save();
    ctx.strokeStyle=tone;ctx.lineWidth=ghost?2:3;
    if(ghost){ctx.globalAlpha=.8;ctx.setLineDash([6,5]);}
    ctx.beginPath();for(const [j,pos] of p.path.entries()){const [x,y]=px(pos);if(j)ctx.lineTo(x,y);else ctx.moveTo(x,y);}
    ctx.stroke();ctx.restore();
  }
  for(const [i,p] of pilots.entries()){
    const ghost=i===1,name=ghost?'baseline':'auto';
    const [x,y]=px(p.ball.pos),r=ports.arena.radius*scale;
    ctx.save();ctx.translate(x,y);ctx.rotate(p.ball.th);
    if(ghost){
      ctx.globalAlpha=.82;ctx.strokeStyle='#395774';ctx.lineWidth=2;
      circle(0,0,r+3);ctx.stroke();
      ctx.beginPath();ctx.moveTo(r+3,-2);ctx.lineTo(r+9,0);ctx.lineTo(r+3,2);ctx.stroke();
    }else{
      const paint=ctx.createRadialGradient(-r*.35,-r*.45,0,0,0,r);
      paint.addColorStop(0,'#fffbee');paint.addColorStop(.55,'#8bb2a0');paint.addColorStop(1,'#296558');
      circle(0,0,r);ctx.fillStyle=paint;ctx.fill();ctx.strokeStyle='#44382c';ctx.stroke();
      ctx.fillStyle='#296558';ctx.beginPath();ctx.moveTo(r*2,0);ctx.lineTo(r*.8,-4);ctx.lineTo(r*.8,4);ctx.fill();
    }
    ctx.restore();
  $(name+'-count').textContent=p.index+' / '+course.length;
  $(name+'-stats').textContent=p.time.toFixed(1)+' s Â· '+(!course.length?'Ready':p.wait?'Wall reset':p.index===course.length?'Finished':onIce(p.ball.pos)?'Low grip':'Firm floor')+
    ' Â· Motors '+p.applied.join(' / ');
  }
}
function draw(){
  $('calibration').textContent='Learned response Â· Left '+Math.round(100*pilots[0].tuner.response[0])+'% Â· Right '+Math.round(100*pilots[0].tuner.response[1])+'%';
  board();
  const r=pilots[0].recall,sum=r.activity[0]+r.activity[1];
  const percent=sum?Math.round(100*r.activity[0]/sum):50;
  $('bar').style.width=percent+'%';
  $('firm').textContent='Firm '+(sum?percent+'%':'â€”');$('slick').textContent='Slick '+(sum?(100-percent)+'%':'â€”');
  const pilot=pilots[0];
  const automatic=$('history').value==='auto';
  const finished=course.length>0&&pilot.index===course.length;
  const active=automatic ? (pilot.approachSide==='ahead' ? 'ahead' : 'fresh') : $('history').value;
  $('writes').textContent=automatic && (finished||pilot.approachGoal!==course[pilot.index]||!pilot.approachSide) ?
    'Memory is chosen from the first bearing to each target.' :
    (automatic ? (active==='ahead' ? 'Ahead · ' : 'Behind · ') : '')+
      'Approach writes '+banks[active].map(v=>(v*100).toFixed(2)+' cm').join(' / ');
  $('signal').textContent=r.write===undefined?'Waiting for motion.':
    (r.cue==null?'Awaiting acceleration':r.cue.toFixed(2)+' m/sÂ² forward')+' Â· Recall '+(r.write>=0?'+':'')+(100*r.write).toFixed(1)+' cm along heading';
}
function applyHistory(){
  const bank=$('history').value;
  pilots[0].frontHistory=bank==='auto'?banks.ahead:null;
  pilots[0].acquired=banks[bank==='auto'?'fresh':bank];
  $('practice').disabled=practicing || bank==='fresh' || bank==='auto';
}
$('history').onchange=()=>{applyHistory();save();draw();};
$('practice').onclick=async()=>{
  const side=$('history').value;
  if(practicing || side==='fresh' || side==='auto')return;
  practicing=true;applyHistory();
  try{
    const random=randomStream(2101+practiceCount[side]++);
    let writes=banks[side].slice();
    for(let i=0;i<16;i++){
      $('practice-status').textContent='Practicing targets '+side+' ('+(i+1)+' / 16)';
      await new Promise(resolve=>setTimeout(resolve,0));
      const next=practiceOnce(ports,approachScene(random,side),writes,baselines[side],random,experience.school);
      writes=next.writes;baselines[side]=next.baseline;
    }
    banks[side]=writes;
    save();
    $('practice-status').textContent='Updated the '+side+' history from 16 individual approaches.';
  }finally{practicing=false;applyHistory();draw();}
};
$('run').onclick=toggle;$('reset').onclick=reset;
$('swap').onclick=()=>{
  const p=pilots[0];p.swap=!p.swap;
  $('swap').setAttribute('aria-pressed',String(p.swap));$('swap').textContent=p.swap?'Restore outcomes':'Swap outcomes';
};
$('arena').onclick=e=>{
  const bounds=e.currentTarget.getBoundingClientRect();
  const inside=(v,limit)=>Math.max(ports.arena.radius,Math.min(limit-ports.arena.radius,v));
  course.push([inside((e.clientX-bounds.left)/bounds.width*2,2),inside((e.clientY-bounds.top)/bounds.height*1.5,1.5)]);
  const idle=$('run').disabled;
  $('run').disabled=false;
  if(idle)toggle();
  draw();message('Target '+course.length+' placed');
};
window.addEventListener('blur',()=>{if(running)toggle();});
reset();
