'use strict';
const fs=require('node:fs'), assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const original=Pilot.prototype.step;
const sign=v=>Math.abs(v)>.015?Math.sign(v):0;
const data=[];
for(const {opts,base} of require('./results/exam.json').records){
  const t=opts.taps[1];
  let actual;
  Pilot.prototype.step=function(packet){
    if(packet.tick===t){
      const {velocity:[x,y],th}=packet.pose;
      actual=x*Math.cos(th)+y*Math.sin(th);
    }
    return original.call(this,packet);
  };
  let rows;
  try { rows=run(opts).rows; } finally {Pilot.prototype.step=original;}
  assert.equal(rows[t+80].projection,base.final);
  const readings=rows.slice(0,t).map(r=>r.acc[0]);
  const first=rows.findIndex(r=>r.pulse);
  const estimate=(start,bias)=>readings.reduce((sum,x,i)=>
    i<start||(i>=first&&i<first+3)?sum:sum+.02*9.81*(x+bias),0);
  data.push({opts,actual,short:estimate(t-32,0),long:estimate(0,0),
    shortBias:estimate(t-32,.005),longBias:estimate(0,.005)});
}
for(const k of ['short','long','shortBias','longBias']){
  const count=f=>data.filter(r=>f(sign(r.actual),sign(r[k]))).length;
  console.log(k,{correct:count((x,y)=>x===y),miss:count((x,y)=>x&&!y),
    false:count((x,y)=>!x&&y),opposite:count((x,y)=>x*y<0)});
}
console.log(data.find(r=>sign(r.actual)!==sign(r.short)));
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
