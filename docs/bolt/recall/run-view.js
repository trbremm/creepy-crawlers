import { Runner, drive, gates, patch, onIce } from './course.js';

const $ = id=>document.getElementById(id);
const ports = {...BoltTwin, SensorRig:BoltSensors.SensorRig, MotorVolume:BoltMotorVolume.MotorVolume,
  weights:BoltMotorWeights.find(m=>m.recurrent && m.relief && m.seed===11)};
const keys={ArrowUp:'up',ArrowDown:'down',ArrowLeft:'left',ArrowRight:'right',
  w:'up',s:'down',a:'left',d:'right'};
const presses=new Map();
let pilots, course, running=false, last=0, debt=0, frame;
function message(text){$('status').textContent=text;}
function reset(){
  stop();
  pilots=[new Runner(ports,true),new Runner(ports,false)];
  course=gates.map(p=>p.slice());debt=0;
  $('swap').setAttribute('aria-pressed','false');$('swap').textContent='Swap outcomes';
  $('run').textContent='Start run';message('Ready');draw();
}
function stop(){
  running=false;cancelAnimationFrame(frame);presses.clear();
  document.querySelectorAll('.held').forEach(el=>el.classList.remove('held'));
}
function toggle(){
  if(running){stop();$('run').textContent='Resume';message('Paused');return;}
  if(pilots.every(p=>p.index===course.length))reset();
  running=true;last=performance.now();$('run').textContent='Pause';message('Running');
  frame=requestAnimationFrame(tick);
}
function tick(now){
  if(!running)return;
  debt+=Math.min(0.1,(now-last)/1000);last=now;
  const held=new Set(presses.values());
  const powers=drive(Number(held.has('up'))-Number(held.has('down')),Number(held.has('right'))-Number(held.has('left')));
  while(debt>=ports.dt){
    for(const pilot of pilots){
      const before=pilot.index;
      pilot.step(course,powers);
      if(before!==pilot.index)message((pilot.learned?'Memory pilot':'Your sphere')+
        (pilot.index===course.length?' finished in '+pilot.time.toFixed(2)+' s':' cleared beacon '+pilot.index));
    }
    debt-=ports.dt;
  }
  draw();
  if(pilots.every(p=>p.index===course.length)){
    stop();$('run').textContent='Run again';message('Both finished · Memory '+pilots[0].time.toFixed(2)+' s · You '+pilots[1].time.toFixed(2)+' s');
  }else frame=requestAnimationFrame(tick);
}

function board(name,p){
  const canvas=$(name),ctx=canvas.getContext('2d'), w=canvas.width,h=canvas.height,scale=w/ports.arena.width;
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
    const [x,y]=px(g),active=i===p.index;
    const r=active?0.105*scale:15;
    circle(x,y,r);ctx.fillStyle=active?'#ffde8dbb':i<p.index?'#56786d':'#e6d9bf';ctx.fill();
    ctx.strokeStyle=active?'#aa5729':'#918371';ctx.lineWidth=active?3:1.5;ctx.stroke();
    ctx.fillStyle=i<p.index?'#fff5df':'#503b26';ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.font='bold 20px system-ui';ctx.fillText(String(i+1),x,y);
  }
  const tone=p.learned?'#296558':'#a74d29';
  ctx.beginPath();for(const [i,pos] of p.path.entries()){const [x,y]=px(pos);if(i)ctx.lineTo(x,y);else ctx.moveTo(x,y);}
  ctx.lineWidth=3;ctx.strokeStyle=tone;ctx.stroke();
  const [x,y]=px(p.ball.pos),r=ports.arena.radius*scale;
  const paint=ctx.createRadialGradient(x-r*.35,y-r*.45,0,x,y,r);paint.addColorStop(0,'#fffbee');paint.addColorStop(.55,p.learned?'#8bb2a0':'#e5af78');paint.addColorStop(1,tone);
  circle(x,y,r);ctx.fillStyle=paint;ctx.fill();ctx.strokeStyle='#44382c';ctx.lineWidth=1.5;ctx.stroke();
  ctx.save();ctx.translate(x,y);ctx.rotate(p.ball.th);ctx.fillStyle=tone;
  ctx.beginPath();ctx.moveTo(r*2,0);ctx.lineTo(r*.8,-4);ctx.lineTo(r*.8,4);ctx.fill();ctx.restore();
  $(name+'-count').textContent=p.index+' / '+course.length;
  $(name+'-stats').textContent=p.time.toFixed(1)+' s · '+(p.wait?'Wall reset':p.index===course.length?'Finished':onIce(p.ball.pos)?'Low grip':'Firm floor')+
    ' · Motors '+p.applied.join(' / ');
}
function draw(){
  board('auto',pilots[0]);board('manual',pilots[1]);
  const r=pilots[0].recall,sum=r.activity[0]+r.activity[1];
  const percent=sum?Math.round(100*r.activity[0]/sum):50;
  $('bar').style.width=percent+'%';
  $('firm').textContent='Firm '+(sum?percent+'%':'—');$('slick').textContent='Slick '+(sum?(100-percent)+'%':'—');
  $('signal').textContent=r.write===undefined?'Waiting for motion.':
    (r.cue==null?'Awaiting acceleration':r.cue.toFixed(2)+' m/s² forward')+' · Recall '+(r.write>=0?'+':'')+(100*r.write).toFixed(1)+' cm along heading';
}
$('run').onclick=toggle;$('reset').onclick=reset;
$('swap').onclick=()=>{
  const p=pilots[0];p.swap=!p.swap;
  $('swap').setAttribute('aria-pressed',String(p.swap));$('swap').textContent=p.swap?'Restore outcomes':'Swap outcomes';
};
for(const [i,name] of ['auto','manual'].entries())$(name).onclick=e=>{
  const index=pilots[i].index;if(index>=course.length)return;
  const bounds=e.currentTarget.getBoundingClientRect();
  const inside=(v,limit)=>Math.max(.15,Math.min(limit-.15,v));
  course[index]=[inside((e.clientX-bounds.left)/bounds.width*2,2),inside((e.clientY-bounds.top)/bounds.height*1.5,1.5)];
  draw();message('Moved beacon '+(index+1)+' on both courses');
};
function press(id,direction){
  if(pilots[1].index===course.length)return;
  if(!running)toggle();
  presses.set(id,direction);
  document.querySelector('[data-key="'+direction+'"]').classList.add('held');
}
function release(id){
  const direction=presses.get(id);presses.delete(id);
  if(direction&&![...presses.values()].includes(direction))document.querySelector('[data-key="'+direction+'"]').classList.remove('held');
}
window.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey)return;
  const key=e.key.length===1?e.key.toLowerCase():e.key;
  if(keys[key]){e.preventDefault();if(!e.repeat)press('k'+e.code,keys[key]);}
});
window.addEventListener('keyup',e=>release('k'+e.code));
for(const button of document.querySelectorAll('[data-key]')){
  button.addEventListener('pointerdown',e=>{e.preventDefault();button.setPointerCapture(e.pointerId);press(e.pointerId,button.dataset.key);});
  button.addEventListener('lostpointercapture',e=>release(e.pointerId));
}
window.addEventListener('blur',()=>{if(running)toggle();});
reset();
