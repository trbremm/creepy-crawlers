const byId=id=>document.getElementById(id);
const token=document.querySelector('[name=token]').content;
let seq=0,scanning=false,restarting=false;
function board(key){
const $=id=>byId(key).querySelector('[data-id="'+id+'"]');
const send=action=>request(key+':'+action);
const channels=[
  ['Speed',r=>r.velocity,1,'m/s','#267664'],
  ['Accel X',r=>r.acceleration.x,1,'g','#147686'],
  ['Accel Y',r=>r.acceleration.y,1,'g','#147686'],
  ['Accel Z',r=>r.acceleration.z,2,'g','#147686'],
  ...['x','y','z'].map(k=>['Gyro '+k.toUpperCase(),r=>r.gyroscope?.[k],360,'°/s','#64538b']),
  ['Pitch',r=>r.attitude.pitch,90,'°','#925120'],
  ['Roll',r=>r.attitude.roll,180,'°','#925120'],
  ['Motor',r=>r.motor,255,'','#903925']
].map(([label,read,range,unit,color])=>{
  const strip=document.createElement('div'),canvas=document.createElement('canvas'),out=document.createElement('output');
  strip.className='strip';canvas.setAttribute('aria-label',label);
  strip.append(label,canvas,out);$('channels').append(strip);
  return {strip,canvas,out,read,range,unit,color};
});
function surface(canvas){
  const w=canvas.clientWidth,h=canvas.clientHeight,d=devicePixelRatio;
  canvas.width=w*d;canvas.height=h*d;
  const c=canvas.getContext('2d');c.scale(d,d);
  return {c,w,h};
}
function draw(rows){
  const {c,w,h}=surface($('path')),last=rows.at(-1);
  c.fillStyle='#efe4ce';c.fillRect(0,0,w,h);
  const pts=rows.map(r=>[-r.position[1],-r.position[0]]);
  const bounds=[0,1].map(i=>{
    const v=pts.map(p=>p[i]);return [Math.min(0,...v),Math.max(0,...v)];
  });
  const k=Math.min(...bounds.map(([a,b],i)=>((i?h:w)-44)/Math.max(.5,b-a)));
  const [ox,oy]=bounds.map(([a,b],i)=>((i?h:w)-(a+b)*k)/2);
  const step=10**Math.ceil(Math.log10(32/k));
  $('scale').textContent=Number(step.toPrecision(3))+' m / grid';
  c.fillStyle='#b8a88a';
  for(let x=ox%(k*step);x<w;x+=k*step)for(let y=oy%(k*step);y<h;y+=k*step)c.fillRect(x,y,2,2);
  c.strokeStyle='#82522b';c.lineWidth=2;c.strokeRect(ox-4,oy-4,8,8);
  c.lineCap='round';c.lineWidth=3;
  pts.forEach(([x,y],i)=>{
    const a=ox+k*x,b=oy+k*y;
    if(i&&rows[i].t-rows[i-1].t<.5){
      c.strokeStyle='rgba(28,105,90,'+(.25+.75*i/pts.length)+')';
      c.beginPath();c.moveTo(ox+k*pts[i-1][0],oy+k*pts[i-1][1]);c.lineTo(a,b);c.stroke();
    }
    if(i===pts.length-1||rows[i].action==='ask'){
      c.fillStyle=i===pts.length-1?'#174b43':'#c05b20';
      c.beginPath();c.arc(a,b,i===pts.length-1?8:4,0,2*Math.PI);c.fill();
    }
  });
  const recent=rows.filter(r=>r.t>=last.t-8);
  for(const {strip,canvas,out,read,unit,color,range} of channels){
    strip.style.display=unit==='°/s'&&!last?.chorus?'none':'';
    if(strip.style.display==='none')continue;
    const {c,w,h}=surface(canvas);
    out.textContent=last&&Number.isFinite(read(last))?read(last).toFixed(unit==='g'||unit==='m/s'?2:0)+' '+unit:'—';
    c.fillStyle='#baa98f';c.fillRect(0,h/2,w,1);
    c.fillStyle=color;
    const max=Math.max(range,...recent.map(r=>Math.abs(read(r)??0)));
    for(const r of recent){
      if(!Number.isFinite(read(r)))continue;
      const x=w-2-(last.t-r.t)*w/8,v=read(r)/max*(h/2-2);
      c.fillRect(x,h/2,Math.max(1,w/105),-v);
    }
  }
  $('time').textContent=(last?.t??0).toFixed(1)+' s';
  $('position').textContent=last?'Forward '+last.position[0].toFixed(2)+' m  /  Left '+last.position[1].toFixed(2)+' m':'Awaiting locator';
  $('action').textContent=last?.action??'Idle';
  if(last?.impulse){
    const {gain,axial,valid}=last.impulse;
    $('action').textContent+=' / gain '+gain.toFixed(2)+' / '+(valid?axial.toFixed(2)+' m/s':'gap');
  }
  if(last?.chorus){
    const {leaf,visits,complete}=last.chorus;
    if(!complete)$('action').textContent+=' / incomplete IMU';
    else if(leaf!==null)$('action').textContent+=' / memory '+leaf+' × '+visits;
  }
}
let busy=false,version='',rows=[],editing=false;
function lock(){
  $('brain').disabled=busy||scanning;

  $('device').disabled=busy||!$('device').options.length;
  $('start').disabled=scanning||busy||!$('device').value;
  $('stop').disabled=!busy;
}
function render(s){
  if(s.level===undefined){$('status').textContent='Waiting for live server';return;}
  busy=s.busy;
  $('brain').value=s.brain??'gland';
  const devices=JSON.stringify(s.devices);
  if(version!==devices){
    version=devices;
    const opts=Object.entries(s.devices).map(([k,v])=>new Option(v.split(' / ')[0],k));
    if(opts.length!==1)opts.unshift(new Option('Select device',''));
    $('device').replaceChildren(...opts);
  }
  if(!editing)$('units').textContent=$('level').value=s.level;
  $('status').textContent=s.status;
  rows=s.rows.filter(r=>r.position);
  draw(rows);lock();
}
$('start').onclick=()=>send($('device').value);
$('stop').onclick=()=>send('stop');
$('device').onchange=()=>{lock();sync();};
$('brain').onchange=()=>send('brain='+$('brain').value);
$('level').oninput=()=>{editing=true;$('units').textContent=$('level').value;};
$('level').onchange=async()=>{await send('level='+$('level').value);editing=false;};
window.addEventListener('resize',()=>draw(rows));
return {render,selected:()=>$('device').value,running:()=>busy};
}
const yin=board('yin'),yang=board('yang');
function sync(){
  byId('both').disabled=scanning||yin.running()||yang.running()||!yin.selected()||!yang.selected();
  byId('scan').disabled=scanning;
}
async function request(action){
  if(restarting)return;
  const n=++seq;
  try{
    const r=await fetch(action?'/action':'/state',action?{method:'POST',headers:{'X-Chronos':token},body:action}:{});
    const s=await r.json();
    if(n!==seq)return;
    if(!r.ok)throw Error(s.error||'Reload this page');
    if(!s.yin)throw Error('Waiting for twin server');
    scanning=s.scanning;
    byId('notice').textContent=scanning?'Scanning…':s.error;
    yin.render(s.yin);yang.render(s.yang);sync();
  }catch(e){if(n===seq)byId('notice').textContent=e.message;}
}
byId('restart').onclick=async()=>{
  if(restarting)return;
  restarting=true;++seq;
  byId('restart').disabled=true;
  byId('notice').textContent='Stopping both and restarting…';
  try{
    const r=await fetch('/action',{method:'POST',headers:{'X-Chronos':token},body:'restart'});
    if(!r.ok){
      restarting=false;byId('restart').disabled=false;
      if(r.status===403)location.reload();
      else byId('notice').textContent=(await r.json()).error||'Restart failed';
      return;
    }
  }catch{} // The old process might already have closed its socket.
  const start=Date.now();
  for(;;){
    await new Promise(resolve=>setTimeout(resolve,750));
    try{
      const page=await fetch('/',{cache:'no-store',signal:AbortSignal.timeout(3000)});
      if(page.ok&&!(await page.text()).includes(token)){location.reload();return;}
    }catch{}
    if(Date.now()-start>30000){
      byId('notice').textContent='Waiting for server. If it stays offline, open Chronos-Page.cmd.';
    }
  }
};
byId('scan').onclick=()=>request('scan');
byId('both').onclick=()=>request('both:'+yin.selected()+':'+yang.selected());
byId('halt').onclick=()=>request('stop');
document.addEventListener('keydown',e=>{if(e.key==='Escape')request('stop');});
async function poll(){await request();setTimeout(poll,scanning||yin.running()||yang.running()?200:1000);}
poll();
