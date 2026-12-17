'use strict';
const el=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
ctx.scale(2,2);
const p=Pyro.kit(ctx);
const tint=v=>v<0?'ash':'ember';
const label=(s,x,y,size=20,align='left')=>p.label(s,x,y,{align,size,bold:true});
const xy=o=>[43+53*o.x,174-43*o.y];
let animal,frames,timer=null;

function berry(x,y,flavor,r,spent=false){
  if(spent){p.circle(x,y,r,{a:.35});p.seg(x-4,y,x+4,y,{a:.45});return;}
  p.seg(x,y-r*.6,x+5,y-r*1.52,{w:2});
  p.circle(x+8,y-r*1.32,6,{ry:2.6,rot:-.5,wash:Pyro.tint('moss',.6)});
  p.ball(x,y,r,{seed:flavor+12,wash:Pyro.tint(tint(flavor),.87)});
  if(flavor<0)p.seg(x-r*.4,y,x+r*.4,y,{w:1.9});
  else p.knot(x,y,2.4,.9);
}
function swimmer(f){
  const [x,y]=xy(f);
  ctx.save();ctx.translate(x,y);
  if(f.stage||animal.attached){
    for(const c of animal.cells.slice(1)){
      const dy=-43*c.y;
      p.tube([[5,0],[12,dy*.44],[0,dy]],2.2,{seed:c.id});
      p.ball(0,dy,5.4,{wash:Pyro.tint(tint(c.signal),.6)});
    }
  }
  for(const s of [-1,1]){
    for(let i=-1;i<=1;i++){
      const kick=5*Math.sin(.85*f.t+i);
      p.tube([[i*9,0],[i*12-7,s*14],[i*11-13+kick,s*20]],1.35,{seed:i+26});
    }
    p.seg(11,0,24,s*11,{w:1.4});
    p.knot(24,s*11,1.9);
  }
  p.ball(-12,0,10,{wash:Pyro.tint('ochre',.6)});
  p.ball(0,0,11,{wash:Pyro.tint(tint(f.taste),.68)});
  p.ball(12,0,8,{wash:Pyro.tint('ochre',.4)});
  for(const s of [-1,1])p.knot(16,3*s,1.8);
  ctx.restore();
}
globalThis.addEventListener?.('davinci-redraw', () => paint());
function paint(){
  const f=frames.at(-1), done=frames.length===40;
  const stage=animal.attached?'Feelers attached':f.stage?'Adult':f.count?'Growing':'Juvenile';
  const flavor=f.taste<0?'Blue':'Red';
  p.ground(760,540,47);
  label('Tick '+f.t,24,34,22);
  label(stage,380,34,23,'center');
  label('Meals   '+(f.early+f.late)+' / 2',734,34,22,'right');
  p.seg(22,51,738,51,{a:.38});
  ctx.save();ctx.beginPath();ctx.rect(12,52,736,244);ctx.clip();
  for(let i=0;i<17;i++){
    const x=(i*167+f.t*3)%780-65,y=65+i*13.7;
    p.arrow(x,y,x+48,y,{a:.21,w:1,seed:30+i});
  }
  for(const item of animal.food){
    const [x,y]=xy(item);
    if(item.late && !item.eaten){
      for(let j=3;j>=1;j--)p.circle(x,y,34*j,{ry:22*j,seed:j+3,a:.13,
        wash:Pyro.tint(tint(item.flavor),.06)});
    }
    berry(x,y,item.flavor,item.late?14:9,item.eaten);
  }
  if(frames.length>1)p.line(frames.map(xy),{w:2.3,a:.8,seed:30});
  for(const frame of frames)if(frame.t%3===0)p.knot(...xy(frame),2,.5);
  if(animal.switchAt!==null)p.circle(...xy(frames[animal.switchAt]),9,{a:.65});
  swimmer(f);
  ctx.restore();
  p.seg(22,299,738,299,{a:.45});
  label('Juvenile',128,334,22,'center');label('New nose',420,334,22,'center');
  ctx.save();if(f.stage)ctx.globalAlpha=.35;
  p.ball(128,411,23,{wash:Pyro.tint('ash',.7)});
  label('−1',128,418,18,'center');ctx.restore();
  label(f.stage?'Retired':'Taste memory',128,510,18,'center');
  if(f.stage){
    p.arrow(173,411,366,411,{w:2});
    label(el('mode').value==='cold'?'Started empty':el('mode').value==='flip'?'Inverted':'Transferred',268,395,18,'center');
  }else if(animal.attached){
    p.arrow(366,411,173,411,{w:2});label('Sensor signal',268,395,18,'center');
  }
  for(const sign of [-1,1]){
    const c=animal.cells.find(o=>Math.sign(o.y)===sign);
    const y=411-51*sign;
    if(c){
      p.tube([[420,411],[460,y]],4,{seed:c.id});
      p.ball(460,y,12,{wash:Pyro.tint(tint(c.signal),Math.min(.85,.12+Math.abs(c.signal)))});
    }else p.circle(460,y,11,{a:.22});
  }
  if(f.count)p.ball(420,411,21,{wash:Pyro.tint(f.stage?tint(f.taste):'ochre',.55)});
  else p.circle(420,411,21,{a:.25});
  if(f.stage)label(String(f.state),420,418,18,'center');
  label(f.count+' / 3 cells',420,510,18,'center');
  p.seg(536,320,536,515,{a:.28});
  label('Remembered',635,357,19,'center');
  berry(635,410,f.taste,22);
  label(flavor,635,475,23,'center');
  const status=done?'Finished':animal.switchAt!==null?'Handoff at tick '+animal.switchAt:
    animal.attached?'Original memory in use':f.count===3?'Juvenile in control':'Growing alongside';
  el('note').textContent=status;
  canvas.setAttribute('aria-label',stage+', tick '+f.t+', '+flavor+' taste, '+(f.early+f.late)+' meals');
  for(const id of ['play','step','mirror'])el(id).disabled=done;
}
function pause(){clearInterval(timer);timer=null;el('play').textContent='Play';}
function tick(){
  frames.push(animal.step());
  if(frames.length===40)pause();
  paint();
}
function start(midway){
  pause();
  const w={...nursery.worlds[0]};
  if(el('supply').value==='slow')w.supply=.115;
  if(el('supply').value==='fast')w.supply=.28;
  animal=nursery.hatch(nursery.lines[el('seed').value],w,el('mode').value,false,globalThis.HyperBench);
  frames=[];
  do{frames.push(animal.step());}while(midway && animal.cells.length<2);
  paint();
}
el('play').onclick=()=>{if(timer)return pause();timer=setInterval(tick,215);el('play').textContent='Pause';};
el('step').onclick=()=>{pause();tick();};
el('restart').onclick=el('seed').onchange=el('supply').onchange=()=>start(false);
el('mode').onchange=()=>{
  if(animal.cells.length===3)start(true);
  else {animal.setMode(el('mode').value);paint();}
};
el('mirror').onclick=()=>{
  for(const item of animal.food)if(item.late)item.y=-item.y;
  paint();
};
start(true);
