'use strict';
const {data,worlds,makeChooser,live,prepare,number}=forager;
const patches=worlds(780047,32,true);
const el=id=>document.getElementById(id);
const ctx=document.querySelector('canvas').getContext('2d');
ctx.scale(2,2);
const pen=Pyro.kit(ctx);

// Only these two small integer programs are exported to this lab.
function organ(side,image) {
  const program=data.programs[side];
  const {depth,width,steps,outputs}=prepare(program,[]);
  const ring=Array.from({length:depth},()=>Array(width));
  const delays=steps.flatMap(s=>s[2]).filter(a=>a[1]);
  let t=image?.age??0;
  if(image) delays.forEach(([slot,n],k)=>{
    for(let i=1;i<=Math.min(t,n);i++) ring[(t-i)%depth][slot]=number(image.queues[k][i-1]);
  });
  return {side,step(launch){
    const now=ring[t%depth];
    now[program.inputs.launch[0]]=launch;
    for(const [dest,fn,args] of steps)
      now[dest]=fn(...args.map(([slot,d,init])=>slot<0||t<d?init:ring[(t-d)%depth][slot]));
    t++;
    return now[outputs[0]];
  },swap(keep){
    const queues=delays.map(([slot,d,init])=>Array.from({length:d},(_,i)=>
      String(t<=i?init:ring[(t-i-1)%depth][slot])));
    const label=data.tables[side].index[JSON.stringify(queues)];
    if(label===undefined) throw Error('Memory outside verified map');
    return organ(1-side,keep?data.tables[1-side].images[label]:null);
  }};
}

function hatch(id,material=globalThis.HyperBench) {
  const trace=[], pulses=[], path=[[0,0]], target=patches[id][0];
  let active=organ(0), pose={x:0,y:0,h:0,food:0};
  const trial={material,start:0,onset:Infinity,chooser:makeChooser(data.chooser,true),
    organ(launch){const v=active.step(launch);pulses.push(+v);return v;}};
  const host=live(data.motor,patches[id],'live',null,trace,26,null,trial);
  return {trace,pulses,path,target,get pose(){return pose;},get side(){return active.side;},
    swap(keep){active=active.swap(keep);},
    step(){if(trace.length<40){pose=host.next().value;path.push([pose.x,pose.y]);}}};
}

let animal,timer=null;
window.addEventListener('davinci-redraw', () => draw());
function draw(){
  const {trace,pulses,path,target,pose,side}=animal, n=trace.length;
  const label=(s,x,y,size=21,align='left')=>pen.label(s,x,y,{size,align,bold:true});
  pen.ground(760,485,3);
  label(n===40?'Trial complete':'Next tick  '+n,25,36,24);
  label('Meals  '+pose.food,433,36,23,'right');
  pen.seg(451,20,451,379,{a:.4});
  const positions=[...path,target];
  const bounds=[0,1].map(i=>[Math.min(...positions.map(p=>p[i])),Math.max(...positions.map(p=>p[i]))]);
  const scale=Math.min(43,340/(bounds[0][1]-bounds[0][0]),240/(bounds[1][1]-bounds[1][0]));
  const map=([x,y])=>[226+(x-(bounds[0][0]+bounds[0][1])/2)*scale,213-(y-(bounds[1][0]+bounds[1][1])/2)*scale];
  for(let i=0;i<10;i++)for(let j=0;j<8;j++)pen.knot(25+i*43,62+42*j,1,.22);
  const [fx,fy]=map(target);
  pen.circle(fx,fy,.8*scale,{wash:Pyro.tint('ember',.09)});
  if(!pose.food){
    pen.ball(fx,fy,10,{wash:Pyro.tint('ember',.82)});
    pen.seg(fx,fy-7,fx+6,fy-17,{w:2});
  }else label('Eaten',fx,fy-16,18,'center');
  path.forEach((p,i)=>{if(i)pen.seg(...map(path[i-1]),...map(p),{w:2,a:.65});});
  const [x,y]=map(path.at(-1));
  ctx.save();ctx.translate(x,y);ctx.rotate(-pose.h);
  for(const s of [-1,1]){
    for(let k=-1;k<=1;k++)pen.tube([[5*k,0],[10*k,s*12],[12*k-6,s*(17+2*Math.cos(n+k))]],1.3,{seed:k+4});
    pen.seg(8,0,22,10*s);
  }
  for(const k of [-1,0,1])pen.ball(9*k,0,k===-1?9:7,{wash:Pyro.tint('sea',.7)});
  ctx.restore();
  const cells=trace.at(-1)?.cells??[];
  label('Motor cells   /   '+cells.length,474,36);
  const span=Math.max(1,...cells.flatMap(c=>[Math.abs(c.x),Math.abs(c.y)]));
  const place=c=>[600+88*c.x/span,155-88*c.y/span];
  for(const c of cells)for(const id of c.inputs){
    const src=cells.find(o=>o.id===id);
    if(src)pen.seg(...place(src),...place(c),{a:.4});
  }
  for(const c of cells)pen.ball(...place(c),c.id===0?12:8,{seed:12+c.id,
    wash:Pyro.tint(c.signal<0?'ember':'sea',.2+.65*Math.abs(c.signal))});
  pen.seg(470,270,735,270,{a:.4});
  label(side?'Countdown':'Delay taps',474,306,25);
  label('Pulse  '+(pulses.at(-1)?'on':'off'),474,347);
  pen.ball(690,338,16,{wash:Pyro.tint('ember',pulses.at(-1)?.9:.05)});
  pen.seg(22,386,738,386,{a:.4});
  label('Pulse history',25,417,19);
  for(let i=0;i<40;i++){
    const x=29+18*i;
    if(pulses[i])pen.ball(x,449,7,{wash:Pyro.tint('ember',.8)});
    else pen.knot(x,449,i<n?3:1.6,i<n?.75:.25);
  }
  for(const id of ['step','play','transfer','cold'])el(id).disabled=n===40;
}
function pause(){clearInterval(timer);timer=null;el('play').textContent='Play';}
function tick(){animal.step();if(animal.trace.length===40)pause();draw();}
function restart(ready){
  pause();animal=hatch(+el('world').value);
  if(ready)while(animal.trace.length<40 && animal.pulses.filter(Boolean).length<2)animal.step();
  el('note').textContent=ready?'Paused inside the pulse.':'Ready to move.';
  draw();
}
el('play').onclick=()=>{
  if(timer)return pause();
  el('note').textContent='';el('play').textContent='Pause';timer=setInterval(tick,220);
};
el('step').onclick=()=>{pause();el('note').textContent='';tick();};
el('ready').onclick=el('world').onchange=()=>restart(true);
el('restart').onclick=()=>restart(false);
for(const id of ['transfer','cold'])el(id).onclick=()=>{
  animal.swap(id==='transfer');
  el('note').textContent=(id==='transfer'?'Transferred':'Cleared')+' before tick '+animal.trace.length;
  draw();
};
restart(true);
