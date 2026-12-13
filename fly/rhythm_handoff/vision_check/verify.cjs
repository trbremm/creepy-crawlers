const assert=require('node:assert/strict');
const out=[];
for(let n=1;n<=3;n++){
 const rows=require('./seed'+n+'.json');
 for(const c of ['stock',.43,.45]){
  const set=rows.filter(r=>r.contrast===c);
  if(!set.length)continue;
  for(const key of ['base','fix']){
   const count=f=>set.filter(r=>f(r[key],r)).length;
   const sum=k=>set.reduce((s,r)=>s+r[key][k].length,0);
   const passes=kind=>count((v,r)=>r.kind===kind&&v.result.pass);
   out.push({n,c,key,expected:sum('expected'),miss:sum('miss'),extra:sum('extra'),
     food:passes('food'),clutterFood:count((v,r)=>r.kind==='food'&&r.clutter&&v.result.pass),
     reject:passes('reject'),sated:passes('sated'),safe:count(v=>v.result.safe),
     lost:count((v,r)=>r.base.result.pass&&!v.result.pass)});
  }
 }
}
console.table(out);
assert.equal(out.length,18);
for(const r of out){
  assert.equal(r.safe,36);
  assert.equal(r.reject,12);
  assert.equal(r.sated,12);
  assert.equal(r.extra+r.lost,0);
  if(r.key==='fix'||r.c==='stock'){
    assert.equal(r.food,12);
    assert.equal(r.expected,899);
    assert.equal(r.miss,0);
  }
}
for(let n=1;n<=3;n++){
  const rows=require('./seed'+n+'.json');
  assert.equal(new Set(rows.map(r=>[r.contrast,r.i,r.kind].join('/'))).size,108);
  for(const r of rows){
    assert.deepEqual(r.fix.events,r.fix.expected);
    if(r.contrast==='stock')assert.deepEqual(r.base,r.fix);
    if(!r.clutter)assert(r.base.result.pass);
  }
}
const paired=require('./isolate.json');
assert.deepEqual(paired.map(r=>r.i),[2,3,4,5,10,11]);
for(const r of paired){
  assert.deepEqual(r.on.result,require('../bearing/controls.json').always.live.find(t=>t.i===r.i&&t.kind==='food').result);
  assert(!r.on.result.pass&&r.off.result.pass&&r.off.result.capture>r.wake);
  assert(r.first>=0&&r.first*.001<r.wake);
  assert.deepEqual(r.on.events.filter(t=>t*.001<r.off.result.capture),r.off.events);
}
console.log('Verified 648 fresh flights and six matched pairs.');
