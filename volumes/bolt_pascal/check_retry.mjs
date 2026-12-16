import fs from 'node:fs';
import {sim} from './retry.mjs';
import {save} from './local_port.mjs';
import assert from 'node:assert/strict';
const data=JSON.parse(fs.readFileSync(new URL(process.argv[3]??'./results/retry.json',import.meta.url)));
const report=[];
for(const fault of ['ok','drop','lost','clamp']){
 const a=data.filter(r=>r.fault===fault);
 for(const arm of ['local','single','latch']){
   const n=f=>a.filter(r=>f(...r[arm].stops[0].slots,r[arm].stops[1],r[arm])).length;
   const metrics={fault,arm,n:a.length,request:n(x=>x.request),delivered:n(x=>x.sent),receipt:n(x=>x.receipt),
   retry:n((x,y)=>y.sent),opposed:n((x,y)=>y.sent*y.truth<0&&Math.abs(y.truth)>.015),
   slow:n((x,y)=>x.request&&y.slower),wrong:a.reduce((z,r)=>z+r[arm].stops[0].slots.reduce((s,q)=>s+q.wrong,0),0),
   mm:a.reduce((z,r)=>z+r[arm].stops[0].travel,0)/a.length,
   withdraw:n((x,y,s,r)=>r.stops[0].delta<0),second:n((x,y,s)=>s.slots[0].sent),secondStrong:n((x,y,s)=>Math.abs(s.slots[0].v)>=8),
   secondWithdraw:n((x,y,s)=>s.delta<0),stale:n((x,y,s,r)=>r.stale.some(q=>q.t<300))};
   report.push(metrics);
   console.log(Object.values(metrics).join(' '));
 }
 for(const r of a){
   const [x,y]=r.local.stops[0].slots;
   assert.equal(x.request,r.latch.stops[0].slots[0].request);
   assert.equal(x.request,r.single.stops[0].slots[0].request);
   assert.equal(y.ack,x.receipt);
   if(fault==='clamp'&&x.request)assert.equal(r.local.stops[0].travel,0);
   if(x.request&&fault==='lost')assert(x.sent&&!y.ack);
   if(x.request&&fault==='drop')assert(!x.sent&&!y.ack);
 }
 const sample=a.find(r=>r.local.stops[0].slots[0].request);
 for(const arm of ['local','latch'])assert.deepEqual(JSON.parse(JSON.stringify(sim(sample.opts,arm,fault))),sample[arm]);
 console.log('example',fault,sample.opts.seed,sample.local.stale.map(q=>q.t),sample.latch.stops[0].slots.map(q=>[q.v,q.sent,q.truth]));
}
save(process.argv[2],report);

