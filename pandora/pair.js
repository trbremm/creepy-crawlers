'use strict';
// Yin + Yang console. Everything that talks to Pandora (requests, tickets, poll timers,
// keepalive stop, legacy lease, pagehide stop, slider semantics) is unchanged from the
// earlier page; pair_control.py owns the run. The rest only draws what the server reports.
const $=id=>document.getElementById(id);
const BALLS=[
  {id:'yin',name:'Yin',model:'BOLT',brain:'Spark',url:'/bolt#t1',hex:'#9b4827',rgb:[155,72,39],tint:'rust'},
  {id:'yang',name:'Yang',model:'SPRK+',brain:'Motion memory',url:'/sprk',hex:'#245d52',rgb:[36,93,82],tint:'sea'},
];
const ball=id=>BALLS.find(b=>b.id===id);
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

for(const b of BALLS){
  $('cards').insertAdjacentHTML('beforeend',`
    <article class="card" data-ball="${b.id}">
      <div class="head"><h2>${b.name}</h2><span class="chip" id="${b.id}Chip">Idle</span></div>
      <div class="sub"><b>${b.model}</b> · brain: <a href="${b.url}">${b.brain} ↗</a></div>
      <div class="gauges">
        <div><canvas id="${b.id}Dial" aria-label="${b.name} heading and motor dial"></canvas>
          <div class="sub num" id="${b.id}Motor" style="text-align:center">Motor –</div></div>
        <div class="readout num">
          <div><b id="${b.id}Speed">–</b><span>cm/s now</span></div>
          <div><b id="${b.id}Dist">–</b><span>cm travelled</span></div>
          <div><b id="${b.id}Head">–</b><span>heading</span></div>
          <div><b id="${b.id}Peak">–</b><span>peak motor</span></div>
        </div>
      </div>
      <canvas class="trace" id="${b.id}Trace" aria-label="${b.name} speed over the last 30 seconds"></canvas>
      <canvas class="ribbon" id="${b.id}Ribbon" aria-label="${b.name} brain modes over time"></canvas>
      <div class="modes" id="${b.id}Modes"></div>
      <div class="keys"><button class="start" data-target="${b.id}" disabled>Start ${b.name}</button>
      <button class="stop" data-target="${b.id}">Stop ${b.name}</button></div>
      <output class="details" id="${b.id}Data">Waiting for samples</output>
      <dl class="partner" id="${b.id}Partner"></dl>
    </article>`);
}

// The top bar is sticky; the floor pins just under it.
const topBar=$("top");
new ResizeObserver(()=>document.documentElement.style.setProperty("--top",topBar.offsetHeight+'px')).observe(topBar);

// ---------- what the page remembers between polls (display only) ----------
const hist={yin:[],yang:[]};          // {t,speed,motor,cap,mode}
function remember(s){
  for(const b of BALLS){
    const r=s?.readings?.[b.id], h=hist[b.id];
    if(!r){continue;}
    const last=h.at(-1);
    if(last&&r.t<last.t-0.05)h.length=0;            // a new run started
    if(!last||r.t!==last.t)h.push({t:r.t,speed:r.speed,motor:r.motor,cap:s.limit,mode:r.mode});
    if(h.length>1200)h.splice(0,h.length-1200);
  }
}

// ---------- canvases ----------
function fit(el){
  const w=el.clientWidth,h=el.clientHeight;if(!w||!h)return null;
  const ratio=Math.min(3,devicePixelRatio||1);
  if(el.width!==Math.round(w*ratio)||el.height!==Math.round(h*ratio)){el.width=Math.round(w*ratio);el.height=Math.round(h*ratio);}
  const c=el.getContext('2d');c.setTransform(ratio,0,0,ratio,0,0);c.clearRect(0,0,w,h);
  return {c,w,h};
}
const rgba=(rgb,a)=>`rgba(${rgb[0]},${rgb[1]},${rgb[2]},${a})`;

function drawFloor(s){
  const f=fit($('floor'));if(!f)return;
  const {c,w,h}=f, P=window.Pyro?Pyro.kit(c):null;
  if(P)P.ground(w,h,3);else{c.fillStyle='#ead6ab';c.fillRect(0,0,w,h);}
  // Both paths share one scale; each starts at its own mark (their frames are separate).
  const homes={yin:[w*.3,h*.62],yang:[w*.7,h*.62]};
  const paths={};let ext=12;
  for(const b of BALLS){
    const r=s?.readings?.[b.id];
    const pts=(r?.path?.length?r.path:[[0,0]]).map(p=>[-p[1],-p[0]]);
    paths[b.id]=pts;
    for(const [x,y] of pts)ext=Math.max(ext,Math.abs(x)*2.1,Math.abs(y)*1.7);
  }
  const scale=Math.min(w*.5,h*.9)/ext;
  const grid=5*Math.pow(2,Math.ceil(Math.log2(34/(5*scale))));
  if(P)P.grid(0,0,w,h,grid*scale,{a:.13,offx:(homes.yin[0]%(grid*scale)),offy:(homes.yin[1]%(grid*scale))});
  const at={};
  for(const b of BALLS){
    const [hx,hy]=homes[b.id], pts=paths[b.id].map(([x,y])=>[hx+x*scale,hy+y*scale]);
    at[b.id]=pts.at(-1);
    // start mark and name
    if(P){P.circle(hx,hy,6,{seed:b.id==='yin'?4:9,a:.55});P.label(b.name,hx,hy+34,{align:'center',size:17,col:b.hex,bold:true});}
    if(pts.length>1){
      if(P){P.trail(pts,{tint:b.tint,a:.9,w:5});P.line(pts,{w:1.3,a:.55,seed:b.id==='yin'?2:7,ends:false});}
      else{c.strokeStyle=b.hex;c.lineWidth=3;c.beginPath();pts.forEach((p,i)=>i?c.lineTo(...p):c.moveTo(...p));c.stroke();}
    }
  }
  // partner thread between the two balls: faint unless the server reports partner traffic
  const talk=BALLS.some(b=>partnerOf(s?.readings?.[b.id]).length);
  if(P&&s?.readings?.yin&&s?.readings?.yang)P.thread(at.yin,at.yang,{a:talk?.5:.16,sag:18,seed:5,w:talk?1.4:.8});
  for(const b of BALLS){
    const r=s?.readings?.[b.id],[x,y]=at[b.id],live=isLive(s,b.id);
    const drive=r&&s?.limit?Math.min(1,r.motor/Math.max(1,s.maxLimit??255)):0;
    const led=colour(r?.led??r?.leds);
    if(P&&r){
      if(led){c.fillStyle=led.replace('rgb(','rgba(').replace(')',',.35)');c.beginPath();c.arc(x,y,22,0,7);c.fill();}
      P.smudge(x,y,14+40*Math.sqrt(drive),undefined,{tint:b.tint,a:live?.45:.18});
    }
    if(P)P.ball(x,y,11,{seed:b.id==='yin'?3:8});else{c.fillStyle='#fff9e9';c.beginPath();c.arc(x,y,11,0,7);c.fill();}
    if(r){
      const a=r.heading*Math.PI/180, L=30;
      if(P)P.arrow(x,y,x+Math.sin(a)*L,y-Math.cos(a)*L,{w:2,a:.9,head:8,seed:b.id==='yin'?6:12});
    }
  }
  if(P){
    const sx=16,sy=h-18,len=grid*scale;
    P.seg(sx,sy,sx+len,sy,{w:1.6,a:.8});P.label(grid+' cm',sx+len+8,sy+4,{size:13});
    P.label('forward is up for each ball',w-16,h-14,{align:'right',size:12,a:.6});
    if(!s?.readings?.yin&&!s?.readings?.yang)P.label(s?.active?'finding the balls…':'press Start to roll',w/2,h*.28,{align:'center',size:20,a:.6});
  }
}

function drawDial(b,r,s){
  const f=fit($(b.id+'Dial'));if(!f)return;
  const {c,w,h}=f,cx=w/2,cy=h/2,R=Math.min(w,h)/2-6;
  const max=s?.maxLimit??255;
  c.lineCap='round';
  // motor arc: grey track, cap mark, motor fill, peak tick (bottom gap = 90°)
  const a0=Math.PI*.75,span=Math.PI*1.5,ang=v=>a0+span*Math.min(1,Math.max(0,v/max));
  c.lineWidth=7;c.strokeStyle='#efe6d6';c.beginPath();c.arc(cx,cy,R,a0,a0+span);c.stroke();
  if(s)c.strokeStyle='#e3cfae',c.beginPath(),c.arc(cx,cy,R,a0,ang(s.limit)),c.stroke();
  if(r){c.strokeStyle=b.hex;c.beginPath();c.arc(cx,cy,R,a0,ang(r.motor)+.0001);c.stroke();
    const p=ang(r.peak);c.lineWidth=2;c.strokeStyle='#3a2210';c.beginPath();c.moveTo(cx+Math.cos(p)*(R-7),cy+Math.sin(p)*(R-7));c.lineTo(cx+Math.cos(p)*(R+6),cy+Math.sin(p)*(R+6));c.stroke();}
  // compass ticks
  c.strokeStyle='#bba98f';c.lineWidth=1;
  for(let i=0;i<12;i++){const t=i*Math.PI/6;c.beginPath();c.moveTo(cx+Math.sin(t)*(R-14),cy-Math.cos(t)*(R-14));c.lineTo(cx+Math.sin(t)*(R-(i%3?18:22)),cy-Math.cos(t)*(R-(i%3?18:22)));c.stroke();}
  // heading needle
  if(r){const t=r.heading*Math.PI/180;c.save();c.translate(cx,cy);c.rotate(t);c.fillStyle=b.hex;
    c.beginPath();c.moveTo(0,-(R-16));c.lineTo(-5,0);c.lineTo(5,0);c.fill();c.fillStyle='#d8c8b0';c.beginPath();c.moveTo(-4,0);c.lineTo(4,0);c.lineTo(0,R*.35);c.fill();c.restore();}
  c.fillStyle='#fffdf9';c.beginPath();c.arc(cx,cy,R*.3,0,7);c.fill();
  c.fillStyle=r?b.hex:'#a89a88';c.textAlign='center';c.textBaseline='middle';c.font=`${Math.round(R*.34)}px Georgia`;
  c.fillText(r?String(r.motor):'–',cx,cy+1);
}

const MODE_COLOURS=['#c99a5b','#7f9c6a','#8c7aa8','#6f9fb0','#c77f6a','#a99a4a','#9a8f84','#b0739a'];
const modeColour=(()=>{const seen=new Map();return m=>{if(!seen.has(m))seen.set(m,MODE_COLOURS[seen.size%MODE_COLOURS.length]);return seen.get(m);};})();

function drawTrace(b){
  const h=hist[b.id],end=h.at(-1)?.t??0,start=end-30;
  const f=fit($(b.id+'Trace'));if(f){
    const {c,w,h:H}=f,pts=h.filter(p=>p.t>=start);
    const vmax=Math.max(5,...pts.map(p=>p.speed));
    const X=t=>(t-start)/30*w;
    // motor share of the cap, faint fill
    c.fillStyle=rgba(b.rgb,.12);c.beginPath();c.moveTo(X(pts[0]?.t??start),H);
    for(const p of pts)c.lineTo(X(p.t),H-(H-6)*Math.min(1,p.motor/Math.max(1,p.cap||1)));
    c.lineTo(X(pts.at(-1)?.t??start),H);c.fill();
    c.strokeStyle=b.hex;c.lineWidth=2;c.lineJoin='round';c.beginPath();
    pts.forEach((p,i)=>{const y=H-4-(H-12)*p.speed/vmax;i?c.lineTo(X(p.t),y):c.moveTo(X(p.t),y);});c.stroke();
    c.fillStyle='#8a735a';c.font='11px "Segoe UI",system-ui';c.textAlign='left';c.textBaseline='top';
    c.fillText(pts.length?vmax.toFixed(0)+' cm/s':'speed · last 30 s',6,4);
    c.textAlign='right';c.textBaseline='bottom';c.fillText(pts.length?'shade = motor / cap':'',w-6,H-3);
  }
  const g=fit($(b.id+'Ribbon'));const used=[];
  if(g){
    const {c,w,h:H}=g,pts=h.filter(p=>p.t>=start);
    for(let i=0;i<pts.length;){let j=i;while(j+1<pts.length&&pts[j+1].mode===pts[i].mode)j++;
      const x0=Math.floor((pts[i].t-start)/30*w),x1=j+1<pts.length?Math.ceil((pts[j+1].t-start)/30*w):w;
      c.fillStyle=modeColour(pts[i].mode);c.fillRect(x0,0,Math.max(1,x1-x0),H);if(!used.includes(pts[i].mode))used.push(pts[i].mode);i=j+1;}
  }
  $(b.id+'Modes').innerHTML=used.map(m=>`<span><i style="background:${modeColour(m)}"></i>${escape(String(m))}</span>`).join('');
}

// ---------- partner traffic and LEDs ----------
function colour(v){
  if(Array.isArray(v)&&v.length>=3)return `rgb(${v.slice(0,3).map(Number).join(',')})`;
  return typeof v==='string'&&/^#?[\w(),. ]+$/.test(v)?v:null;
}
function escape(s){return s.replace(/[&<>"]/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[ch]);}
function partnerOf(r){
  const rows=[];
  const said=r?.link??r?.partner??r?.voice;
  if(said!==undefined&&said!==null)rows.push(['Partner',escape(typeof said==='object'?JSON.stringify(said):String(said))]);
  const led=r?.led??r?.leds;
  if(led!==undefined&&led!==null){const css=colour(led);
    rows.push(['LED',(css?`<span class="led" style="background:${css}"></span>`:'')+escape(typeof led==='object'?JSON.stringify(led):String(led))]);}
  return rows;
}

// ---------- state per ball ----------
const isLive=(s,id)=>Boolean(s?.active&&s.selected.includes(id)&&!s.stopped.includes(id));
function ballState(id,s){
  const r=s?.readings?.[id];
  if(!s)return ['off','Offline'];
  if(s.active&&s.selected.includes(id)){
    if(s.stopped.includes(id))return ['busy','Stopping'];
    return r?['live','Live · '+r.mode]:['busy','Finding'];
  }
  if(s.active)return ['off','Not in this run'];
  return r?['off','Last run']:['off','Idle'];
}
function show(b,s){
  const id=b.id,r=s?.readings[id],active=isLive(s,id);
  const [tone,label]=ballState(id,s);
  const chip=$(id+'Chip');chip.dataset.tone=tone;chip.textContent=label;
  $(id+'Speed').textContent=r?r.speed.toFixed(1):'–';
  $(id+'Dist').textContent=r?.distance!=null?r.distance.toFixed(1):'–';
  $(id+'Head').textContent=r?r.heading+'°':'–';
  $(id+'Peak').textContent=r?r.peak:'–';
  $(id+'Motor').textContent='Motor '+(r?.motor??'–');
  $(id+'Data').textContent=r?
    (active?r.mode:'Last reading')+' · '+r.t.toFixed(1)+' s · '+r.heading+'° · Peak '+r.peak:
    active?'Connecting…':'Waiting for samples';
  const rows=partnerOf(r);
  $(id+'Partner').innerHTML=rows.length?rows.map(([k,v])=>`<dt>${k}</dt><dd>${v}</dd>`).join(''):
    '<dt>Partner · LED</dt><dd>not reported by this server</dd>';
  drawDial(b,r,s);drawTrace(b);
}

// ---------- what happened ----------
let prev=null,lastError='';
function note(text,k=''){
  const li=document.createElement('li');li.dataset.k=k;
  li.innerHTML=`<time>${new Date().toLocaleTimeString([], {hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false})}</time><span></span>`;
  li.lastChild.textContent=text;$('events').prepend(li);
  while($('events').children.length>80)$('events').lastChild.remove();
}
function diff(s){
  if(!s){return;}
  if(lastError){note('Back in touch with Pandora');lastError='';}
  if(!prev){prev=s;note('Connected · '+s.status);return;}
  if(s.active&&!prev.active)note('Run started · '+s.selected.map(id=>ball(id).name).join(' and ')+' · cap '+s.limit);
  if(!s.active&&prev.active)note(s.status,/check|interrupt/i.test(s.status)?'warn':'');
  else if(s.status!==prev.status&&!/^Live$/.test(s.status))note(s.status,/check|interrupt/i.test(s.status)?'warn':'');
  if(s.active&&prev.active&&s.limit!==prev.limit)note('Motor cap '+prev.limit+' → '+s.limit);
  for(const b of BALLS){
    const r=s.readings?.[b.id],p=prev.readings?.[b.id];
    if(r&&!p&&s.active)note(b.name+' found · first sample','yin'===b.id?'yin':'yang');
    if(r&&p&&r.mode!==p.mode)note(b.name+' · '+p.mode+' → '+r.mode,b.id);
    if(s.stopped.includes(b.id)&&!prev.stopped.includes(b.id))note(b.name+' · stop requested',b.id);
  }
  prev=s;
}

// ---------- screen stays on while a run is live (phones) ----------
let wake=null;
async function keepAwake(on){
  try{
    if(on&&!wake&&navigator.wakeLock&&!document.hidden){wake=await navigator.wakeLock.request('screen');wake.addEventListener('release',()=>{wake=null;});}
    if(!on&&wake){await wake.release();wake=null;}
  }catch{wake=null;}
}

// ---------- the run (unchanged protocol) ----------
let legacyLease=null,state,pending=false,seq=0,timer;
function tone(s){
  if(!s)return 'off';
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
  topBar.dataset.tone=tone(s);
  const t=Math.max(0,...BALLS.map(b=>s?.readings?.[b.id]?.t??0));
  $('clock').textContent=t?(s.active?'run ':'last run ')+t.toFixed(1)+' s':'';
  for(const el of document.querySelectorAll('.start,select')) el.disabled=!s||s.active||pending;
  remember(s);diff(s);
  drawFloor(s);
  for(const b of BALLS) show(b,s);
  keepAwake(Boolean(s?.active));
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
    topBar.dataset.tone='warn';
    if(e.message!==lastError){note(e.message,'warn');lastError=e.message;}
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
for(const btn of document.querySelectorAll('.stop'))btn.onclick=()=>{navigator.vibrate?.(40);stop(btn.dataset.target);};
addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();stop('both');}});
addEventListener('resize',()=>{drawFloor(state);for(const b of BALLS){drawDial(b,state?.readings[b.id],state);drawTrace(b);}});
document.addEventListener('visibilitychange',()=>{if(!document.hidden)keepAwake(Boolean(state?.active));});
update();

function leaveLegacy(){
  if(!state?.continuous && (legacyLease||pending))stop('both');
}
addEventListener('pagehide',leaveLegacy);
document.addEventListener('visibilitychange',()=>{if(document.hidden)leaveLegacy();});
