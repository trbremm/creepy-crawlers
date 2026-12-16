'use strict';
const $=id=>document.getElementById(id);
for(let n=10;n>=1;n--) $('limit').add(new Option(String(n),n));
for(const [id,name,model,brain,url] of [
  ['yin','Yin','BOLT','Spark','/bolt#t1'],['yang','Yang','SPRK+','Motion memory','/sprk']
]){
  document.querySelector('.bodies').insertAdjacentHTML('beforeend',`
    <article><div class="head"><h2>${name}</h2><small>${model}</small></div>
    <a href="${url}">${brain} ↗</a>
    <canvas id="${id}" width="380" height="250" aria-label="${name} command dial"></canvas>
    <div class="keys"><button class="start" data-target="${id}" disabled>Start ${name}</button>
    <button class="stop" data-target="${id}">Stop ${name}</button></div>
    <output class="details" id="${id}Data">Waiting for samples</output></article>`);
}
function draw(id,r,active){
  const c=$(id).getContext('2d');
  c.fillStyle='#f6eddc'; c.fillRect(0,0,380,250);
  c.save(); c.translate(190,122);
  const color=id==='yin'?'#9b4827':'#245d52';
  c.strokeStyle='#967252'; c.lineWidth=2;
  for(let i=0;i<36;i++){
    c.beginPath(); c.moveTo(0,-110); c.lineTo(0,i%9===0?-90:-103); c.stroke();
    c.rotate(Math.PI/18);
  }
  c.beginPath(); c.arc(0,0,96,0,Math.PI*2); c.stroke();
  if(r){
    c.save(); c.rotate(r.heading*Math.PI/180);
    c.fillStyle=color;c.beginPath();c.moveTo(0,-110);c.lineTo(-13,-76);c.lineTo(13,-76);c.fill();c.restore();
  }
  c.textAlign='center'; c.fillStyle=color; c.font='46px Georgia';
  c.fillText(r?r.speed.toFixed(1):'–',0,6);
  c.font='19px system-ui'; c.fillText('cm/s',0,37); c.restore();
  $(id+'Data').textContent=r?
    (active?r.mode:'Last reading')+' · '+r.t+' s · '+r.heading+'° · Motor '+r.motor+' · Peak '+r.peak:
    active?'Connecting…':'Waiting for samples';
}
let legacyLease=null,state,pending=false,seq=0,timer;
function paint(s){
  state=s;
  if(!s?.active) legacyLease=null;
  $('runMode').textContent=s?.continuous?'Continuous · Press Stop to end a run.':
    s?'Older server · 1.8 s timed run · 20 cm cutoff. Keep this page open.':'Viewer only';
  $('runHelp').hidden=!s?.continuous;
  $('state').textContent=s?.status || 'Viewer only · Open the control server';
  for(const el of document.querySelectorAll('.start,select')) el.disabled=!s||s.active||pending;
  for(const id of ['yin','yang']) draw(id,s?.readings[id],s?.active&&s.selected.includes(id)&&!s.stopped.includes(id));
}
async function send(data){
  const response=await fetch('/pair/state',data?{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify(data),keepalive:data.op==='stop',signal:AbortSignal.timeout(1400)}:
    {signal:AbortSignal.timeout(1600)});
  if(!response.ok) throw Error(response.status===409?'Bluetooth busy · Finish the current session':'Command unconfirmed · Check the balls');
  return response.json();
}
async function update(data){
  clearTimeout(timer);
  const n=++seq;
  if(data?.op==='start'){
    pending=true;
    paint(state);
    $('state').textContent='Starting…';
  }
  try{
    const s=await send(data);
    if(n!==seq)return;
    pending=false;
    if(s?.lease)legacyLease=s.lease;
    paint(s);
  }catch(e){
    if(n!==seq)return;
    pending=false;
    $('state').textContent=e.message;
    for(const el of document.querySelectorAll('.start'))el.disabled=true;
  }finally{
    if(n===seq)timer=setTimeout(()=>update(legacyLease?{op:"pulse",lease:legacyLease}:null),state?.active?250:700);
  }
}
function stop(target){
  update({op:'stop',target});
}
for(const btn of document.querySelectorAll('.start'))btn.onclick=()=>{
  if(state&&!pending&&!state.active)update({op:'start',target:btn.dataset.target,ticket:state.ticket,
      limit:Number($('limit').value),...(state.continuous?{}:{seconds:1.8})});
};
for(const btn of document.querySelectorAll('.stop'))btn.onclick=()=>stop(btn.dataset.target);
update();

function leaveLegacy(){
  if(!state?.continuous && (legacyLease||pending))stop('both');
}
addEventListener('pagehide',leaveLegacy);
document.addEventListener('visibilitychange',()=>{if(document.hidden)leaveLegacy();});
