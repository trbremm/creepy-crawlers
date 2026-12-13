'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const rows=require('./replay.json');
const more=require('./middle-replay.json');
const report=require('./report.json');
for(const [j,r] of rows.entries()){
  const other=more[j];
  assert.equal(r.i,other.i);
  assert.equal(r.group,other.group);
  assert.deepEqual(r.steps.slice(0,2),other.steps.slice(0,2));
  if(r.group==='old'){
    const control=require('../vision_check/direction.json').find(v=>v.i===r.i);
    for(const k of [0,1])assert.equal(r.steps[k].error,control.tests[k].error);
  }
  for(const row of other.steps)assert(Number.isFinite(row.error+row.energy));
}
assert.equal(report.length,44);
assert.equal(report.filter(r=>r.live).length,20);
const files=fs.readdirSync('.').filter(s=>s.endsWith('-live.json'));
assert.equal(files.length,25);
for(const file of files){
  const arms=require('./'+file);
  assert.deepEqual(arms.map(r=>r.kind),['food','reject','sated']);
  for(const {results} of arms){
    assert.equal(results.length,12);
    assert(results.every(r=>r.pass&&r.safe));
  }
}
for(const n of [1,2,3]){
  const {pascal,equal}=require('./middle'+n+'.json');
  assert.deepEqual(pascal.kernels.slice(0,2),equal.kernels.slice(0,2));
  const m=pascal.kernels[2];
  assert.equal(m[12],2*m[0]);
  assert.equal(m[0],m[24]);
  assert(Math.abs(m.reduce((a,b)=>a+b,0)-1)<1e-6);
}
console.log('Verified replay controls, path multiplicities and 900 live outcomes.');
