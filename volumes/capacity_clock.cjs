/* Same-state survival and heading check for the surprising #47 result. */
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {live}=require('./genome_buds.cjs');
const {worlds}=require('./genome_foragers.cjs');
const {records,offsets}=require('./results/genome_capacity.json');
const {results}=require('./results/capacity_transfer.json');
const chosen=r=>r.job==='capacity'&&r.seed===47;
const g=records.find(chosen).best.g, tests=results.find(chosen).tests;
const ws=worlds(6830000,128,true);
const path=(w,onset)=>{
  const frames=[];
  live(g,w,'live',null,frames,26,null,{start:40,onset});
  return frames;
};
const count=(f)=>ws.filter((w,i)=>f(baseline[i])).length;
const baseline=ws.map(w=>path(w,Infinity));
const survival=[5,10,15,20,30,39,40,45,46,50,55,60].map(t=>({
  t,seed:count(a=>a[t].cells[0]?.id===0),connected:count(a=>a[t].cells[0]?.id===0&&a[t].cells[0].inputs.length),
  headingDeg:baseline.reduce((s,a)=>s+a[t].h*180/Math.PI,0)/ws.length}));
const forks=offsets.map((t,i)=>{
  let changed=0,dead=0,heading=0,aliveEnd=0;
  for(let j=0;j<ws.length;j++){
    const a=path(ws[j],t),b=baseline[j];
    assert.deepEqual([a[40].x,a[40].y],tests[0].raw[j][i]);
    const split=a.findIndex((f,k)=>f.turn!==b[k].turn);
    if(split!==-1)assert(split>t);
    changed+=Number(split===t+1);
    aliveEnd+=Number(a[40].cells[0]?.id===0);
    dead+=Number(b[40+t+1].cells[0]?.id!==0);
    heading+=a[40].h*180/Math.PI/ws.length;
  }
  return {offset:t,immediateChanges:changed,aliveEnd,lateDeadAtFirstDelivery:dead,heading};
});
console.table(survival);console.table(forks);
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify({survival,forks},null,2)+'\n',{flag:'wx'});
