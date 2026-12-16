'use strict';
const $=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'), ctx=canvas.getContext('2d');
ctx.scale(2,2);
const P=Pyro.kit(ctx), tint=Pyro.tint;
const label=(s,x,y,size=21,align='left')=>P.label(s,x,y,{size,align,bold:true});
const buttons=[...document.querySelectorAll('[data-n]')];
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let world,lamp,rows,r,hits,count,wrong,playing,then,news,notes,editAt,oldBody;
function note(msg){
  notes.unshift([r.t,msg]); notes.length=Math.min(4,notes.length);
  $('events').replaceChildren(...notes.map(([t,text])=>{
    const li=document.createElement('li'), num=document.createElement('b');
    num.textContent=t;li.append(num,text);return li;
  }));
}
function tell(stage,title,reason){
  $('state').textContent=stage; $('title').textContent=title; $('reason').textContent=reason;
  news=r.t;
}
function controls(){
  $('auto').setAttribute('aria-pressed',String(lamp.auto));
  for(const b of buttons)b.setAttribute('aria-pressed',String(!lamp.auto&&+b.dataset.n===lamp.interval));
  $('skip').disabled=lamp.skip;
  $('skip').textContent=lamp.skip?'Skipping…':'Skip one';
  $('source').textContent=lamp.auto?'Auto · 8 → 12 → 8 ticks. Try skipping a flash, or take over the rhythm.':'One flash every '+lamp.interval+' ticks. The ball only sees the flashes.';
  if(lamp.auto && lamp.shifted)$('source').textContent='Flashes at 1, 9 and 17. Back to Auto at tick 24. Watch the detector move at 49.';
}
function tick(){
  const b=world.brain,t=b.t+1;
  if(lamp.shifted && t===24){
    if(lamp.auto)lamp.next=t;
    lamp.shifted=false;
    controls();
  }
  const skip=lamp.skip && t===lamp.next;
  const prior=b.ring.body.map(({id,x,y})=>({id,x,y}));
  r=world.tick(lamp.sample(t));
  rows.push(r);if(rows.length>32)rows.shift();
  count+=+r.beat;hits+=+(r.beat&&r.pred);wrong+=+(r.pred&&!r.beat);
  $('score').textContent=hits+' of '+count+'   ·   '+wrong+' extra '+(window.CompiledTwin?'predictions':'pushes');
  if(t===0){
    note(r.beat?'Four cells. The first push lands.':'The first push comes before the beacon.');
    tell('Following the beacon','Two laps per push','Watch the sign flip on the left. Only a positive return to A drives the ball.');
  }
  if(skip)note('The beacon skipped a flash.');
  if(r.surprise){
    note(r.pred?'Prediction without a flash.':'Flash without a prediction.');
    tell('Surprise',r.pred?'An empty beat':'An unexpected flash','One error opens the growth gate. Frankenbolt waits for two equal gaps before changing shape.');
  }
  if(r.plan && r.plan.at===t){
    note('Two gaps of '+r.gap+'. Edit requested.');
    tell('Evidence','Two gaps of '+r.gap,'The next safe step can change the return path.');
  }
  if(r.edit){
    const e=r.edit;
    editAt=t;oldBody=prior;
    const desc=e.to>e.from?'Extended':e.to<e.from?'Tucked in':'Kept';
    note(desc+' · '+e.from+' → '+e.to+' cells. Pulse on '+e.after.id+'. Detector on '+e.join.path[0]+'.');
    tell('Live edit',e.join.flip?'Reversed the loop':desc+' the loop',
      'Pulse on '+e.after.id+'. The seam is now '+e.join.seam+'. No pause. Route '+e.join.path.split('').join(' → ')+'.');
  }
  if(r.hold && !rows.at(-2)?.hold){
    note('Waiting '+(b.hold+1)+' ticks for phase.');
  }
  if((t-news>=9 || (r.beat && r.pred && !b.error && !r.plan && !r.edit && !r.hold && t-news>=4)) && r.beat&&r.pred){
    tell('In step',r.parked?'The clock is still listening':'A push on the beat','One pulse is circulating through '+r.n+' cells. Change the beacon to see whether it can keep up.');
  }
  if(lamp.auto && t===132)note('The automatic changes are complete.');
  if(skip)controls();
  if(r.word)note('Heard “'+r.word+'”. '+(r.parked?'Brake on.':'Free to roll.'));
  canvas.setAttribute('aria-label','Tick '+t+', '+r.n+' cells, pulse on '+r.packet.id+', '+(r.parked?'parked':r.drive?'push':'coast')+', '+(r.beat?'flash':'dark'));
  then=performance.now();
  draw(playing&&!reduced?0:1);
}
function rays(x,y,d,n=12){
  for(let i=0;i<n;i++){
    const u=Math.cos(i*2*Math.PI/n),v=Math.sin(i*2*Math.PI/n);
    P.seg(x+u*d,y+v*d,x+u*(d+8+i%3*3),y+v*(d+8+i%3*3),{w:2});
  }
}
function light(x,y,on,name,col){
  if(on){P.smudge(x,y,52,52,{tint:col,a:.5});rays(x,y,32);}
  P.ball(x,y,24,{wash:tint(col,on?.86:.06),seed:25});
  if(on)P.knot(x,y,7);
  label(name,x,y+60,22,'center');
}
function pos(c,n){
  return [228+(c.x-(n/2-1)/2)*Math.min(118,232/(n/2-1)),177+(c.y-.5)*122];
}
function lens(progress){
  const body=world.brain.ring.body;
  const f=reduced || !playing ? 1 : Math.min(1,.38+(r.t-editAt+Math.max(0,progress))*.32);
  const pts=body.map(c=>{
    const p=pos(c,body.length);
    if(f>=1)return p;
    const prior=pos(oldBody.find(o=>o.id===c.id)??oldBody[oldBody.length/2-1+c.y],oldBody.length);
    return p.map((a,i)=>prior[i]*(1-f)+a*f);
  });
  P.circle(228,177,166,{w:2,seed:55,wash:tint('ochre',.08)});
  P.circle(228,177,159,{w:1,a:.6,seed:88});
  for(let i=0;i<12;i++){
    const u=i*Math.PI/6;
    P.knot(228+162*Math.cos(u),177+162*Math.sin(u),2.2);
  }
  const seam=world.brain.ring.exitSeam?0:pts.length-1;
  const rad=r.n===8?20:25;
  for(let i=0;i<pts.length;i++){
    const a=pts[i],b=pts[(i+1)%pts.length];
    if(Math.hypot(a[0]-b[0],a[1]-b[1])<1)continue;
    P.tube([a,b],6,{seed:33+i});
    const mix=x=>a.map((v,j)=>v+x*(b[j]-v));
    if(i!==seam)P.arrow(...mix(.39),...mix(.61),{w:1.6});
    else {
      ctx.save();
      ctx.translate(...mix(.5));
      ctx.rotate(Math.atan2(b[1]-a[1],b[0]-a[0]));
      for(const j of [-7,0,7])P.seg(j-5,-12,j+5,12,{w:2.4});
      ctx.restore();
    }
  }
  pts.map((_,i)=>i).sort((a,b)=>Math.abs(body[a].v)-Math.abs(body[b].v)).forEach(i=>{
    const [x,y]=pts[i];
    const c=body[i], tone=c.v>0?'ember':'ash';
    if(c.v){
      P.smudge(x,y,45,45,{tint:tone,a:.6});
      P.circle(x,y,rad+5,{w:2});
    }
    P.ball(x,y,rad,{seed:c.id.charCodeAt(0),wash:c.v?tint(tone,.76):undefined});
    label(c.v?(c.v>0?'+':'−'):c.id,x,y+8,c.v?32:21,'center');
    if(c.v)label(c.id,x,y+(c.y?48:-37),19,'center');
  });
  label(r.n+' cells',228,316,22,'center');
}
function bolt(x,y,rotation){
  P.smudge(x,y+24,47,10,{a:.42});
  if(r.drive)P.smudge(x,y,48,42,{tint:'ember',a:.55});
  P.ball(x,y,28,{seed:58,wash:tint('ash',.14)});
  ctx.save();ctx.translate(x,y);ctx.rotate(rotation);
  P.curve([[-27,0],[-13,-11],[13,-11],[27,0]],{w:2});
  for(let i=-2;i<=2;i++)P.seg(7*i-2,-12+Math.abs(i)*2,7*i+2,-4+Math.abs(i)*2);
  P.circle(0,0,23,{a:.44});ctx.restore();
  P.ball(x-11,y+4,6);P.ball(x+10,y+4,6);
  for(const i of [-1,1])P.knot(x+10*i+2*world.dir,y+4,3);
  if(r.drive)P.arrow(x+world.dir*37,y,x+world.dir*68,y,{w:2.5});
}
function draw(f){
  P.ground(820,560,12);lens(f);
  label('Tick '+r.t,608,48,29,'center');
  light(512,121,r.beat,'Beacon','ash');light(704,121,!!r.drive,'Push','ember');
  P.seg(446,208,776,208,{a:.4});
  label(r.parked?'Parked':r.hold?'Holding phase':r.surprise?'Surprise':r.edit?'Refolding':r.pred?'In step':'Coasting',608,247,28,'center');
  label('Latest gap  ·  '+(r.gap??'—')+' ticks',608,288,21,'center');
  label('Ring period  ·  '+(r.n*2)+' ticks',608,319,21,'center');
  for(let i=0;i<2;i++)P.seg(35,398+i*6,785,398+i*6,{w:1.4});
  for(let i=0;i<=28;i++)P.seg(35+i*750/28,403,31+i*750/28,411,{a:.54});
  const old=rows.at(-2)?.x??r.x, x=old+(r.x-old)*f;
  bolt(35+750*x/2.8,369,x/.036);
  label('Beacon',26,462);label('Push',26,505);
  for(let i=0;i<32;i++){
    const row=rows[rows.length-32+i], px=139+20.4*i;
    if(row?.surprise){
      P.seg(px-5,523,px+5,533,{w:2});P.seg(px+5,523,px-5,533,{w:2});
    }
    if(row?.parked&&row.pred)P.circle(px,499,8,{w:2});
    for(const [name,y,tone] of [['beat',456,'ash'],['drive',499,'ember']]){
      if(row?.[name]) P.ball(px,y,8,{wash:tint(tone,.75)});
      else P.knot(px,y,1.8,row?.hold?.95:.33);
    }
    if(row?.edit) P.seg(px,440,px,514,{w:2});
  }
  label('×  miss',26,540,17);
}
function play(on){
  playing=on;then=performance.now();$('pause').textContent=on?'Pause':'Play';
  if(!on)draw(1);
}
// One 20 ms material update for every four 5 ms twin steps. The track
// feels the contact position alone. No clock or command enters the load.
function layTrack(twin,material){
  const step=twin.step.bind(twin);
  let sample=0,surfaceDrag=0;
  twin.step=cmd=>{
    if(sample++%4===0){
      const x=twin.observe().position[0], load=new Float64Array(29);
      for(let i=0;i<load.length;i++) load[i]=Math.max(0,1-Math.abs(10*x-i));
      const d=material.sites(twin,load,()=>Array.from(load,(_,i)=>({x:.2*i,y:0,z:0})));
      surfaceDrag=2*load.reduce((sum,w,i)=>sum+w*d[i],0);
    }
    return step(cmd,{surfaceDrag});
  };
}
function restart(on,shifted=false,material=window.HyperBench){
  world=window.CompiledTwin?new CompiledTwin():new Franken.World('position');lamp=new Franken.Lamp();
  if(material)layTrack(world.twin,material);
  if(shifted){lamp.next=1;lamp.shifted=true}
  rows=[];notes=[];hits=count=wrong=0;editAt=-20;
  controls();tick();play(on);
}
$('pause').onclick=()=>play(!playing);
$('step').onclick=()=>{play(false);tick()};
$('restart').onclick=()=>restart(true);
$('shift').onclick=()=>restart(true,true);
$('skip').onclick=()=>{lamp.skip=true;controls()};
for(const b of buttons)b.onclick=()=>{lamp.set(+b.dataset.n,r.t);controls()};
$('auto').onclick=()=>{lamp.set(r.t>=24&&r.t<84?12:8,r.t);lamp.auto=true;controls()};
function loop(now){
  if(playing){
    const f=(now-then)/+$('speed').value;
    if(f>=1) tick();
    else if(!reduced && f>=0)draw(f);
  }
  requestAnimationFrame(loop);
}
restart(!reduced);requestAnimationFrame(loop);
