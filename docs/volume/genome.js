'use strict';
const el = id => document.getElementById(id);
const canvas = document.querySelector('canvas'), ctx = canvas.getContext('2d');
ctx.scale(2,2);
const pen = Pyro.kit(ctx);
const ops = {add:(a,b)=>a+b, mul:(a,b)=>a*b, half:a=>-a, select:(f,a,b)=>f?a:b};
function literal(v) {
  if(typeof v!=='string') return v;
  const [a,b=1]=v.split('/');
  return a/b;
}
// Interpreter for the four scalar operations in the emitted programs.
function runner({program:p,cells}) {
  const slots = Array.from({length:cells},(_,i)=>p.names.indexOf('root/c'+i));
  let prev=null;
  return open=>{
    const row=[];
    row[p.inputs.open[0]]=open;
    for(const [dest,op,args] of p.steps){
      row[dest]=ops[op](...args.map(([slot,delay,init])=>
        slot<0 || (delay && !prev) ? literal(init) : (delay?prev:row)[slot]));
    }
    prev=row;
    return {lamp:row[p.outputs.flash[0]],cells:slots.map(i=>row[i])};
  };
}
function choose(period){
  const valid=bank.filter(c=>{
    const next=runner(c);
    for(let i=0;i<=4*period;i++) if(next(false).lamp!==+(i%period===0)) return false;
    return true;
  });
  return valid.sort((a,b)=>a.program.steps.length-b.program.steps.length ||
                       a.program.names.length-b.program.names.length)[0];
}
let build, points, next, frame, tick, moves, history, open, playing=true, timer;
function message(stage,title,text){
  el('phase').textContent=stage;
  el('heading').textContent=title;
  el('note').textContent=text;
}
// This receiver is downstream of the signed pulse. It cannot change
// the compiler, contact, sign or timing of the exact clock.
let patch;
function freshDetector(){
  patch={remaining:0,bright:false,flashes:0,seen:0};
  el('detector').textContent='Waiting for the first flash';
}
function expose(lamp){
  if(lamp){patch.flashes++;patch.remaining=+el('glow').value;}
  const bend=HyperBench.point(patch,Number(patch.remaining>0))/.05;
  if(patch.remaining)patch.remaining--;
  if(bend>=.15&&!patch.bright)patch.seen++;
  patch.bright=bend>=.15;
  el('detector').textContent=patch.flashes+' sent · '+patch.seen+' detected · '+(patch.bright?'lit':'dark');
}
document.querySelector('[data-material]').addEventListener('materialclear',()=>{patch.bright=false;});
el('burst').onclick=()=>{
  play(false);
  while(points.length<build.cells||moves<build.moves.length)advance(false);
  for(let i=0;i<8*Number(el('period').value);i++)advance(false);
  paint();
};
function reset(){
  freshDetector();
  build=choose(+el('period').value);
  next=runner(build);
  history=[]; tick=-1; points=[[0,0]]; moves=0; frame=null; open=false;
  el('contact').textContent='Open tip';
  el('cost').textContent=build.cells+' cells  ·  '+build.program.steps.length+' operations per tick';
  message('01   /   Grow','One cell starts the chain','Each new cell buds from the last. The compiler has tested which length can produce your beat.');
  paint();
}
function advance(render=true){
  if(points.length<build.cells){
    points.push([points.length,0]);
    message('01   /   Grow',points.length+' of '+build.cells+' cells','The new cell takes its signal from the cell before it, one tick later.');
  } else if(moves<build.moves.length){
    const [i,s]=build.moves[moves++], [x,y]=points[i];
    points=points.map(([a,b],j)=>j<=i?[a,b]:[x-s*(b-y),y+s*(a-x)]);
    message('02   /   Fold','Bend at cell '+(i+1),moves===build.moves.length?
      'The two ends are neighbours. Now the pulse has a way back.':'A quarter turn swings the rest of the chain towards the first cell.');
  } else {
    tick++;
    frame=next(open);
    expose(frame.lamp);
    history.push(frame.lamp);
    if(history.length>25) history.shift();
    const alive=frame.cells.some(Boolean), twisted=build.sign<0;
    message('03   /   Run',!alive?'The pulse is gone':frame.lamp?'The lamp flashes':frame.cells[0]<0?'A quiet return':'Tick '+tick,
      !alive?'Close the tip and send another pulse.':twisted?
      'The tip reverses the sign. Watch the blue minus return quietly. The next lap brings a warm plus and lights the lamp.':
      'The tip keeps the sign. Each trip around the chain lights the lamp once.');
  }
  if(render)paint();
}
globalThis.addEventListener?.('davinci-redraw', () => paint());
function paint(){
  const joined=moves===build.moves.length;
  el('contact').disabled=el('seed').disabled=!joined;
  pen.ground(760,485,3);
  const label=(s,x,y,size=21,align='left')=>pen.label(s,x,y,{size,align,bold:true});
  label(tick<0?'Building the loop':'Tick '+tick,30,39,24);
  label(!joined?'Growing tip':open?'Tip open':build.sign<0?'Twisted return':'Plain return',730,39,22,'right');
  for(let i=0;i<15;i++)for(let j=0;j<7;j++)pen.knot(44+i*48,73+j*45,1.05,.23);
  const w=Math.max(...points.map(p=>p[0])), h=Math.max(...points.map(p=>p[1]));
  const unit=Math.min(170,610/Math.max(1,w),200/Math.max(1,h));
  const xy=points.map(([x,y])=>[380+(x-w/2)*unit,213+(y-h/2)*unit]);
  const r=Math.min(30,unit*.31);
  const [a,b]=xy[0], [u,v]=xy.at(-1);
  if(joined){
    const mid=(b+v)/2;
    if(!open){
      pen.tube([[u,v],[a,b]],6,{seed:85});
      if(build.sign<0)for(let k=-1;k<=1;k++)pen.seg(a-11,mid+7*k+4,a+11,mid+7*k-4,{w:2});
    }else{
      pen.seg(a-9,mid-9,a+9,mid+9,{w:3});
      pen.seg(a-9,mid+9,a+9,mid-9,{w:3});
    }
  }
  for(let i=1;i<xy.length;i++){
    const [x,y]=xy[i-1],[X,Y]=xy[i];
    pen.tube([[x,y],[X,Y]],Math.min(7,r*.3),{seed:50+i});
    const mx=(x+X)/2,my=(y+Y)/2;
    pen.arrow(mx-(X-x)*.09,my-(Y-y)*.09,mx+(X-x)*.09,my+(Y-y)*.09,{w:1.6});
  }
  xy.forEach(([x,y],i)=>{
    const val=frame?.cells[i]||0, tint=val>0?'ember':'ash';
    if(val)pen.circle(x,y,r+6,{wash:Pyro.tint(tint,.23),seed:120+i});
    pen.ball(x,y,r,{seed:i+33,wash:val?Pyro.tint(tint,.64):undefined});
    label(val?(val>0?'+':'−'):String(i+1),x,y+r*.25,val?r*1.25:r*.76,'center');
  });
  if(joined){
    const on=frame?.lamp;
    const y=b-r-24;
    pen.seg(a,y,a,b-r);
    if(on)for(let i=0;i<12;i++){
      const p=i*Math.PI/6;
      pen.seg(a+16*Math.cos(p),y+16*Math.sin(p),a+23*Math.cos(p),y+23*Math.sin(p));
    }
    pen.ball(a,y,12,{wash:Pyro.tint('ember',on?.85:.06)});
    label('lamp',a+30,y+6,19);
    label('tip',u,v+r+28,19,'center');
  }
  pen.seg(28,391,732,391,{a:.4});
  label('Lamp history',30,426,19);
  for(let i=0;i<25;i++){
    const x=185+i*22, y=420;
    if(history[i])pen.ball(x,y,8,{wash:Pyro.tint('ember',.75)});
    else pen.knot(x,y,i<history.length?3:1.5,i<history.length?.72:.3);
    const t=tick-history.length+1+i;
    if(i<history.length && (history[i]||i===history.length-1 && !history[i-1]))
      label(String(t),x,451,16,'center');
  }
  canvas.setAttribute('aria-label','Tick '+tick+', cells '+points.length+', lamp '+(frame?.lamp?'on':'off'));
}
function play(on){
  playing=on;
  clearInterval(timer);
  if(on)timer=setInterval(advance,530);
  el('pause').textContent=on?'Pause':'Play';
}
el('period').onchange=el('grow').onclick=()=>{reset();play(true)};
el('pause').onclick=()=>play(!playing);
el('step').onclick=()=>{play(false);advance()};
el('seed').onclick=()=>{freshDetector();tick=-1;history=[];next=runner(build);advance()};
el('contact').onclick=()=>{
  open=!open;
  el('contact').textContent=open?'Close tip':'Open tip';
  paint();
};
reset();
play(!matchMedia('(prefers-reduced-motion: reduce)').matches);
