'use strict';
const {simulate,fixtures,alternatives,save,cost,actions}=require('./curves.cjs');
const assert=require('node:assert/strict');
const dev=require('./results/curve_dev.json');
const sum=a=>a.reduce((x,y)=>x+y,0);
const mean=a=>sum(a)/a.length;
const min=a=>a.indexOf(Math.min(...a));
const speed=r=>Math.abs(r.results[0].v);
function best(data){
 const scores=actions.map((_,i)=>sum(data.map(r=>r.results[i].cost)));
 const a=min(scores);
 return {a,cost:scores[a]};
}
function fit(){
 const fixed=best(dev);
 let split={cost:Infinity};
 for(const t of new Set(dev.map(speed))){
   const lo=best(dev.filter(r=>speed(r)<=t)),hi=best(dev.filter(r=>speed(r)>t));
   if(lo.cost+hi.cost<split.cost)split={t,lo:lo.a,hi:hi.a,cost:lo.cost+hi.cost};
 }
 const bins=Array.from({length:12},(_,i)=>{
   const data=dev.filter(r=>Math.floor(speed(r)/5)===i);
   return data.length?best(data).a:fixed.a;
 });
 const m=mean(dev.map(speed));
 const model=actions.map((_,a)=>[0,1].map(i=>{
   const y=r=>r.results[a].curve[i],n=mean(dev.map(y));
   const b=sum(dev.map(r=>(speed(r)-m)*(y(r)-n)))/sum(dev.map(r=>(speed(r)-m)**2));
   return [n-m*b,b];
 }));
 return {fixed,split,bins,model};
}
function decide(v,{fixed,split,bins,model}){
 const x=Math.abs(v);
 const curves=model.map(pair=>pair.map(([a,b])=>a+b*x));
 const costs=curves.map(cost);
 return {v,curves,costs,pick:{fixed:fixed.a,threshold:x<=split.t?split.lo:split.hi,
   bins:bins[Math.floor(x/5)]??fixed.a,forecast:min(costs)}};
}
if(process.argv[2]==='freeze'){
 const fitDev=fit();
 console.log(fitDev);
 const plans=fixtures(false).map(opts=>{
   const base=simulate(opts,-1);
   return {opts,...decide(base.v,fitDev)};
 });
 save(process.argv[3],{fitDev,plans});
}else{
 const {fitDev,plans}=require('./results/curve_frozen.json');
 const rows=plans.map(({opts,...plan})=>{
   assert.deepEqual(decide(plan.v,fitDev),plan);
   const results=alternatives(opts);
   assert.equal(results[0].v,plan.v);
   const base=simulate(opts,-1),short=simulate(opts,-2);
   return {opts,...plan,results,base,short};
 });
 save(process.argv[3],rows);
}
