'use strict';
// Run every probe independently. Compare discrete decisions rather than floating-point strings.
const assert=require('node:assert/strict');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
function probe(file,...args){
  return JSON.parse(execFileSync(process.execPath,[path.join(__dirname,file+'.cjs'),...args]));
}
const steps=probe('viewpoint');
for(const row of steps){
  for(const control of row.controls) assert.equal(control.yawOnly+control.equalDepth,0);
  if(row.near===.10){
    assert.ok(row.firstBody.t>65 && row.firstBody.t<=135);
    assert.equal(row.samples.at(-1).body.passed,36);
  }else assert.equal(row.firstBody,null);
}
for(const row of probe('viewpoint_reader')) assert.equal(row.exact.pass,12);
const flash=probe('viewpoint_flash','65','.18');
assert.equal(flash.reduce((s,r)=>s+r.average.pass,0),24);
assert.equal(flash.reduce((s,r)=>s+r.transfer.all,0),21);
assert.equal(probe('turn').drift,262);
assert.equal(probe('route').length,6);
for(const row of probe('route_limits')){
  assert.ok(row.restart.level<.2);
  assert.ok(row.transfers.every(r=>r.slots.length===2 && r.slots.every(i=>i===0)));
}
for(const row of probe('route_radius')) assert.ok(row.impossible>=row.count/2);
for(const row of probe('flash_size')){
  assert.equal(row.exactCorrect,24);
  assert.equal(row.collapsed,12);
}
for(const {rows} of probe('scale_break')){
  assert.equal(rows.exact.passed,24);
  assert.equal(rows.byte.passed,24);
}
console.log('Flight viewpoint, turn correction, cadence routing and size controls passed.');
