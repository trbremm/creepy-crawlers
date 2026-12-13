'use strict';
const {save,simulate,actions}=require('./curves.cjs');
const assert=require('node:assert/strict');
const data=require('./results/curve_exam.json');
const {plans}=require('./results/curve_frozen.json');
const sum=a=>a.reduce((x,y)=>x+y,0);
const mean=a=>sum(a)/a.length;
let pairs=0,aligned=0,first=null;
for(const [i,r] of data.entries()){
 const {results,base,short,...plan}=r;
 assert.deepEqual(plan,plans[i]);
 for(let a=0;a<5;a++){
   const q=results[a];
   assert.equal(q.energy,5*actions[a].reduce((s,x)=>s+x*x,0));
   assert(q.wheels.every(([l,h],j)=>l===h&&l===-Math.sign(r.v)*actions[a][Math.floor(j/5)]));
   for(let b=0;b<a;b++){
     if(q.cost===results[b].cost)continue;
     pairs++;
     if((q.cost-results[b].cost)*(r.costs[a]-r.costs[b])>0)aligned++;
   }
 }
 if(!first&&r.pick.forecast!==r.pick.threshold){
   const q=results[r.pick.forecast],p=results[r.pick.threshold];
   const k=q.wheels.findIndex((w,j)=>w[0]!==p.wheels[j][0]);
   first={i,opts:r.opts,tick:q.t+k,forecast:q.wheels[k],threshold:p.wheels[k],pred:r.curves[r.pick.forecast],actual:q.curve};
   assert.deepEqual(JSON.parse(JSON.stringify(simulate(r.opts,r.pick.forecast))),q);
 }
}
const errors=[0,1].map(t=>mean(data.flatMap(r=>r.results.map((x,i)=>Math.abs(x.curve[t]-r.curves[i][t])))));
const report={pairs,aligned,errors,first};
console.log(report);
for(const name of ['base','short','fixed','threshold','bins','forecast','oracle']){
 const indices=data.map(r=>name==='oracle'?r.results.findIndex(q=>q.cost===Math.min(...r.results.map(x=>x.cost))):r.pick[name]);
 const a=data.map((r,i)=>r[name]||r.results[indices[i]]);
 const avg=k=>mean(a.map(q=>q[k]));
 const count=f=>a.filter((q,i)=>f(q,data[i])).length;
 report[name]={n:a.length,cost:avg('cost'),path:avg('path'),back:avg('back'),wrong:avg('wrong'),energy:avg('energy'),
   correct:count(q=>q.retreat),lost:count((q,r)=>!q.retreat&&r.base.retreat),rescues:count((q,r)=>q.retreat&&!r.base.retreat),
   meanRetreat:-avg('final')*1000,unclean:count((q,r)=>String(q.events)!==String(r.opts.taps)),
   best:count((q,r)=>q.cost===Math.min(...r.results.map(x=>x.cost))),actions:actions.map((_,j)=>indices.filter(i=>i===j).length)};
 if(name==='base'||name==='short')delete report[name].cost;
 console.log(name,report[name]);
}
save(process.argv[2],report);
