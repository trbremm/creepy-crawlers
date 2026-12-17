'use strict';
const $=id=>document.getElementById(id);
const pen=Pyro.kit($('trace').getContext('2d'));
let samples;
const valid=Number.isFinite;
function load(rows){
  const meta=rows[0];
  const bolt=meta?.model==='BOLT';
  const data=rows.filter(r=>r.event==='sample');
  if(meta?.format!=='light-yaw-v1'||!['synthetic','hardware'].includes(meta.source)||
    (!bolt&&meta.model!=='SPRK+')||rows.at(-1).event!=='end'||data.length<2||data.length>5000)
    throw Error('Open a complete light-yaw-v1 recording.');
  const ref=rows.find(r=>r.event==='north');
  if(ref&&(!bolt||!meta.spin||!valid(ref.north_yaw_raw)))throw Error('Invalid reference.');
  for(const [i,r] of data.entries()){
    if(!valid(r.t)||r.t<0||(i&&r.t<=data[i-1].t)||!valid(r.yaw_deg)||Math.abs(r.yaw_deg)>180||
      (bolt&&(!valid(r.lux)||r.lux<0)))throw Error('Invalid light, time or yaw.');
    if(!bolt)delete r.lux;
    const prev=data[i-1];
    r.turn=i?prev.turn+((r.yaw_deg-prev.yaw_deg+540)%360-180):0;
  }
  samples=data;
  $('source').textContent=meta.model+' · '+meta.source+' · '+data.length+' samples';
  $('reference').textContent=!bolt?'No compass channel on SPRK+.':ref?
    'SDK north yaw reference · '+ref.north_yaw_raw+' raw units. Direction unverified.':
    'North unknown · no calibration recorded.';
  $('at').max=data.length-1;
  $('at').value=Math.floor(data.length/2);
  $('error').textContent='';
  draw();
}
globalThis.addEventListener?.('davinci-redraw', () => draw());
function draw(){
  const p=samples[Number($('at').value)];
  const x=r=>40+820*r.t/samples.at(-1).t;
  pen.ground(900,360,3);
  function plot(field,y,title,col){
    const values=samples.map(r=>r[field]);
    const low=Math.min(0,...values),high=Math.max(0,...values);
    const yy=v=>y+108-108*(v-low)/Math.max(1,high-low);
    pen.label(title+'  ·  '+low.toFixed(1)+' to '+high.toFixed(1),40,y-12,{size:24,col,bold:true});
    pen.seg(40,yy(0),860,yy(0),{a:.35,ends:false});
    pen.line(samples.map(r=>[x(r),yy(r[field])]),{w:3,col,wob:0});
    pen.ball(x(p),yy(p[field]),7,{fill:col});
  }
  if(p.lux!==undefined)plot('lux',48,'Light (lux)','#95390e');
  else pen.label('No light channel',40,100,{size:26});
  plot('turn',218,'Turn from start (°)','#19516c');
  pen.seg(x(p),44,x(p),335,{w:1.6,a:.6});
  $('time').value=p.t.toFixed(2)+' s';
  $('light').value=p.lux===undefined?'Light unavailable':p.lux.toFixed(1)+' lux';
  $('yaw').value='Yaw '+p.yaw_deg.toFixed(1)+'° · turn '+p.turn.toFixed(1)+'°';
}
function demo(){
  $('file').value='';
  load([{format:'light-yaw-v1',model:'BOLT',source:'synthetic'},
    ...Array.from({length:120},(_,i)=>({event:'sample',t:i/10,yaw_deg:(359+i*.05)%360-180,
      lux:[300,48,295][Math.floor(i/40)]+3*Math.sin(i)})),{event:'end'}]);
}
$('at').oninput=draw;
$('demo').onclick=demo;
$('file').onchange=async e=>{
  const file=e.target.files[0];
  if(!file)return;
  try{
    if(file.size>2e6)throw Error('File exceeds 2 MB.');
    const text=await file.text();
    load(text.trim().split(/\r?\n/).filter(s=>s.trim()).map(s=>JSON.parse(s)));
  }catch(err){$('error').textContent='File rejected. Previous trace retained. '+err.message;}
};
demo();
