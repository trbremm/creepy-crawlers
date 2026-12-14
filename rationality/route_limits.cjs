'use strict';
const assert=require('node:assert/strict');
const {flight,read,weights,rad}=require('./viewpoint.cjs');
const {router,edges}=require('./route.cjs');
const {Fly,ommatidia}=window.RhythmFlight;
const center=new Fly([0,0,.2],0);
const ring=angle=>ommatidia(center,[.2*Math.cos(angle*rad),.2*Math.sin(angle*rad),.2],'h');

function play(seed,events){
  const route=router(seed,'relative');
  let sample=Array(12).fill(.05), off=0;
  const pulses=[];
  for(let t=0;t<=Math.max(...events.keys())+321;t++){
    if(events.has(t)){
      sample=events.get(t);
      off=t+14;
    }
    if(t===off) sample=Array(12).fill(.05);
    const r=route(sample,0);
    if(r.status!=='dark') pulses.push({t,...r});
  }
  assert.deepEqual(pulses.map(r=>r.t),[...events.keys()]);
  return pulses;
}
function audit(seed){
  const middle=play(seed,new Map([[20,ring(-10)],[80,ring(10)],[220,ring(0)]]));
  assert.deepEqual(middle.map(r=>r.index),[0,1,-1]);
  assert.equal(middle[2].status,'ambiguous');
  const same=delay=>new Map(edges.map(t=>[t+delay,ring(0)]));
  const warm=play(seed,same(0)), delayed=play(seed,same(53));
  assert.deepEqual(warm.map(r=>r.level),delayed.map(r=>r.level));
  const long=same(0);
  long.set(1280,ring(0));
  const restart=play(seed,long).at(-1);
  const transfers=[];
  for(const side of [-1,1]){
    const poses=flight(side,25);
    for(const gap of [65,135]){
      const f=poses[25+gap];
      const origin=poses[25].p;
      const bearings=[.10,.22].map(d=>read(f,0,d,weights[seed-1],null,origin));
      const [a,b]=bearings;
      // Same pose on two independent flashes. No motion between them.
      const slots=play(seed,new Map([[20,a.ring],[20+gap,b.ring]])).map(r=>r.index);
      transfers.push({side,gap,separation:Math.abs(a.value-b.value)/rad,slots});
    }
  }
  return {seed,middle,restart,transfers};
}
console.log(JSON.stringify([1,2,3].map(audit),null,2));
