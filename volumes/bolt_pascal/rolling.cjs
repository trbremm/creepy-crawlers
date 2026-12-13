'use strict';
const {Needs}=require('./snapshot/docs/bolt/echo.js');
const {Counter}=require('./snapshot/docs/decide/brain.js');
const {RollingBall,floors,dt}=require('./snapshot/docs/bolt/twin.js');
const assert=require('node:assert/strict');
const fs=require('node:fs');
function make(kind){
  if(kind==='direct')return s=>s;
  if(kind==='scalar'){
    let n=0;
    return s=>{n=Math.min(4,Math.max(-4,n+(s||-Math.sign(n))));return n;};
  }
  const tape=new Needs().counters[0];
  assert(tape instanceof Counter);
  const rest=tape.level();
  return s=>{
    const shift=tape.level()-rest;
    const dir=s||(Math.abs(shift)>.035?-Math.sign(shift):0);
    if(dir&&shift*dir<.22)tape.tick(dir>0);
    return (tape.level()-rest)/.06;
  };
}
function reflex(kind){
  const vote=make(kind);
  return (stop,v)=>{
    const s=Math.abs(v)>.015?Math.sign(v):0;
    const state=vote(s);
    const enough=kind==='direct'||s*state>=1.5;
    return {s,state,force:stop&&enough?-100*s:0};
  };
}
function trial(opts,arm){
  const {floor,stride,dir,task}=opts;
  const blocked=['blocked','glitch'].includes(task);
  const reversing=task==='reverse';
  const stopAt=reversing?55:35;
  const ball=new RollingBall(floors[floor]);
  ball.th=0;
  const controls=Object.fromEntries(['direct','scalar','tape'].map(k=>[k,reflex(k)]));
  let old=Math.round(ball.pos[0]*1000),request=0,path=0,wrong=0,effort=0,priorSign=0;
  const trace=[];
  for(let t=0;t<stopAt+30;t++){
    if(t%stride===0){
      const pos=Math.round(ball.pos[0]*1000)+(task==='glitch'&&t===stopAt?4*dir:0);
      const v=(pos-old)/1000/(dt*stride);
      old=pos;
      const stop=t>=stopAt;
      const choices=Object.fromEntries(Object.entries(controls).map(([k,c])=>[k,c(stop,v)]));
      const drive=t<30?dir*100:reversing||blocked?(blocked?1:-1)*dir*100:0;
      request=stop?(choices[arm]?.force||0):drive;
      // Ground truth is for scoring only.
      const truth=ball.velocity[0];
      trace.push({t,v,truth,request,choices,priorSign});
      priorSign=Math.sign(request);
      for(const c of Object.values(choices))assert(!c.force||(stop&&v*c.force<0));
    }
    if(t>=stopAt){wrong+=Number(request*ball.velocity[0]>0);effort+=request**2;}
    const before=ball.pos[0];
    if(!blocked)ball.step(request,request);
    if(t>=stopAt)path+=Math.abs(ball.pos[0]-before);
    assert(!ball.hitWall);
  }
  return {arm,path,wrong,effort,trace,stopAt};
}
function batch(){
 const rows=[];
 for(const stride of [1,5])for(const floor of ['nominal','slick'])for(const dir of [-1,1])
 for(const task of ['coast','blocked','glitch','reverse']){
    const opts={stride,floor,dir,task};
    const r={opts};
    for(const k of ['off','direct','scalar','tape']){
      r[k]=trial(opts,k);
      const a=r[k],b=r.off;
      assert.deepEqual(a.trace.filter(p=>p.t<a.stopAt),b.trace.filter(p=>p.t<b.stopAt));
      assert.deepEqual(a.trace.find(p=>p.t===a.stopAt).choices,b.trace.find(p=>p.t===b.stopAt).choices);
    }
    rows.push(r);
 }
 return rows;
}
if(require.main===module)fs.writeFileSync(process.argv[2],JSON.stringify(batch()),{flag:'wx'});
module.exports={reflex,trial};
