'use strict';
const displayName = device => device.name === 'SK-D4ED' ? 'Yang · '+device.name : device.name;
const $ = id => document.getElementById(id);
let rows = [], samples = [], timer, busy = false;
const speed = r => 100 * Math.hypot(...r.sample.velocity);
const accel = r => Math.hypot(...Object.values(r.raw.accelerometer));
const yaw = r => (r.raw.attitude.yaw - samples[0].raw.attitude.yaw + 540) % 360 - 180;
const fixed = x => x.toFixed(2);
const ink = '#593625', rust = '#ab471c', teal = '#226760';

function sheet(id) {
  const c = $(id).getContext('2d');
  c.fillStyle = '#f6eddb';
  c.fillRect(0,0,720,420);
  c.font = '22px Georgia';
  c.lineJoin = c.lineCap = 'round';
  return c;
}
function line(c, points, color, width=2) {
  c.beginPath();
  points.forEach(([x,y]) => c.lineTo(x,y));
  c.strokeStyle = color;
  c.lineWidth = width;
  c.stroke();
}
let repeated = false;
$('again').onclick = () => {
  repeated = !repeated;
  draw(+$('frame').value);
};
function mind(i) {
  const key = repeated ? 'repeat' : 'brain';
  const b = samples[i][key];
  $('again').hidden = !samples[i].repeat;
  $('again').textContent = repeated ? 'Try fresh' : 'Try with memory';
  $('mind').textContent = !b ? 'Sensors only' : samples[i].repeat ?
    (repeated ? 'Yang · Second pass' : 'Yang · First pass') : 'Yang · Motion memory';
  const cmd = rows.find(row=>row.event==='command' && row.frame===samples[i].frame);
  const drive = cmd ? ' · Motor '+cmd.motor+' / 255 · '+cmd.requested.gate :
    rows[0].mode==='observe' ? ' · Motors off' : '';
  $('intent').textContent = b ? b.writes+' memory updates · Intended roll '+fixed(100*b.speed)+
    ' cm/s at '+Math.round(b.heading*180/Math.PI)+'°'+drive : '';
  const scored = samples.slice(0,i+1).map(r=>r[key]).filter(v=>Number.isFinite(v?.error));
  const avg = k => (scored.reduce((n,r)=>n+r[k],0)/scored.length).toPrecision(4);
  $('forecast').textContent = scored.length ?
    'Prediction error '+avg('error')+' · Without correction '+avg('baseline') : '';
}
function draw(i) {
  if (!samples.length) return;
  mind(i);
  const r = samples[i], a = r.raw.attitude, p = r.sample.position;
  $('frame').max = samples.length-1;
  $('frame').value = i;
  $('clock').textContent = fixed(r.sample.t)+' s';
  $('position').textContent = 'Forward '+fixed(p[0]*100)+' cm · Left '+fixed(p[1]*100)+' cm';
  $('attitude').textContent = 'Pitch '+a.pitch+'° · Roll '+a.roll+'° · Raw yaw '+a.yaw+'°';
  const power = rows.find(v => v.event === 'power');
  $('power').textContent = power ? [power.state, power.voltage && power.voltage+' V'].filter(Boolean).join(' · ') : '';
  $('details').textContent = 'Sample '+(i+1)+' of '+samples.length+'    ·    Acceleration (x, y, z)   '+
    ['x','y','z'].map(k => fixed(r.raw.accelerometer[k])).join(', ')+' g';

  const c = sheet('arena');
  const extent = Math.max(.04,...samples.flatMap(v => v.sample.position.map(Math.abs)));
  const cm = Math.ceil(extent*100/4);
  const point = v => [360-v.sample.position[1]*4000/cm,210-v.sample.position[0]*4000/cm];
  for(let d=-320; d<=320; d+=40) {
    line(c,[[360+d,0],[360+d,420]],'#dbc9af',1);
    line(c,[[0,210+d],[720,210+d]],'#dbc9af',1);
  }
  c.fillStyle = ink;
  c.fillText(cm+' cm / square',20,32);
  line(c,samples.map(point),'#ccad88',4);
  line(c,samples.slice(0,i+1).map(point),rust,6);
  const [x,y] = point(r);
  if (rows[0].mode==='controller') {
    const stop = rows.find(row=>row.event==='command' && row.requested?.gate==='motion limit');
    if (stop && i>=stop.frame && samples[stop.frame]) {
      const [sx,sy]=point(samples[stop.frame]);
      line(c,[[sx+7,sy],[sx+58,sy]],rust,3);
      c.fillStyle=rust;
      c.fillText('Drive cut',sx+66,sy+7);
    }
  }
  c.save();
  c.translate(x,y);
  c.rotate(yaw(r)*Math.PI/180);
  for(const size of [25,20]) {
    c.beginPath();
    c.arc(0,0,size,0,2*Math.PI);
    c.fillStyle='#ffedd0'; c.fill();
    c.strokeStyle=ink; c.lineWidth=size===25?3:1; c.stroke();
  }
  line(c,[[0,9],[0,-32]],teal,5);
  line(c,[[-8,-22],[0,-32],[8,-22]],teal,4);
  c.restore();

  const g = sheet('signals');
  const tx = v => 20+680*v.sample.t/Math.max(.001,samples.at(-1).sample.t);
  [['Speed',speed,'cm/s',rust],['Acceleration',accel,'g',teal],['Relative yaw',yaw,'°',ink]].forEach(([name,get,unit,color],n)=>{
    const values = samples.map(get), base = 140*n;
    const low = Math.min(n===1?1:0,...values), high = Math.max(low+.01,...values);
    const ty = v => base+120-70*(v-low)/(high-low);
    g.fillStyle=color;
    g.fillText(name+'    '+fixed(get(r))+' '+unit,20,base+29);
    g.fillText(fixed(low)+' – '+fixed(high),490,base+29);
    line(g,[[20,ty(n===1?1:0)],[700,ty(n===1?1:0)]],'#cdb99b');
    line(g,samples.map(v => [tx(v),ty(get(v))]),color,3);
    g.beginPath(); g.arc(tx(r),ty(get(r)),6,0,Math.PI*2); g.fill();
  });
  line(g,[[tx(r),0],[tx(r),420]],'#59362566');
}
function pause() {
  clearTimeout(timer);
  timer = null;
  $('play').textContent = 'Play';
}
function seek(i) {
  pause();
  draw(i);
}
$('frame').oninput = () => seek(+$('frame').value);
$('step').onclick = () => seek((+$('frame').value+1)%samples.length);
$('signals').onclick = e => {
  if (busy || !samples.length) return;
  const time = (e.offsetX/$('signals').clientWidth*720-20)/680*samples.at(-1).sample.t;
  seek(samples.reduce((best,v,i)=>Math.abs(v.sample.t-time)<Math.abs(samples[best].sample.t-time)?i:best,0));
};
$('play').onclick = () => {
  if (timer) return pause();
  $('play').textContent = 'Pause';
  function tick(i) {
    draw(i);
    if (i===samples.length-1) return pause();
    timer = setTimeout(()=>tick(i+1),1000*(samples[i+1].sample.t-samples[i].sample.t));
  }
  tick(+$('frame').value===samples.length-1?0:+$('frame').value);
};

function controls(active) {
  busy = active;
  for (const id of ['scan','device','first','roll','open','record','play','step','save','frame'])
    $(id).disabled = busy || (['play','step','save','frame'].includes(id) && !samples.length);
  $('record').disabled = busy || !$('device').value;
}
$('device').onchange = () => controls(false);
function load(data,label) {
  const frames = data.filter(v => v.event==='sample');
  if (!['SPRK+','Sphero SPRK+'].includes(data[0]?.model) || !frames.length || frames.length>20000)
    throw Error('Choose a SPRK+ hardware JSONL recording with motion samples.');
  frames.forEach(({sample:s,raw},i)=>{
    const {x,y,z} = raw.accelerometer, {pitch,roll,yaw} = raw.attitude;
    if (s.position.length!==2 || s.velocity.length!==2 ||
        ![s.t,...s.position,...s.velocity,x,y,z,pitch,roll,yaw].every(Number.isFinite) ||
        (i && s.t<=frames[i-1].sample.t)) throw Error('Invalid motion sample.');
  });
  repeated=false;
  rows=data;
  samples=frames;
  $('status').textContent=label;
  draw(samples.length-1);
}
async function run(action) {
  pause();
  controls(true);
  $('notice').textContent='';
  try { await action(); }
  catch(e) {
    $('notice').textContent=e.message;
    if (rows[0]?.mode==='observe' && $('status').textContent.startsWith('Recording ·'))
      $('status').textContent='Partial recording · replay';
  }
  finally { controls(false); }
}
function replay(source,label) {
  return run(async()=>load((await source.text()).trim().split(/\r?\n/).map(JSON.parse),label));
}
$('first').onclick = () => run(async()=>{
  const text = await (await fetch('/sprk/example')).text();
  load(text.trim().split(/\r?\n/).map(JSON.parse),'Yang · First recording · replay');
});
$('open').onclick = () => $('file').click();
$('file').onchange = () => {
  const file = $('file').files[0];
  if (file) replay(file,file.name+' · replay');
  $('file').value='';
};
$('save').onclick = () => {
  const link=document.createElement('a');
  link.href=URL.createObjectURL(new Blob([rows.map(v=>JSON.stringify(v)).join('\n')+'\n']));
  link.download='sprk-'+Date.now()+'.jsonl';
  link.click();
  setTimeout(()=>URL.revokeObjectURL(link.href),1000);
};
async function request(body,receive) {
  const response = await fetch('/sprk',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  if (!response.ok) throw Error(response.status===409?'Bluetooth is busy. Try again shortly.':'Use Pandora on the local PC for Bluetooth.');
  const reader=response.body.pipeThrough(new TextDecoderStream()).getReader();
  let pending='';
  while(true) {
    const {value,done}=await reader.read();
    if(done) break;
    const lines=(pending+value).split('\n');
    pending=lines.pop();
    for(const line of lines) {
      const row=JSON.parse(line);
      if(row.error) throw Error(row.error);
      receive(row);
    }
  }
}
$('scan').onclick = () => run(async()=>{
  $('notice').textContent='Looking for SPRK+…';
  $('device').replaceChildren(new Option('Choose a ball',''));
  await request({},({devices})=>{
    for(const d of devices) $('device').add(new Option(displayName(d)+' · '+d.address.slice(-5),d.address));
    if(devices.length===1) $('device').selectedIndex=1;
    $('notice').textContent=devices.length?'Found '+devices.length+' SPRK+ · Ready to record':'No SPRK+ found. Wake the ball and scan again.';
  });
});
$('record').onclick = () => run(async()=>{
  const data=[];
  $('notice').textContent='Connecting… wait for the clock';
  await request({address:$('device').value},row=>{
    data.push(row);
    if(row.event==='sample') {
      $('notice').textContent='';
      load(data,'Recording · Roll gently now');
    }
  });
  if(data.at(-1)?.event!=='finished') throw Error('Recording interrupted.');
  load(data,displayName(data[0])+' · replay');
});
$('roll').onclick = async () => {
  let loaded=false;
  await run(async()=>{
    const response=await fetch('/sprk/roll');
    if (!response.ok) throw Error('Replay unavailable on this server.');
    load((await response.text()).trim().split(/\r?\n/).map(JSON.parse),'Yang · First solo roll · replay');
    loaded=true;
  });
  if(loaded) $('play').click();
};
if(location.hash==='#roll') $('roll').click();
else $('first').click();
