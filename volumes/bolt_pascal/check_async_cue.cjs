'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const data=require('./results/async_cue.json');
const a=data.flatMap((trials,id)=>trials.flatMap(r=>r.hosts.map(h=>{
 const t=r.opts.taps[1]??null;
 const group=(t?'pair':'single')+r.noise;
 if(h.plan){
   assert(h.events.includes(h.plan.t)&&h.plan.t%5===h.phase&&Math.abs(h.plan.v)>=8);
   assert.equal(h.plan.cmd,-100*Math.sign(h.plan.v));
 }
 const timely=t&&h.plan&&h.plan.t>=t&&h.plan.t<t+5;
 return {group,id,t,h,base:r.ordinary.final,sign:t?-1:1,active:!!h.plan,timely:!!timely,
  exact:t&&r.opts.taps.every(x=>h.events.includes(x)),ref:r.arms[r.reference],out:r.arms[h.key]};
})));
const report={};
function stats(g,d){
 const n=f=>g.filter(f).length;
 const unique=f=>new Set(g.filter(f).map(q=>q.id)).size;
 const at=q=>q.out?.[d].final??q.base;
 const ok=q=>q.sign*at(q)>0;
 const prior=q=>q.sign*q.base>0;
 const gain=q=>ok(q)&&!prior(q),loss=q=>!ok(q)&&prior(q);
 const possible=q=>!prior(q)&&q.ref&&q.sign*q.ref[d].final>0;
 const useful=q=>possible(q)&&gain(q);
 return {n:g.length,exact:n(q=>q.exact),base:n(prior),eligible:n(q=>q.active),activeFixtures:unique(q=>q.active),
   timely:n(q=>q.timely),offEvent:n(q=>q.active&&!q.timely),early:n(q=>q.active&&q.t&&q.h.plan.t<q.t),
   success:n(ok),wins:n(gain),loss:n(loss),winStarts:unique(gain),lossStarts:unique(loss),
   possible:n(possible),possibleStarts:unique(possible),covered:n(useful),missed:n(q=>possible(q)&&!gain(q)),
   missedStarts:unique(q=>possible(q)&&!gain(q)),offWins:n(q=>gain(q)&&!q.timely),
   wrong:g.reduce((z,q)=>z+(q.out?.[d].actions.filter(x=>x.wrong).length??0),0),
   mm:g.reduce((z,q)=>z+1000*q.sign*(at(q)-q.base),0)/g.length};
}
for(const group of new Set(a.map(q=>q.group))){
 const g=a.filter(q=>q.group===group);
 report[group]={};
 for(const d of [20,40,80]){
  const s=stats(g,d);
  console.log(group,d,...Object.values(s).map(x=>Number(x.toFixed(3))));
  report[group][d]={all:s,gaps:Array.from(new Set(g.map(q=>q.t))).map(t=>({t,...stats(g.filter(q=>q.t===t),d)})),
    phases:[0,1,2,3,4].map(phase=>stats(g.filter(q=>q.h.phase===phase),d))};
 }
}
fs.writeFileSync(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'});
