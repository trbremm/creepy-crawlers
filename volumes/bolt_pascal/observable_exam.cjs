'use strict';
// A fixed reader chooses between two continuations with identical pre-action packets.
const fs=require('node:fs'),assert=require('node:assert/strict');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const orig=Pilot.prototype.step;
let acc;
Pilot.prototype.step=function(p){acc.push(p.acc[0]);return orig.call(this,p);};
const {sim}=require('./half.cjs');
const cut=require('./results/observable.json').summary.acc.cut;
const rows=[];
try{
 for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(let i=0;i<12;i++){
  const n=rows.length,t=145+(7*n)%10;
  const opts={seed,floor,taps:[105,t],length:240,mode:'hungry',strength:.18+.03*(n%5),
    world:110500+n,angle:Math.PI*2*((n*.61803398875+.17)%1)};
  const r={opts};rows.push(r);
  for(const fault of ['drop','lost']){
   acc=[];const zero=sim(opts,fault,0);
   const prior=acc.slice(0,t+6),cmd=zero.slots[0].command;
   if(!cmd){r.ineligible=true;break;}
   acc=[];const half=sim(opts,fault,50);
   assert.deepEqual(prior,acc.slice(0,t+6));
   const read=prior.slice(-2).map(x=>x*Math.sign(cmd));
   r[fault]={read,cmd,zero:zero.final,half:half.final,wrong:half.slots[1].wrong,
      retry:read.map(x=>x<=cut)};
  }
 }
}finally{Pilot.prototype.step=orig;}
const eligible=rows.filter(r=>!r.ineligible);
for(const fault of ['drop','lost']){
 const d=eligible.map(r=>r[fault]);
 for(const i of [0,1]){
  const count=f=>d.filter(f).length;
  console.log(fault,80+20*i,{n:d.length,retry:count(r=>r.retry[i]),zero:count(r=>r.zero<0),
   half:count(r=>r.half<0),rescues:count(r=>r.retry[i]&&r.zero>=0&&r.half<0),
   regressions:count(r=>r.retry[i]&&r.half>=0&&r.zero<0),
   wrong:d.reduce((s,r)=>s+(r.retry[i]?r.wrong:0),0),
   alwaysWrong:d.reduce((s,r)=>s+r.wrong,0)});
 }
}
fs.writeFileSync(process.argv[2],JSON.stringify({cut,rows}),{flag:'wx'});
