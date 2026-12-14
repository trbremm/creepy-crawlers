'use strict';
// Synthetic size-matched lights. Compare rotation with the same pose plus translation.
const assert=require('node:assert/strict');
const {flight,read,weights,rad,wrap}=require('./viewpoint.cjs');
const {interpolate,quantized}=require('./viewpoint_reader.cjs');
const constants=window.FLY_PARTS.consts;
function probe(side,near){
  const poses=flight(side,25), origin=poses[25].p;
  const f=poses[160], far=.22, radius=constants.FR;
  const rows={};
  for(const [name,fn] of Object.entries({frozen:null,exact:interpolate,byte:quantized})){
    let passed=0, total=0, identical=0;
    for(let i=-12;i<12;i++) for(const w of fn?[null]:weights){
      function pair(pose){
        try {
          constants.FR=radius*(near+1e-9)/(far+1e-9);
          const a=read(pose,i*1.25*rad,near,w,fn,origin);
          constants.FR=radius;
          return [a,read(pose,i*1.25*rad,far,w,fn,origin)];
        } finally { constants.FR=radius; }
      }
      const [x,y]=pair({...f,p:origin});
      if(x.ring.every((b,j)=>Math.abs(b-y.ring[j])<1e-12)) identical++;
      const [a,b]=pair(f);
      const delta=wrap(b.truth-a.truth);
      if(Math.min(Math.abs(delta),Math.sign(delta)*wrap(b.value-a.value))>a.error+b.error+1e-10)
        passed++;
      total++;
    }
    assert.equal(identical,total);
    rows[name]={total,identical,passed};
  }
  return {near,side,rows};
}
console.log(JSON.stringify([.10,.18].flatMap(d=>[-1,1].map(s=>probe(s,d))),null,2));
