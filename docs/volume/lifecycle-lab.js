'use strict';
const el=id=>document.getElementById(id);
const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
ctx.scale(2,2);
const p=Pyro.kit(ctx);
const tint=v=>v<0?'ash':'ember';
const label=(s,x,y,size=20,align='left')=>p.label(s,x,y,{align,size,bold:true});
const xy=o=>[43+53*o.x,174-43*o.y];
let animal;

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

let state,historyRows,injured;
const pct=v=>Math.round(100*v)+'%';
function preview(){
  const {b,g}=pond.lines[el('seed').value],next=structuredClone(state),track=[];
  const w={...pond.world.tides[historyRows.length]};
  if(injured)w.shock=.85;
  const r=pond.tide(next,b,g,w,-1,{cold:!el('copy').checked},el('mode').value||null,track);
  return {next,r,w,track};
}
globalThis.addEventListener?.('davinci-redraw', () => paint());
function paint(){
  const n=historyRows.length,done=n===24;
  const {r,w,track}=done?historyRows[23]:preview();
  const meals=historyRows.filter(h=>h.r.meal).length;
  p.ground(760,540,47);
  label(done?'Lifetime complete':'Preview  ·  tide '+(n+1),24,35,23);
  label(meals+' meals banked',393,35,21,'center');
  label('Net  '+state.reserve.toFixed(2),734,35,22,'right');
  p.seg(22,51,738,51,{a:.38});
  ctx.save();ctx.beginPath();ctx.rect(12,53,736,249);ctx.clip();
  for(let i=0;i<17;i++){
    const x=(i*167)%780-65,y=65+i*13.7;
    p.arrow(x,y,x+48,y,{a:.21,w:1,seed:30+i});
  }
  for(const sign of [-1,1]){
    const [x,y]=xy({x:w.x,y:sign*w.y}),flavor=sign*w.top;
    for(let j=3;j>=1;j--)p.circle(x,y,34*j,{ry:22*j,seed:j+3,a:.13,wash:Pyro.tint(tint(flavor),.07)});
    berry(x,y,flavor,14);
  }
  const route=track.map(([x,y])=>xy({x,y}));
  p.line(route,{w:2.5,a:.85,seed:30});
  for(let i=0;i<route.length;i+=3)p.knot(...route[i],2,.65);
  const reach=pond.lines[el('seed').value].b.reach;
  animal={cells:[null,{id:1,y:reach,signal:-1},{id:2,y:-reach,signal:1}]};
  const [x,y]=track[Math.floor(track.length*.44)];
  swimmer({x,y,t:track.length,stage:true,taste:r.taste});
  ctx.restore();
  p.seg(22,306,738,306,{a:.38});
  label('Age '+r.age+'   ·   Injury '+pct(r.damage),24,342,22);
  label(r.action.toUpperCase(),380,342,25,'center');
  label('Taste   '+(r.taste<0?'blue':'red'),733,342,22,'right');
  label('Sensitivity   '+pct(r.before)+' → '+pct(r.gain),24,383,21);
  label(r.pairs+(r.pairs===1?' pair':' pairs'),380,383,21,'center');
  label('Cost   '+r.cost.toFixed(3),733,383,21,'right');
  p.seg(22,407,738,407,{a:.38});
  label('Past tides',24,440,20);
  label('R   repair      +   extend      N   new nose',735,440,18,'right');
  for(let i=0;i<24;i++){
    const row=historyRows[i]?.r,xx=35+30*i;
    p.circle(xx,473,10,{a:row?1:.32,wash:row?Pyro.tint(row.meal?'moss':'ember',.7):undefined});
    if(row)label(({wait:'·',repair:'R',extend:'+',replace:'N'})[row.action],xx,513,19,'center');
    else if(i===n)p.knot(xx,473,4);
  }
  el('note').textContent=(done?'Last tide':el('mode').value?'Your override':'Its choice')+' — '+r.action+
    '. '+(r.meal?'Blue meal earned.':r.ate?'Red berry taken. No credit.':'Both berries missed.')+
    ' Upkeep costs '+r.upkeep.toFixed(3)+'.';
  canvas.setAttribute('aria-label',n+' tides complete. '+el('note').textContent);
  el('hit').textContent=injured?'Undo injury':'Injure nose';
  for(const id of ['step','finish','mode','copy','hit'])el(id).disabled=done;
}
function advance(){
  const h=preview();state=h.next;historyRows.push(h);
  injured=false;el('mode').value='';
}
function start(n){
  state=pond.begin(-1);historyRows=[];injured=false;el('mode').value='';
  while(historyRows.length<n)advance();
  paint();
}
el('hit').onclick=()=>{injured=!injured;paint();};
el('step').onclick=()=>{advance();paint();};
el('finish').onclick=()=>{while(historyRows.length<24)advance();paint();};
el('restart').onclick=()=>start(0);
el('mode').onchange=el('copy').onchange=paint;
el('seed').onchange=()=>start(2);
start(2);
