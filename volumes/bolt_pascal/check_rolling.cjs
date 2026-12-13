const a=require('./results/rolling.json');
const assert=require('node:assert/strict');
const {trial,reflex}=require('./rolling.cjs');
assert.equal(a.length,32);
for(const r of a){
  for(const arm of ['direct','scalar','tape']){
    const q=r[arm], span=q.trace.filter(p=>p.t>=q.stopAt);
    assert.equal(span.reduce((n,p)=>n+p.request**2*r.opts.stride,0),q.effort);
    if(r.opts.task==='blocked')assert.equal(q.effort,0);
    if(r.opts.task==='glitch')assert.equal(q.effort>0,arm==='direct');
    if(r.opts.task==='coast')assert(span[0].request*span[0].truth<0&&span[0].priorSign===0);
    if(r.opts.task==='reverse'&&r.opts.stride===5){
      assert.deepEqual(JSON.parse(JSON.stringify(trial(r.opts,arm))),q);
      if(r.opts.dir===1)console.log(r.opts.floor,arm,span.map(p=>p.request),q.path);
    }
  }
}
for(const dir of [-1,1]){
 const x=reflex('tape'),y=reflex('tape');
 assert(!x(false,.1*dir).force);
 assert.equal(x(true,.1*dir).force,-100*dir);
 assert(!y(true,.1*dir).force);
 assert(!x(true,0).force);
 assert(!x(true,-.1*dir).force);
}
console.log('verified');
