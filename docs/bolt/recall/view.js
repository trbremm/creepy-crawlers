import data from './data.js';
import { makeSockets, sigmoid, step } from './core.js';
import { arena } from './arena.js';

const byId=id=>document.getElementById(id);
const scene=byId('scene'), mode=byId('mode'), seed=byId('seed'), slider=byId('time');
const canvas=byId('diagram'), ctx=canvas.getContext('2d');
const ink='#36281e', firm='#386753', slick='#a64c27', faint='#b8a78c';
let custom=[[null,null]], cursor=4, swapAt=null, timer=null, display;
const signed=(n,d=0)=>(n>0?'+':'')+n.toFixed(d);
function frames() {
  return scene.value==='custom'?custom:data[seed.value].scenarios[scene.value];
}

function calculate() {
  const d=data[seed.value], seq=frames(), sockets=makeSockets(d.router), states=[0,0];
  const keys=scene.value==='school'?d.schoolKeys:d.records.map(r=>r[0]);
  const outcomes=d.records.map(r=>r[1]);
  const model=BoltMotorWeights.find(m=>m.seed===Number(seed.value)&&m.recurrent&&m.relief);
  const controllers=[0,1].map(()=>new BoltMotorVolume.MotorVolume(model,{delay:[60,40]}));
  const pose={pos:[0,0],th:0,velocity:[0.18,0],yawRate:0};
  const previous=[[160,160],[160,160]];
  let row;
  for(let t=0;t<=cursor;t++){
    const [cue,truth]=seq[t];
    const activity=sockets(keys.map((key,i)=>{
      states[i]=step(d[mode.value],key,cue,mode.value==='temporal'?states[i]:0).state;
      return sigmoid(states[i]);
    }));
    const swapped=swapAt!==null&&t>=swapAt;
    const rings=[arena(activity,outcomes,[true,true]),
      arena(activity,swapped?outcomes.slice().reverse():outcomes,[true,true])];
    controllers.forEach((motor,i)=>{previous[i]=motor.step(pose,rings[i].goal,previous[i]);});
    row={cue,truth,activity,swapped,ring:rings[1],power:previous[1],original:previous[0]};
  }
  return row;
}

window.addEventListener('davinci-redraw', () => draw());
function draw() {
  if(!display)return;
  const {activity,ring}=display, w=canvas.clientWidth,h=canvas.clientHeight, ratio=devicePixelRatio||1;
  canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);
  ctx.setTransform(ratio,0,0,ratio,0,0);
  const small=w<500, root=w*.08, mid=w*.40, end=w*.79, y=h*.53, radius=Math.min(w*.135,h*.23);
  function label(txt,x,y,color,size,weight=500){
    ctx.fillStyle=color;ctx.font=weight+' '+size+'px system-ui';ctx.textAlign='center';ctx.fillText(txt,x,y);
  }
  function dot(x,y,r,color){ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fillStyle=color;ctx.fill();}
  const total=activity[0]+activity[1];
  activity.forEach((a,i)=>{
    const yy=h*(i?.76:.27),col=i?slick:firm;
    ctx.beginPath();ctx.moveTo(root,y);ctx.bezierCurveTo(w*.18,y,w*.18,yy,mid,yy);
    ctx.bezierCurveTo(w*.62,yy,w*.59,y,end-radius,y);
    ctx.strokeStyle=col;ctx.lineWidth=1+5*a;ctx.globalAlpha=.35+.65*a;ctx.stroke();ctx.globalAlpha=1;
    dot(mid,yy,5+a*5,col);
    label((i?'Slick':'Firm')+' memory',mid,yy-15,ink,small?12:16,650);
    label(Math.round(100*a/total)+'%  ·  '+signed(ring.contributions[i],2)+' m',mid,yy+27,col,small?11:14);
  });
  dot(root,y,5,ink);label('Cue',root,y+23,ink,small?11:14);
  ctx.beginPath();ctx.arc(end,y,radius,0,2*Math.PI);ctx.strokeStyle=faint;ctx.lineWidth=1.5;ctx.stroke();
  for(let i=0;i<12;i++){
    const a=2*Math.PI*i/12;
    dot(end+Math.cos(a)*radius,y+Math.sin(a)*radius,2.4,ink);
  }
  const v=ring.goal[0], dx=Math.max(-1,Math.min(1,v/.36))*radius, tip=end+dx;
  ctx.beginPath();ctx.moveTo(end,y);ctx.lineTo(tip,y);ctx.lineWidth=4;ctx.strokeStyle=ink;ctx.stroke();
  if(Math.abs(dx)>5){ctx.beginPath();ctx.moveTo(tip,y);ctx.lineTo(tip-7*Math.sign(dx),y-4);ctx.lineTo(tip-7*Math.sign(dx),y+4);ctx.closePath();ctx.fillStyle=ink;ctx.fill();}
  dot(end,y,3,ink);label('Signals arena',end,y-radius-17,ink,small?12:16,650);
  label('back  /  forward',end,y+radius+20,ink,small?10:13);
  canvas.setAttribute('aria-label','Firm memory '+Math.round(100*activity[0]/total)+' percent, slick memory '+Math.round(100*activity[1]/total)+' percent. Arena goal '+v.toFixed(3)+' metres.');
}
function render(){
  const seq=frames();cursor=Math.min(cursor,seq.length-1);
  display=calculate();const r=display;
  slider.max=seq.length-1;slider.value=cursor;
  byId('tick').textContent=(cursor+1)+' / '+seq.length;
  byId('acc').textContent=r.cue===null?'Missing':r.cue.toFixed(2)+' m/s²';
  byId('goal').textContent=signed(r.ring.goal[0],3)+' m';
  byId('power').textContent=r.power.map(n=>signed(n)).join(' / ');
  byId('context').textContent=scene.value==='custom'?'Manual input.':r.truth===null?'Waiting for the first cue.':
    (r.truth===0?'Firm':'Slick')+(scene.value==='school'?' episode.':' floor at acquisition.');
  byId('effect').textContent=swapAt===null?'':r.swapped?'Original motor power '+r.original.join(' / ')+'.':'Swap starts at tick '+(swapAt+1)+'.';
  byId('swap').setAttribute('aria-pressed',String(swapAt!==null));
  byId('swap').textContent=swapAt===null?'Swap outcomes here':'Restore outcomes';
  byId('next').disabled=cursor===seq.length-1;
  byId('play').disabled=seq.length<2;
  byId('custom').hidden=scene.value!=='custom';
  draw();
}
function pause(){clearInterval(timer);timer=null;byId('play').textContent='Play';}
byId('play').onclick=()=>{
  if(timer!==null){pause();return;}
  if(cursor===frames().length-1)cursor=0;
  render();byId('play').textContent='Pause';
  timer=setInterval(()=>{cursor++;render();if(cursor===frames().length-1)pause();},320);
};
byId('next').onclick=()=>{pause();cursor++;render();};
slider.oninput=()=>{pause();cursor=Number(slider.value);render();};
byId('swap').onclick=()=>{pause();swapAt=swapAt===null?cursor:null;render();};
scene.onchange=()=>{pause();cursor=0;swapAt=null;render();};
mode.onchange=()=>{pause();render();};
seed.onchange=()=>{pause();cursor=0;swapAt=null;custom=[[null,null]];render();};
byId('clear').onclick=()=>{pause();custom=[[null,null]];cursor=0;swapAt=null;render();};
for(const button of document.querySelectorAll('[data-cue]'))button.onclick=()=>{
  pause();const i=button.dataset.cue;
  custom=custom.slice(0,cursor+1);
  if(swapAt!==null&&swapAt>cursor)swapAt=null;
  custom.push(i==='missing'?[null,null]:[data[seed.value].records[Number(i)][0],Number(i)]);
  cursor++;render();
};
new ResizeObserver(draw).observe(canvas);
render();
