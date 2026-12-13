'use strict';
const assert=require('node:assert/strict');
const d=require('./results/packet_order.json'),force=require('./results/clean_force.json');
const count=(rows,p)=>rows.filter(p).length;
const main=d.filter(x=>x.scenario.gap>=45&&x.scenario.gap<50&&x.scenario.kind!=='single');
const methods=['timeout','unordered','buffer','tagged'];
for(const x of d){
 const at=105+x.scenario.gap;
 for(const {records,modes} of Object.values(x.tests)){
   for(const r of records){
     assert(r.seq<=r.time);
     if(r.time>at+2){assert(r.late);continue;}
     const a=t=>{
       const {h,a:[u,v]}=x.yes.sensors.find(s=>s.t===t);
       return [u*Math.cos(h)-v*Math.sin(h),v*Math.cos(h)+u*Math.sin(h)];
     };
     const diff=t=>a(t).map((v,i)=>v-a(at-1)[i]);
     const edge=diff(at),b=diff(r.seq);
     const ratio=(edge[0]*b[0]+edge[1]*b[1])/(edge[0]**2+edge[1]**2);
     assert(Math.abs(r.q-ratio)<1e-10);
   }
   for(const k of methods)assert.equal(modes[k],records.some(r=>r.time<=at+2&&r.q<-.10&&(k==='timeout'?r.time===r.seq:k==='unordered'||r.seq>at)));
   assert.equal(modes.buffer,modes.tagged);
 }
}
for(const label of Object.keys(main[0].tests)){
 const pick=(x,k)=>x.tests[label].modes[k]?x.yes:x.no;
 const genuine=x=>['true','late'].includes(x.scenario.kind);
 console.log(label,methods.map(k=>[count(main,x=>genuine(x)&&pick(x,k).final<0),count(main,x=>!genuine(x)&&pick(x,k).final<0),count(main,x=>!genuine(x)&&pick(x,k).plan),count(main,x=>pick(x,k).final*(genuine(x)?-1:1)>.005)].join('/')).join(' '));
}
console.log('change',Array.from(new Set(main.map(x=>x.change-105-x.scenario.gap))));
for(const gap of [9,50]){
 const r=d.filter(x=>x.scenario.gap===gap);
 console.log(gap,count(r,x=>x.yes.final*(gap===9?-1:1)>0),count(r,x=>x.tests.clean.modes.buffer));
}
console.log('single',count(d,x=>x.scenario.kind==='single'&&x.yes.final>0));
for(const floor of ['nominal','slick']){
 const rows=force.filter(x=>x.opts.floor===floor);
 for(const k of ['off','zero','regular','strong']){
  const q=rows.map(x=>x.arms[k]);
  console.log(floor,k,'eligible',count(q,x=>x.plan),'return',count(q,x=>x.final<0),'5mm',count(q,x=>x.final<-.005),'aligned ticks',q.reduce((s,x)=>s+count(x.motion,v=>x.plan&&v.t>=x.plan.t&&v.t<x.plan.t+5&&v.body*x.plan.cmd>0),0));
 }
 console.log('strong gains',count(rows,x=>x.arms.strong.final<0&&x.arms.regular.final>=0),'losses',count(rows,x=>x.arms.strong.final>=0&&x.arms.regular.final<0));
}
