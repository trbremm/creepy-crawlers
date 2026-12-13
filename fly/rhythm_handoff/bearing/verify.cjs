'use strict';
const assert=require('node:assert/strict');
const {fixed,baseline,live,off}=require('./scores.json');
const {unit,always}=require('./controls.json');
const scenes=require('./fresh.json');
assert.equal(scenes.length,12);
function check(rows,expected){
  assert.equal(rows.length,36);
  for(const r of rows){
    assert(r.result.safe);
    assert.equal(r.result.pass,r.kind!=='food'||expected(scenes[r.i]));
    if(r.kind==='food') assert.equal(r.result.capture!==null,expected(scenes[r.i]));
  }
}
check(baseline,()=>true);
check(off,()=>false);
check(unit.live,()=>true);
check(always.live,s=>!s.clutter);
assert.equal(live.length,3);
for(const [j,rows] of live.entries()){
  check(rows,()=>true);
  assert.deepEqual(fixed[j],{edges:4999,bad:0,quiet:5001,falseWrites:0});
  assert.equal(baseline.reduce((n,r)=>n+r.stats[j].active,0),46746);
  assert(baseline.every(r=>!r.stats[j].disagree));
  const detect=require('../retina/p'+(j+1)+'.cjs');
  const data=require('./background.json')[j];
  const ring=x=>Array(12).fill(x);
  for(let i=50;i<=250;i++)
    assert.equal(detect(ring(i/1000),ring(i/1000+data.rise)),i/1000<=data.original.last);
  assert.equal(data.tied.count,201);
  assert.equal(data.tied.extras+data.tied.misses,0);
}
console.log('Verified background sweep, replay, flights and controls');
