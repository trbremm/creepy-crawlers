'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {RollingBall}=require('./snapshot/docs/bolt/twin.js');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const move=RollingBall.prototype.step,step=Pilot.prototype.step;
const {cut,rows}=require('./results/observable_exam.json');
let trace;
Pilot.prototype.step=function(p){
 trace.push({acc:p.acc,loc:Math.round(1000*p.pose.pos[0])});
 return step.call(this,p);
};
const {sim}=require('./half.cjs');
function trial(r,fault,width){
 const {opts}=r,t=opts.taps[1];
 const cmd=r[fault].cmd;
 const dv=.035*.02*9.81*Math.sign(cmd)*(fault==='drop'?1:-1);
 let tick;
 RollingBall.prototype.step=function(l,h){
   move.call(this,l,h);
   tick++;
   if(tick>t+5-width&&tick<=t+5){
     this.velocity[0]+=dv;
     this.rim[0]+=dv;
   }
 };
 function execute(force){
   trace=[];tick=-1;
   const result=sim(opts,fault,force);
   assert.equal(result.slots[0].command,cmd);
   return {result,prior:trace.slice(0,t+6)};
 }
 const a=execute(0),b=execute(50);
 assert.deepEqual(a.prior,b.prior);
 const read=a.prior.at(-1).acc[0]*Math.sign(cmd);
 const v=a.result.slots[1].v,initial=a.result.slots[0].v;
 const out={read,retry:read<=cut,initial,v,cmd,dv,width,zero:a.result.final,half:b.result.final,
  sent:b.result.slots[1].sent,wrong:b.result.slots[1].wrong,packets:a.prior.slice(-6)};
 if(!width){
   assert.equal(read,r[fault].read[1]);
   assert.equal(out.zero,r[fault].zero);assert.equal(out.half,r[fault].half);
 }
 return out;
}
const records=[];
try{
 for(const r of rows.filter(x=>!x.ineligible)){
   const row={opts:r.opts};
   for(const fault of ['drop','lost']){
     row[fault]=[0,1,5].map(w=>trial(r,fault,w));
   }
   records.push(row);
 }
}finally{RollingBall.prototype.step=move;Pilot.prototype.step=step;}
fs.writeFileSync(process.argv[2],JSON.stringify({cut,records}),{flag:'wx'});
