'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const rows=require('./results/arrived_steer.json'),report={};
for(const fresh of [false,true]){
 const d=rows.filter(r=>r.fresh===fresh),a=d.flatMap(r=>r.cases.map(q=>({...q,world:r.opts.world,base:r.base})));
 const countSet=g=>new Set(g.map(r=>r.world)).size;
 const summarize=g=>{
   const out={branches:g.length,starts:countSet(g),ordinary:g.filter(r=>r.base<0).length};
   for(const k of Object.keys(g[0].finals)){
     const n=f=>g.filter(f).length;
     const mean=f=>g.reduce((z,r)=>z+f(r),0)/g.length;
     const wins=r=>r.finals[k]<0&&r.finals.ideal>=0,losses=r=>r.finals[k]>=0&&r.finals.ideal<0;
     out[k]={ok:n(r=>r.finals[k]<0),save:n(wins),lose:n(losses),winningStarts:countSet(g.filter(wins)),losingStarts:countSet(g.filter(losses)),
       mm:mean(r=>1000*(r.finals.ideal-r.finals[k])),changed:n(r=>String(r.controls[k])!==String(r.controls.ideal)),
       meanWheelDelta:mean(r=>r.controls[k].reduce((z,v,i)=>z+Math.abs(v-r.controls.ideal[i]),0)/2),
       effort:mean(r=>r.controls[k].reduce((z,v)=>z+v*v,0)*2.5)};
   }
   return out;
 };
 const tables=report[fresh?'fresh':'prior']={all:summarize(a)};
 console.log(fresh,d.length,a.length,tables.all.starts,tables.all.ordinary);
 for(const k of Object.keys(a[0].finals))console.log(k,...Object.values(tables.all[k]).map(x=>Number(x.toFixed(3))));
 for(const delay of [40,100])for(const drop of [false,true]){
   const g=a.filter(q=>q.delay===delay&&q.drop===drop);
   const v=tables[delay+'_'+drop]=summarize(g);
   console.log(delay,drop,...Object.keys(g[0].finals).map(k=>v[k].ok));
 }
 for(const r of a){
  assert.equal(20*r.position,3100+r.delay);
  for(const w of Object.values(r.controls))assert(w.every(x=>Number.isInteger(x)&&Math.abs(x)<=255));
  const other=a.find(v=>v.world===r.world&&r.delay!==v.delay&&r.drop===v.drop);
  if(r.drop)assert.deepEqual(r.controls.repeat,other.controls.repeat);
 }
}
fs.writeFileSync(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'});
