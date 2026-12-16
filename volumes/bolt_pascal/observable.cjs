'use strict';
// Read-only instruments around the original moving pilot. No observer feeds it.
const fs=require('node:fs'),assert=require('node:assert/strict');
const {RollingBall}=require('./snapshot/docs/bolt/twin.js');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const move=RollingBall.prototype.step,think=Pilot.prototype.step;
let trace,body;
RollingBall.prototype.step=function(...args){
  move.apply(this,args);
  body={motor:this.motors.slice(),rim:this.rim.slice()};
};
Pilot.prototype.step=function(p){
  const out=think.call(this,p);
  trace.push({...body,t:p.tick,x:p.pose.pos[0],vx:p.pose.velocity[0],acc:p.acc.slice(),
              xMM:Math.round(p.pose.pos[0]*1000),pulse:out.pulse,motorVote:out.motor,
              brain:[out.recent,out.older,out.prior,out.hunger,out.fatigue,out.flee,out.rest]});
  return out;
};
const {sim}=require('./half.cjs');
const fixtures=require('./results/half.json').filter(r=>!r.ineligible);
const pairs=[];
try{
 for(const r of fixtures){
  const t=r.opts.taps[1],s=Math.sign(r.drop[0].slots[0].command);
  const pair={opts:r.opts,fresh:r.fresh,commandSign:s};
  for(const fault of ['drop','lost']){
   trace=[];
   const q=sim(r.opts,fault,0);
   assert.deepEqual(JSON.parse(JSON.stringify(q)),r[fault][0]);
   const a=trace[t-5],b=trace[t],c=trace[t+5];
   const progress=b.xMM-a.xMM,latest=c.xMM-b.xMM;
   assert.equal(q.slots[1].v,latest);
   const features={locator:s*(latest-progress),acc:s*c.acc[0],
     velocity:s*(Math.round(c.vx*100)-Math.round(b.vx*100))};
   pair[fault]={features,rows:trace.slice(t-5,t+6)};
  }
  const x=pair.drop.rows,y=pair.lost.rows;
  assert.deepEqual(x.slice(0,6),y.slice(0,6));
  pair.first={};
  for(const k of Object.keys(x[0])){
   const i=x.findIndex((v,j)=>JSON.stringify(v[k])!==JSON.stringify(y[j][k]));
   pair.first[k]=i<0?null:(i-5)*20;
  }
  pairs.push(pair);
 }
}finally{RollingBall.prototype.step=move;Pilot.prototype.step=think;}
const train=pairs.filter(p=>!p.fresh),exam=pairs.filter(p=>p.fresh);
const summary={};
for(const k of ['locator','acc','velocity']){
 const score=(d,cut)=>{
   const dropped=d.filter(p=>p.drop.features[k]<=cut).length;
   const delivered=d.filter(p=>p.lost.features[k]>cut).length;
   return {dropped,delivered,correct:dropped+delivered,n:d.length*2};
 };
 const vals=train.flatMap(p=>[p.drop.features[k],p.lost.features[k]]);
 const cuts=[Math.min(...vals)-1,...new Set(vals)].sort((a,b)=>a-b);
 const cut=cuts.reduce((a,b)=>score(train,b).correct>score(train,a).correct?b:a);
 const select=p=>p.drop.features[k]===p.lost.features[k];
 const report=summary[k]={cut,prior:score(train,cut),fresh:score(exam,cut),same:exam.filter(select).length};
 for(const floor of ['nominal','slick'])report[floor]=score(exam.filter(p=>p.opts.floor===floor),cut);
 for(const c of ['drop','lost']){
  const picked=fixtures.filter(r=>r.fresh).map((r,i)=>r[c][exam[i][c].features[k]<=cut?50:0]);
  report[c]={returns:picked.filter(q=>q.final<0).length,wrong:picked.reduce((s,q)=>s+q.slots[1].wrong,0)};
 }
}
console.log(summary);
console.log(Object.fromEntries(Object.keys(exam[0].first).map(k=>[k,exam.filter(p=>p.first[k]===null).length])));
const example=pairs.find(p=>p.opts.world===97810&&p.opts.floor==='nominal');
console.log(example.first,example.drop.features,example.lost.features);
fs.writeFileSync(process.argv[2],JSON.stringify({summary,pairs}),{flag:'wx'});

