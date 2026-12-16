'use strict';
const $=id=>document.getElementById(id);
const ctx=document.querySelector('canvas').getContext('2d');
ctx.scale(2,2);
const P=Pyro.kit(ctx), K=Knocks, world=new Franken.World('position');
const names=Object.keys(K.words), lessons=[0,4,1,2], samples=new Map();
let round,line,heard,read,trace,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches;
function say(name,loss){
  const ps=K.example(K.words[name]).filter((_,j)=>j!==loss);
  return ps.map(t=>t-ps[0]);
}
function refresh(){
  trace=null;
  $('verdict').textContent='Listen grows any remaining rows first. These readings leave the motor alone.';
  $('teach').disabled=round===lessons.length;
  $('progress').textContent='Round '+round+' / 4 · '+line.branches.size+' words · '+line.sites.length+' delay sites';
  heard=[];read=null;
  $('reply').textContent='Try stop, then here. The fourth knock was present in every lesson.';
  draw();
}
function reset(){
  HyperBench.clear();
  line=world.growEar();
  round=0;
  for(const name of names)samples.set(name,[]);
  refresh();
}
$('erase').onclick=reset;
$('teach').onclick=()=>{
  for(const name of names){
    const rows=samples.get(name);
    rows.push(say(name,lessons[round]));
    const shapes=K.assemble(rows);
    if(shapes.length===1&&!line.branches.has(name))line.teach(name,shapes[0]);
  }
  round++;
  refresh();
};
$('send').onclick=()=>{
  trace=null;
  $('verdict').textContent='Listen to run the stationary sensor again.';
  heard=say($('word').value,+$('loss').value);
  read=world.hearWord(heard);
  $('reply').textContent=read.answer?
    'Heard “'+read.answer+'”. First match '+read.peaks[0].lag+' ms after the last knock.':
    'No unique match. The ball keeps its previous instruction.';
  draw();
};
const channels=Array.from({length:TapEarWeights.hard.H},()=>new Float64Array(16));
const sites=TapEar.sphere(16,716);
const shell=[{r:sites.map(([x,y])=>Math.hypot(x,y)),th:sites.map(([x,y])=>Math.atan2(y,x)),z:sites.map(v=>v[2])}];
function receptors(h){
  return channels.map((column,c)=>{
    for(let i=0;i<column.length;i++)column[i]=h[i][c];
    return HyperBench.volume(column,column,shell);
  });
}
function listen(){
  while(round<lessons.length)$('teach').click();
  const seed=+$('scene').value;
  const [name,loss,target]=seed===14629107?['again',3,1]:['here',0,4];
  const R=TapEar.rng(seed+998000),full=K.example(K.words[name],50,R);
  const start=R.uniform(1.13,1.34),taps=full.map(t=>start+t/1000);
  const gains=taps.map((_,i)=>i===loss?0:i===target?+$('gain').value/100:1);
  const rec=TapEar.record('phrase',.25,seed,null,taps,gains);
  const {p,pulses}=TapEar.listen(TapEarWeights.hard,rec.rows,16,716,receptors);
  const times=rec.rows.map(r=>r.t*1000),hard=pulses.map(t=>t*1000);
  const mask=line.probe(hard,times),q=K.strongest(mask,p);
  const accepted=q?.score>.2;
  heard=accepted?q.ps:hard;
  read=line.hear(heard);
  trace={times,p,mask,chosen:accepted?q.t:null};
  const result=read.answer?'“'+read.answer+'”':'no word';
  $('gainText').textContent=$('gain').value+'%';
  $('verdict').textContent=rec.taps.length+' physical knocks, '+hard.length+' detections. '+
    (q?'Compatible peak '+q.score.toFixed(3)+'. ':'')+'Ear says '+result+'. Motor unchanged.';
  $('reply').textContent='Send to return to exact timing.';
  draw();
}
$('listen').onclick=listen;
$('scene').onchange=$('gain').oninput=listen;
function draw(){
  P.ground(760,480,3);
  const label=(s,x,y,size=23)=>P.label(s,x,y,{size,bold:true});
  const X=t=>150+2.36*t;
  const winner=line.branches.get(read?.answer);
  const end=winner?.contacts.at(-1)??(heard.at(-1)||0)/K.step;
  const ages=heard.map(t=>(heard.at(-1)-t+(winner?read.peaks[0].lag:0))/K.step);
  if(trace){
    label('Score',22,48);
    const tx=t=>150+(t-1000)*.18,ty=p=>98-78*p;
    for(const level of [.2,.5])P.seg(150,ty(level),726,ty(level),{a:.55});
    trace.times.forEach((t,i)=>{
      if(t<1000||t>4200)return;
      const x=tx(t),y=ty(trace.p[i]);
      if(trace.mask[i]?.answer)P.ball(x,111,3,{wash:Pyro.tint('moss',.9)});
      P.knot(x,y,2);
      if(t===trace.chosen)P.ball(x,y,9,{wash:Pyro.tint('ember',.35)});
    });
  }else{
  label('Heard',22,48);
  if(!heard.length)label('Send a word to test the ear',150,48,21);
  for(const a of ages){
    const x=X(end-a);
    if(winner)P.seg(x,64,x,134+60*names.indexOf(winner.label),{a:.38});
    P.ball(x,48,13,{wash:Pyro.tint('ash',.8)});
  }
  for(let i=0;i<=4;i++){
    const x=X(50*i);
    P.seg(x,86,x,94);
    label((i/2)+' s',x-11,105,17);
  }
  }
  names.forEach((name,i)=>{
    const y=145+i*60,b=line.branches.get(name);
    label(name,22,y,26);
    if(!b){
      const rows=samples.get(name), n=K.assemble(rows).length;
      label(n?n+' shapes still fit':round?'Need a different shape':'Waiting for a lesson',150,y,20);
      return;
    }
    const last=b.contacts.at(-1);
    P.seg(X(0),y,X(last),y,{w:b===winner?4:2});
    for(const c of b.contacts){
      const x=X(last-c);
      P.ball(x,y,14,{wash:Pyro.tint('ochre',.15)});
      if(b===winner&&ages.some(a=>a>=c&&a<=c+K.width))
        P.ball(x,y,9,{wash:Pyro.tint('ember',1)});
    }
  });
  const x=35+world.twin.observe().position[0]*248;
  P.ball(x,413,26,{wash:Pyro.tint('ash',.28)});
  for(const d of [-1,1])P.knot(x+d*9+world.dir*3,411,4);
  P.seg(30,440,730,440,{w:3});
  for(let j=0;j<35;j++)P.seg(36+j*20,445,30+j*20,453);
  $('motor').textContent=(world.parked?'Pushes off':'Pushes on')+' · tick '+world.brain.t;
  $('pause').textContent=playing?'Pause':'Play';
}
function tick(){world.tick((world.brain.t+1)%8===0);draw();}
$('pause').onclick=()=>{playing=!playing;draw();};
$('step').onclick=()=>{playing=false;tick();};
world.tick(true);
reset();
setInterval(()=>{if(playing)tick();},135);
