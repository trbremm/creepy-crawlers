'use strict';
const assert=require('node:assert/strict');
const d=require('./results/expiry.json');
assert.equal(d.length,432);
const signed=x=>x.ev.map(p=>p.signed<-.1);
const rules={
 stock:x=>x.stock,one:x=>x.one,delay:x=>x.delay,saved:x=>x.saved,
 first:x=>signed(x)[0]?x.delay:x.skip,
 either:x=>signed(x).some(Boolean)?x.delay:x.skip,
 second:x=>signed(x)[1]?x.delay:x.skip,
 norm:x=>x.ev.some(p=>p.body>.1)?x.delay:x.skip,
 held:x=>signed(x).some(Boolean)?x.held:x.skip,
 stamped:x=>signed(x).some(Boolean)?x.saved:x.skip,
 skip:x=>x.skip
};
for(const x of d){
 if(x.kind==='single'){assert.equal(x.stock.final,x.check.final);continue;}
 const [pre,peak,...tail]=x.delay.trace;
 const sub=(p,q)=>p.map((v,i)=>v-q[i]);
 const edge=sub(peak.u,pre.u),body=sub(peak.a,pre.a);
 for(const [i,p] of tail.entries()){
   const u=sub(p.u,pre.u);
   const ratio=(edge[0]*u[0]+edge[1]*u[1])/(edge[0]**2+edge[1]**2);
   assert(Math.abs(ratio-x.ev[i].signed)<1e-10);
   assert(Math.abs(Math.hypot(...sub(p.a,pre.a))/Math.hypot(...body)-x.ev[i].body)<1e-10);
 }
 assert.equal(peak.saved,x.stock.prior);
 assert.equal(x.saved.prior,x.stock.prior);
 if(x.held.dispatch)assert.equal(x.held.dispatch,105+x.gap+3);
}
const count=(rows,p)=>rows.filter(p).length;
const summarize=(rows)=>Object.fromEntries(Object.entries(rules).map(([k,fn])=>[k,[count(rows,x=>fn(x).events.length>1),count(rows,x=>fn(x).final<0)]]));
for(const gap of [45,48,49]){
 const rows=d.filter(x=>x.gap===gap&&x.kind==='true');
 console.log('gap',gap,'prior',...['stock','delay','saved'].map(k=>count(rows,x=>x[k].prior)),'hold',count(rows,x=>x.held.dispatch),'negative',JSON.stringify(summarize(rows)));
 for(const [k,l] of [['stock','delay'],['delay','saved'],['stock','saved'],['delay','held']]){
   const flips=sign=>count(rows,x=>sign*x[k].final>0&&sign*x[l].final<0);
   console.log(k,l,flips(1),flips(-1));
 }
 console.log('first motor',rows[0].stock.motor,rows[0].delay.motor,rows[0].saved.motor);
}
for(const kind of ['true','late','spike','positive','bi']){
 const rows=d.filter(x=>x.kind===kind);
 console.log(kind,JSON.stringify(summarize(rows)));
}
console.log('single false',count(d,x=>x.kind==='single'&&x.stock.final<0));
const paired=require('./results/ambiguous.json');
const trueRows=d.filter(x=>x.kind==='true');
assert.equal(paired.length,trueRows.length);
for(const [i,pair] of paired.entries()){
 const x=trueRows[i];
 assert.deepEqual(pair.interference,x.saved);
 assert.deepEqual(pair.coast.trace,x.skip.trace);
 assert.equal(pair.coast.dispatch,105+x.gap+3);
 x.coast=pair.coast;
}
for(const k of ['stock','saved','skip','coast']){
 const mm=trueRows.map(x=>1000*x[k].final);
 const mean=v=>v.reduce((sum,n)=>sum+n,0)/v.length;
 console.log(k,'negative',mm.filter(v=>v<0).length,'positive',mm.filter(v=>v>0).length,
 'mean positive error',mean(mm.map(v=>Math.max(0,v))),'mean negative error',mean(mm.map(v=>Math.max(0,-v))),
 'mean absolute',mean(mm.map(Math.abs)),'max absolute',Math.max(...mm.map(Math.abs)),
 'lower than saved',count(trueRows,x=>Math.abs(x[k].final)<Math.abs(x.saved.final)));
}
