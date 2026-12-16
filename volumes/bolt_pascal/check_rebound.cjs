'use strict';
const assert=require('node:assert/strict');
const data=require('./results/rebound.json'),a=['stock','delay','check','delayHold','checkHold'];
assert.equal(data.length,48);
for(const k of Object.keys(data[0].results)){
 const cases=data.map(x=>x.results[k]);
 for(const x of cases){
   const [pre,peak,tail]=x.check.trace.slice(1,4).map(p=>p.u);
   const v=peak.map((b,i)=>b-pre[i]);
   const q=v.reduce((s,b,i)=>s+b*(tail[i]-pre[i]),0)/(v[0]**2+v[1]**2);
   if(x.check.trace[3].ratio!==undefined){
     assert(Math.abs(q-x.check.trace[3].ratio)<1e-10);
     assert.equal(q<-.1,x.check.events.includes(151));
   }
   if(x.checkHold.brake)assert.equal(x.checkHold.brake,x.delayHold.brake);
 }
 const count=fn=>cases.filter(fn).length;
 console.log(k,'negative',a.map(b=>count(x=>x[b].final<0)),'events',a.map(b=>count(x=>x[b].events.length>1)),'brake',a.slice(3).map(b=>count(x=>x[b].brake)),'wheel',Array.from(new Set(cases.map(x=>x.first_wheel))),'memory',Array.from(new Set(cases.map(x=>x.first_choices))));
 for(const [b,c] of [['stock','delay'],['delay','check'],['check','checkHold']]){
   const flips=sign=>count(x=>sign*x[b].final>0&&sign*x[c].final<0);
   console.log(b,c,flips(1),flips(-1));
 }
}
for(const {results:r} of data){
  assert.deepEqual(r.true.stock.trace[2],r.spike.stock.trace[2]);
  assert.notDeepEqual(r.true.stock.trace[3].a,r.spike.stock.trace[3].a);
  assert.deepEqual(r.true.check.trace.slice(0,4),r.biphasic.check.trace.slice(0,4));
}
for(const k of ['true','spike'])for(const a of ['stock','check'])console.log(k,a,data[0].results[k][a].trace.slice(2,9).map(x=>[x.t,+x.score.toFixed(3),x.high,x.pulse,x.recent,x.older,x.prior,x.motor,x.wheels].join(' ')).join('\n'));
