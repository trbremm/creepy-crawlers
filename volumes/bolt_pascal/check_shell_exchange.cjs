'use strict';
const {swaps,exam,weights}=require('./results/shell_exchange.json');
const assert=require('node:assert/strict');
const mean=(a,f)=>+(a.reduce((s,x)=>s+f(x),0)/a.length).toFixed(3);
const keys=Object.keys(weights);
for(const floor of ['nominal','slick']){
 const rows=swaps.filter(x=>x.floor===floor);
 for(const dir of ['forward','reverse']){
   console.log(floor,dir,rows.length,rows[0][dir].map((r,i)=>[r.mask,mean(rows,x=>x[dir][i].release-x[dir][0].release)]));
   for(const x of rows)assert.equal(x[dir].at(-1).release,x[dir==='forward'?'reverse':'forward'][0].release);
 }
}
for(const dir of ['forward','reverse'])console.log(dir,swaps.find(x=>x.world===454920)[dir].map(x=>[x.mask,...[x.entry,x.release,x.slip*1000,x.energy*1000,...x.endpoints].map(v=>+v.toFixed(3))]));
for(const floor of ['all','nominal','slick']){
 const worlds=exam.filter(x=>floor==='all'||x.opts.floor===floor);
 const paired=worlds.filter(x=>x.arms.base.readings.length&&x.arms.cap.readings.length);
 console.log(floor,'paired starts',paired.length);
 for(const k of ['base','cap']){
   const arms=worlds.map(x=>x.arms[k]);
   console.log(k,'return/false',arms.filter(x=>x.final<0).length,'single',arms.filter(x=>x.single>0).length,'t50',arms.filter(x=>x.t50!==null).length);
   for(const a of arms)assert.equal(a.final,a.bi);
 }
 for(const p of ['assigned','all']){
   const obs=worlds.flatMap(x=>Object.values(x.arms).flatMap(a=>a.readings.filter((_,i)=>p==='all'||i===x.phase)));
   for(const v of obs){assert(v.b.t<v.t&&v.b.t-v.a.t===5);assert.equal(v.wheels.at(-1)[0]+v.wheels.at(-1)[1],0);}
   for(const outcome of ['delivered','drop']){
     console.log(p,obs.length,outcome,keys.map(k=>mean(obs,v=>Math.abs(v.pred[k]-v[outcome]))));
   }
   const pairs=paired.flatMap(x=>x.arms.base.readings.flatMap((v,i)=>p==='all'||i===x.phase?[[v,x.arms.cap.readings[i]]]:[]));
   console.log('delta',p,keys.map(k=>mean(pairs,([v,w])=>Math.abs((w.pred[k]-v.pred[k])-(w.delivered-v.delivered)))));
 }
}
