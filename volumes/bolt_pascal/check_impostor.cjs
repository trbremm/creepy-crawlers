'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const data=require('./results/impostor.json'),report={};
const cohort=(rec,t)=>rec.packets.filter(p=>p.t<=t&&p.t%5===0);
for(const amp of [.145,.220]){
 const a=data.filter(q=>q.amp===amp).map(q=>q.records);
 const out=report[amp]={};
 for(const r of a)for(const k of ['spike','echo','early']){
   assert.deepEqual(cohort(r.true,150),cohort(r[k],150));
   for(const name of ['immediate','strong','quiet'])assert.deepEqual(r.true.phases[0].plans[name],r[k].phases[0].plans[name]);
 }
 for(const k of ['spike','echo','early'])out[k+'Same155']=a.filter(r=>JSON.stringify(cohort(r.true,155))===JSON.stringify(cohort(r[k],155))).length;
 for(const k of Object.keys(a[0])){
  const d=a.flatMap((r,i)=>r[k].phases.map((h,p)=>({i,h,p,q:r[k]})));
  const target=k==='true'?150:k==='early'?153:0;
  const stats=out[k]={};
  for(const name of ['immediate','strong','quiet','wait','returned']){
   const g=d.map(({i,h,p,q})=>{
     const x=h.plans[name],s=target?-1:1;
     const end=x?q.arms[x.t+'_'+x.cmd]:q.final;
     if(x){
       assert.equal(x.t%5,p);assert(Math.abs(x.cmd)===100);
       if(name==='strong')assert(x.edge>=.18);
       if(name==='quiet')assert(x.pre<=.05);
       if(name==='returned')assert(x.post<=.05);
     }
     return {i,x,ok:s*end>0,old:s*q.final>0,early:x&&target&&x.t<target,mm:1000*s*(end-q.final)};
   });
   const n=f=>g.filter(f).length;
   stats[name]={n:g.length,act:n(x=>x.x),starts:new Set(g.filter(q=>q.x).map(q=>q.i)).size,
     early:n(x=>x.early),base:n(x=>x.old),wins:n(x=>!x.old&&x.ok),loss:n(x=>x.old&&!x.ok),mm:g.reduce((z,q)=>z+q.mm,0)/g.length};
  }
  console.log(amp,k,stats.immediate.base,...Object.values(stats).map(x=>[x.act,x.early,x.wins,x.loss,x.mm.toFixed(2)].join('/')));
 }
 console.log(out.spikeSame155,out.echoSame155,out.earlySame155);
}
fs.writeFileSync(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'});
