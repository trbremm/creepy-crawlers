const el=id=>document.getElementById(id);
const token=document.querySelector('[name=token]').content;
const ctx=el('chart').getContext('2d'), pen=Pyro.kit(ctx);
const fmt=t=>t.toFixed(1)+' s';
let busy=false,version='',lastChart='',sequence=0;
function draw(rows){
  const key=rows.map(r=>r.motor).join(',');
  if(key===lastChart&&rows.length)return;
  lastChart=key;
  pen.ground(1000,420);
  ctx.font='25px Georgia';ctx.fillStyle='#59361d';
  for(let i=0;i<=5;i++){
    const x=70+i*172;pen.seg(x,60,x,330,{a:.23});
    ctx.fillText(i+'s',x-11,380);
  }
  for(const n of [0,10,20]){
    const y=320-12*n;
    pen.seg(70,y,930,y,{a:.3});
    ctx.fillText(n,19,y+8);
  }
  const pts=[[70,320]];
  for(const r of rows){
    const x=Math.min(930,70+172*r.t);
    pts.push([x,pts.at(-1)[1]],[x,320-12*r.motor]);
  }
  if(rows.length)pen.line(pts,{w:5,a:.92});
  pen.ball(...pts.at(-1),14);
}
function lock(){
  for(const id of ['rolling','still','scan'])el(id).disabled=busy;
  el('device').disabled=busy||el('device').options.length===1;
  el('ready').disabled=busy||!el('device').value;
  el('start').disabled=el('ready').disabled||!el('ready').checked;
  el('stop').disabled=!busy;
}
function render(s){
  busy=s.busy;
  const devices=JSON.stringify(s.devices);
  if(version!==devices){
    version=devices;
    el('device').replaceChildren(new Option('Choose your BOLT',''));
    for(const [k,v] of Object.entries(s.devices))el('device').add(new Option(v,k));
    el('ready').checked=false;
  }
  const title={rolling:'Simulation / rolling',still:'Simulation / stationary',scan:'Bluetooth',BOLT:'Physical BOLT'};
  el('status').textContent=(title[s.mode]?title[s.mode]+' / ':'')+s.status;
  const last=s.rows.at(-1);
  el('budget').textContent=(last?.left??3)+' / 3';
  el('time').textContent=fmt(last?.t??0);
  el('action').textContent=({ask:'Check',observed:'Read',wait:'Wait',settle:'Settle',reuse:'Reuse',listen:'Listen'})[last?.action]||'Idle';
  draw(s.rows);
  const items=s.rows.filter(r=>['ask','observed'].includes(r.action));
  el('events').replaceChildren(...items.map(r=>{
    const li=document.createElement('li');
    li.textContent=fmt(r.t)+'   /   '+(r.action==='ask'?'Requested a short roll':r.answer?'Movement registered':'No movement registered');
    return li;
  }));
  const asks=items.filter(r=>r.action==='ask').length;
  el('note').textContent=last?(asks+' of 3 rolls requested. '+(s.mode==='BOLT'?'Motion is estimated from onboard speed.':'Simulated feedback only.')):'Scan and select a BOLT to run the physical trial, or use the simulation buttons.';
  el('file').textContent=s.file?'Saved in %LOCALAPPDATA%\\CreepyCrawlers\\chronos-trials\\'+s.file:'';
  lock();
}
async function request(action){
  const n=++sequence;
  if(action){busy=true;lock();}
  try{
    const r=await fetch(action?'/action':'/state',action?{method:'POST',headers:{'X-Chronos':token},body:action}:{});
    const s=await r.json();
    if(n===sequence){
      if(!r.ok)throw Error(s.error||'Reload this page');
      render(s);
    }
  }catch(e){if(n===sequence)el('status').textContent='Check the local server / '+e.message;}
}
for(const id of ['scan','rolling','still','stop'])el(id).onclick=()=>request(id);
el('start').onclick=()=>{el('ready').checked=false;request(el('device').value);};
el('device').onchange=()=>{el('ready').checked=false;lock();};
el('ready').onchange=lock;
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&busy)request('stop');});
async function poll(){await request();setTimeout(poll,busy?140:1000);}
poll();
