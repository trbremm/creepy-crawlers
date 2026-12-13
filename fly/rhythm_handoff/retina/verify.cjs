'use strict';
const assert=require('node:assert/strict');
const reference=require('./reference.json');
const scores={};
for(const name of ['reference','p1','p2','p3','off']){
  const rows=require('./'+name+'.json');
  const passes=kind=>rows.filter(r=>r.kind===kind && r.result.pass).length;
  const count=fn=>rows.reduce((sum,row)=>sum+fn(row),0);
  scores[name]={food:passes('food'),reject:passes('reject'),sated:passes('sated'),
    safe:count(r=>Number(r.result.safe)),expected:count(r=>r.expected.length),
    misses:count(r=>r.live.missed.length),extra:count(r=>r.live.extra.length)};
  if(name==='off') {
    assert.equal(rows.length,12);
    assert(rows.every(r=>!r.events.length && r.result.capture===null));
    continue;
  }
  assert.equal(rows.length,36);
  for(const [i,row] of rows.entries()){
    assert(row.result.safe && row.result.pass);
    assert.deepEqual(row.events,row.expected);
    assert.deepEqual(row.result,reference[i].result);
    if(name!=='reference') {
      const replay=reference[i].replay[name];
      assert.deepEqual(replay,{expected:row.expected.length,missed:[],extra:[]});
    }
  }
}
console.table(scores);
