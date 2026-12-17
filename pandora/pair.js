'use strict';
const $=id=>document.getElementById(id);
const slider=$('limit');
let editing=false;
function showCap(){
  $('cap').textContent=slider.value+' / '+slider.max;
}
slider.oninput=()=>{editing=true;showCap();};
slider.onchange=()=>{
  editing=false;
  if(state?.active) update({op:'cap',ticket:state.ticket,limit:Number(slider.value)});
};
slider.onblur=()=>{editing=false;};
for(const [id,name,model,brain,url] of [
  ['yin','Yin','BOLT','Spark','/bolt#t1'],['yang','Yang','SPRK+','Motion memory','/sprk']
]){
  document.querySelector('.bodies').insertAdjacentHTML('beforeend',`
    <article><div class="head"><h2>${name}</h2><small><a href="${url}">${model} ↗</a></small></div>
    <label class="brain">Brain<select id="${id}Brain" aria-label="${name} brain" disabled>
      <option>${brain}</option></select></label>
    <span class="note" id="${id}Note"></span>
    <div class="plot">
      <canvas id="${id}" aria-label="${name} estimated trajectory"></canvas>
      <div class="stats">
        <div><span><b id="${id}Speed">–</b> cm/s</span><span id="${id}Time">–</span></div>
        <div><span id="${id}Dist">–</span><span id="${id}Motor">Motor –</span></div>
      </div>
    </div>
    <div class="keys"><button class="start" data-target="${id}" disabled>Start ${name}</button>
    <button class="stop" data-target="${id}">Stop ${name}</button></div>
    <output class="details" id="${id}Data">Waiting for samples</output></article>`);
}
function draw(id,r,active){
  const el=$(id), w=el.clientWidth, h=el.clientHeight;
  const ratio=Math.min(3,devicePixelRatio||1);
  el.width=Math.round(w*ratio);el.height=Math.round(h*ratio);
  const c=el.getContext('2d');
  c.scale(ratio,ratio);
  const color=id==='yin'?'#9b4827':'#245d52';
  const points=r?.path?.length?r.path:[[0,0]];
  const xs=points.map(p=>-p[1]),ys=points.map(p=>-p[0]);
  const dx=Math.max(...xs)-Math.min(...xs),dy=Math.max(...ys)-Math.min(...ys);
  const scale=Math.min((w-46)/Math.max(20,dx),(h-128)/Math.max(20,dy));
  if(scale<=0)return;
  const ox=w/2-(Math.min(...xs)+dx/2)*scale, oy=h/2-(Math.min(...ys)+dy/2)*scale;
  const grid=5*Math.pow(2,Math.ceil(Math.log2(30/(5*scale))));
  c.strokeStyle='#dfcfb4';c.lineWidth=1;c.beginPath();
  for(let x=ox%(grid*scale);x<w;x+=grid*scale){c.moveTo(x,0);c.lineTo(x,h);}
  for(let y=oy%(grid*scale);y<h;y+=grid*scale){c.moveTo(0,y);c.lineTo(w,y);}
  c.stroke();
  c.fillStyle='#775e43';c.font='11px system-ui';
  c.fillText(grid+' cm / square',9,w<260?43:56);
  c.beginPath();c.arc(ox,oy,5,0,Math.PI*2);c.fill();
  c.lineWidth=3;c.strokeStyle=color;c.lineJoin='round';c.beginPath();
  points.forEach((p,i)=>c.lineTo(ox+xs[i]*scale,oy+ys[i]*scale));
  c.stroke();
  c.translate(ox+xs.at(-1)*scale,oy+ys.at(-1)*scale);
  c.beginPath();c.arc(0,0,9,0,Math.PI*2);c.fillStyle='#fff9e9';c.fill();c.stroke();
  if(r){
    c.rotate(r.heading*Math.PI/180);
    c.fillStyle=color;c.beginPath();c.moveTo(0,-19);c.lineTo(-5,3);c.lineTo(5,3);c.fill();
  }
  $(id+'Speed').textContent=r?r.speed.toFixed(1):'–';
  $(id+'Time').textContent=r?r.t.toFixed(1)+' s':'–';
  $(id+'Dist').textContent=r?.distance!=null?r.distance.toFixed(1)+' cm':'– cm';
  $(id+'Motor').textContent='Motor '+(r?.motor??'–');
  $(id+'Data').textContent=r?
    (active?r.mode:'Last reading')+' · '+r.heading+'° · Peak '+r.peak:
    active?'Connecting…':'Waiting for samples';
}
let legacyLease=null,state,pending=false,seq=0,timer;
for(const id of ['yin','yang']){
  $(id+'Brain').onchange=e=>{
    if(state&&!pending&&!state.active)update({op:'brain',target:id,brain:e.target.value,ticket:state.ticket});
  };
}
function paint(s){
  const wasActive=state?.active;
  state=s;
  slider.max=s?.maxLimit??10;
  slider.min=s?.maxLimit?0:1;
  slider.disabled=!s||pending||Boolean(s.active&&!s.maxLimit);
  if(!editing&&(s?.active||wasActive))slider.value=s.limit;
  showCap();
  if(!s?.active) legacyLease=null;
  $('runMode').textContent=s?.continuous?'Continuous · Press Stop to end a run.':
    s?'Older server · 1.8 s timed run · 20 cm cutoff. Keep this page open.':'Viewer only';
  if(s && !s.maxLimit){
    $('runMode').textContent='Server update pending · Cap 1–10 before Start. Live trails need a restart.';
  }
  $('runHelp').hidden=!s?.continuous;
  $('state').textContent=s?.status || 'Viewer only · Open the control server';
  for(const el of document.querySelectorAll('.start,select')) el.disabled=!s||s.active||pending;
  for(const id of ['yin','yang']){
    const pick=$(id+'Brain'), choices=s?.brainOptions?.[id], key=s?.brains?.[id];
    if(choices?.[key]){
      const signature=JSON.stringify(choices);
      if(pick.dataset.options!==signature){
        pick.replaceChildren(...Object.entries(choices).map(([v,[label]])=>new Option(label,v)));
        pick.dataset.options=signature;
      }
      if(pick.value!==key)pick.value=key;
      $(id+'Note').textContent=choices[key][1];
    }else pick.disabled=true;
    draw(id,s?.readings[id],s?.active&&s.selected.includes(id)&&!s.stopped.includes(id));
  }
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
  if(data?.op==='brain'){
    pending=true;
    for(const el of document.querySelectorAll('.start,select'))el.disabled=true;
    $('state').textContent='Selecting brain…';
  }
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
