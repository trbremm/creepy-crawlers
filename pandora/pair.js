'use strict';
// Yin + Yang console. Layout and drawing only: every request, ticket, timer and
// stop path is the same as the earlier page (pair_control.py owns the run).
const $=id=>document.getElementById(id);
const BALLS=[
  ['yin','Yin','BOLT','Spark','/bolt#t1','#9b4827'],
  ['yang','Yang','SPRK+','Motion memory','/sprk','#245d52'],
];
const slider=$('limit');
let editing=false;
function showCap(){
  $('cap').innerHTML=slider.value+' <small>/ '+slider.max+'</small>';
  $('capMin').textContent=slider.min==='0'?'0 · pause':slider.min;
  $('capMax').textContent=slider.max;
}
slider.oninput=()=>{editing=true;showCap();};
slider.onchange=()=>{
  editing=false;
  if(state?.active) update({op:'cap',ticket:state.ticket,limit:Number(slider.value)});
};
slider.onblur=()=>{editing=false;};

for(const [id,name,model,brain,url] of BALLS){
  $('cards').insertAdjacentHTML('beforeend',`
    <article class="card" data-ball="${id}">
      <div class="head"><h2>${name}</h2><span class="chip" id="${id}Chip" data-tone="off">Idle</span></div>
      <small>${model}</small> · <a href="${url}">${brain} ↗</a>
      <div class="keys"><button class="start" data-target="${id}" disabled>Start ${name}</button>
      <button class="stop" data-target="${id}">Stop ${name}</button></div>
      <output class="details" id="${id}Data">Waiting for samples</output>
      <dl class="partner" id="${id}Partner"></dl>
    </article>`);
  document.querySelector('.stage').insertAdjacentHTML('beforeend',`
    <div class="plot" data-ball="${id}">
      <canvas id="${id}" aria-label="${name} estimated trajectory"></canvas>
      <div class="tag"><b>${name}</b><small>${model}</small></div>
      <div class="speed"><b id="${id}Speed">–</b><span>cm/s</span></div>
      <div class="foot"><span id="${id}Dist">– cm</span><span id="${id}Time">–</span><span id="${id}Motor">Motor –</span></div>
    </div>`);
}

// The bar is sticky; the live view pins just under it.
const bar=$('bar');
new ResizeObserver(()=>document.documentElement.style.setProperty('--bar-h',bar.offsetHeight+'px')).observe(bar);

function draw(id,r){
  const el=$(id), w=el.clientWidth, h=el.clientHeight;
  if(!w||!h)return;
  const ratio=Math.min(3,devicePixelRatio||1);
  el.width=Math.round(w*ratio);el.height=Math.round(h*ratio);
  const c=el.getContext('2d');
  c.scale(ratio,ratio);
  const color=BALLS.find(b=>b[0]===id)[5];
  const top=Math.max(44,h*.16), bottom=30;
  const points=r?.path?.length?r.path:[[0,0]];
  const xs=points.map(p=>-p[1]),ys=points.map(p=>-p[0]);
  const dx=Math.max(...xs)-Math.min(...xs),dy=Math.max(...ys)-Math.min(...ys);
  const scale=Math.min((w-30)/Math.max(20,dx),(h-top-bottom-10)/Math.max(20,dy));
  if(scale<=0)return;
  const ox=w/2-(Math.min(...xs)+dx/2)*scale, oy=top+(h-top-bottom)/2-(Math.min(...ys)+dy/2)*scale;
  // Thin threads every few centimetres, like the site's boards.
  const grid=5*Math.pow(2,Math.ceil(Math.log2(30/(5*scale))));
  c.strokeStyle='#e2d3ba';c.lineWidth=1;c.beginPath();
  for(let x=ox%(grid*scale);x<w;x+=grid*scale){c.moveTo(x,0);c.lineTo(x,h);}
  for(let y=oy%(grid*scale);y<h;y+=grid*scale){c.moveTo(0,y);c.lineTo(w,y);}
  c.stroke();
  c.fillStyle='#8a735a';c.font='11px "Segoe UI",system-ui';c.textAlign='right';
  c.fillText(grid+' cm',w-8,h-bottom-6);
  // Start mark, trail fading in from the start, ball and commanded heading.
  c.fillStyle='#775e43';c.beginPath();c.arc(ox,oy,4,0,Math.PI*2);c.fill();
  c.lineJoin='round';c.lineCap='round';
  for(let i=1;i<points.length;i++){
    c.globalAlpha=.25+.75*i/points.length;
    c.lineWidth=2+2*i/points.length;c.strokeStyle=color;c.beginPath();
    c.moveTo(ox+xs[i-1]*scale,oy+ys[i-1]*scale);c.lineTo(ox+xs[i]*scale,oy+ys[i]*scale);c.stroke();
  }
  c.globalAlpha=1;
  c.translate(ox+xs.at(-1)*scale,oy+ys.at(-1)*scale);
  c.lineWidth=3;c.strokeStyle=color;
  c.beginPath();c.arc(0,0,10,0,Math.PI*2);c.fillStyle='#fff9e9';c.fill();c.stroke();
  if(r){
    c.rotate(r.heading*Math.PI/180);
    c.fillStyle=color;c.beginPath();c.moveTo(0,-22);c.lineTo(-6,3);c.lineTo(6,3);c.fill();
  }
}

// Partner traffic and LEDs: shown when the server reports them, said plainly when it does not.
function colour(v){
  if(Array.isArray(v)&&v.length>=3)return `rgb(${v.slice(0,3).map(Number).join(',')})`;
  return typeof v==='string'?v:null;
}
function partner(id,r){
  const rows=[];
  const said=r?.link??r?.partner??r?.voice;
  if(said!==undefined&&said!==null)rows.push(['Partner',typeof said==='object'?JSON.stringify(said):String(said)]);
  const led=r?.led??r?.leds;
  if(led!==undefined&&led!==null){
    const css=colour(led);
    rows.push(['LED',(css?`<span class="led" style="background:${css}"></span>`:'')+(typeof led==='object'?JSON.stringify(led):String(led))]);
  }
  const dl=$(id+'Partner');
  dl.innerHTML=rows.length?rows.map(([k,v])=>`<dt>${k}</dt><dd>${k==='LED'?v:escape(v)}</dd>`).join(''):
    '<dt>Partner</dt><dd>not reported by this server</dd>';
}
function escape(s){return s.replace(/[&<>"]/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[ch]);}

function ballState(id,s){
  const r=s?.readings?.[id];
  if(!s)return ['off','Offline'];
  if(s.active&&s.selected.includes(id)){
    if(s.stopped.includes(id))return ['busy','Stopping'];
    return r?['live','Live']:['busy','Finding'];
  }
  if(s.active)return ['off','Not in this run'];
  return r?['off','Last run']:['off','Idle'];
}
function show(id,s){
  const r=s?.readings[id];
  const active=s?.active&&s.selected.includes(id)&&!s.stopped.includes(id);
  draw(id,r);
  const [tone,label]=ballState(id,s);
  const chip=$(id+'Chip');chip.dataset.tone=tone;chip.textContent=label;
  $(id+'Speed').textContent=r?r.speed.toFixed(1):'–';
  $(id+'Time').textContent=r?r.t.toFixed(1)+' s':'–';
  $(id+'Dist').textContent=r?.distance!=null?r.distance.toFixed(1)+' cm':'– cm';
  $(id+'Motor').textContent='Motor '+(r?.motor??'–');
  $(id+'Data').textContent=r?
    (active?r.mode:'Last reading')+' · '+r.heading+'° · Peak '+r.peak:
    active?'Connecting…':'Waiting for samples';
  partner(id,r);
}

let legacyLease=null,state,pending=false,seq=0,timer;
function tone(s,error){
  if(error||!s)return error?'warn':'off';
  if(pending)return 'busy';
  if(s.active)return s.stopped.length?'busy':'live';
  return /check|interrupt/i.test(s.status||'')?'warn':'off';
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
  bar.dataset.tone=tone(s);
  for(const el of document.querySelectorAll('.start,select')) el.disabled=!s||s.active||pending;
  for(const [id] of BALLS) show(id,s);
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
    bar.dataset.tone='warn';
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
addEventListener('resize',()=>{for(const [id] of BALLS)draw(id,state?.readings[id]);});
update();

function leaveLegacy(){
  if(!state?.continuous && (legacyLease||pending))stop('both');
}
addEventListener('pagehide',leaveLegacy);
document.addEventListener('visibilitychange',()=>{if(document.hidden)leaveLegacy();});
