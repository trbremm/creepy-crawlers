"use strict";
const {pair,C,rows,genomes}=require("./witnesses.cjs");
const assert=require("node:assert/strict");
const gate=["0010","x","y"]; // pre-pause delivery AND no paused delivery
const valid=["0001","x","y"];
const changed=(a,b)=>C.read(genomes.compare,[a,b]);

function inspect(p,writer) {
  const other=1-writer;
  const get=side=>p.read(side,rows[0])[1];
  const before=[get(0),get(1)];
  const pre=p.canary();
  p.isolate(1);
  const post=p.canary();
  let ticks=5;
  let local=null,remote=null,decision="unknown";
  if(C.read(gate,[pre,post])){
    p.pulse(writer);
    local=get(writer);
    remote=get(other);
    if(C.read(valid,[changed(before[writer],local),+(before[0]===before[1])]))
      decision=changed(before[other],remote)?"shared":"separate";
    p.pulse(writer);
    ticks+=4;
  }
  p.isolate(0);
  return {before,pre,post,local,remote,decision,cost:3*(ticks+1)};
}

const trials=[];
for(const fault of ["none","sham","frozen","bypass"])
  for(const kind of ["shared","linked"])
    for(const [initial,writer] of C.rows(2)){
      const p=pair(kind,initial,initial,fault);
      const trace=inspect(p,writer);
      assert(trace.cost<=32);
      assert.equal(p.canary(),1);
      for(const i of [0,1]) assert.equal(p.read(i,rows[0])[1],1-initial);
      if(fault==="none") assert.equal(trace.decision,kind==="shared"?"shared":"separate");
      if(["sham","frozen"].includes(fault)) assert.equal(trace.decision,"unknown");
      if(fault==="bypass") assert.equal(trace.decision,"shared");
      trials.push({kind,initial,writer,fault,trace});
    }
for(const t of trials.filter(t=>t.fault==="bypass"&&t.kind==="linked")){
  const single=trials.find(x=>x.kind==="shared"&&x.fault==="none"&&
    x.initial===t.initial&&x.writer===t.writer);
  assert.deepEqual(t.trace,single.trace);
}
// A bypass copies every write even when the monitored link is paused.
// Verify the relation after every action, including the added controls.
let edges=0;
for(const [bit,paused] of C.rows(2)){
  const actions=[p=>p.isolate(0),p=>p.isolate(1),p=>p.canary()];
  for(const i of [0,1]){
    actions.push(p=>p.pulse(i));
    for(const row of rows) actions.push(p=>p.read(i,row));
  }
  for(const act of actions){
    const step=p=>{
      p.isolate(paused);
      return [act(p),p.canary(),p.read(0,rows[0]),p.read(1,rows[0])];
    };
    assert.deepEqual(step(pair("shared",bit,bit)),step(pair("linked",bit,bit,"bypass")));
    edges++;
  }
}
assert.equal(edges,84);
console.log(JSON.stringify({gate,valid,trials,edges}));
