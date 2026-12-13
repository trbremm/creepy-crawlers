'use strict';
const assert=require('node:assert/strict');
const {create,grow,spec,range}=require('../docs/volume/bodies.js');
const delta=(a,b)=>Math.max(...Object.keys(a).map(k=>Math.abs(a[k]-b[k])));
const probes={ciliate:[411,186],polyp:[360,129],flatworm:[470,103],larva:[470,103],nematode:[348,186]};
function run(kind,options={},on=true){
  const sim=create(kind,options);
  const [x,y]=probes[kind];
  Object.assign(sim.cue,{x,y,on});
  return Array.from({length:64},()=>{
    sim.tick();
    for(const obj of [sim.before,sim.after,sim.raw,sim.drive]){
      for(const [name,v] of Object.entries(obj)){
        const [lo,hi]=range(name);
        assert(v>=lo&&v<=hi,name);
      }
    }
    return {before:sim.before,raw:sim.raw,drive:sim.drive,after:sim.after,shape:sim.shape()};
  });
}
const diff=(a,b,key)=>a.findIndex((f,i)=>delta(f[key],b[i][key])>1e-6)+1;
const report={};
for(const kind of Object.keys(spec.profiles)){
  const live=run(kind), sham=run(kind,{},false), cut=run(kind,{motorCut:true});
  assert.deepEqual(run(kind),live);
  assert.deepEqual(cut[0].before,live[0].before);
  assert.deepEqual(cut[0].raw,live[0].raw);
  for(const f of cut){
    assert.deepEqual(f.shape,cut[0].shape);
    assert(Object.values(f.drive).every(x=>x===0));
  }
  for(const action of ['blind','mute','founder']){
    const opts={[action]:true};
    assert.equal(diff(run(kind,opts),run(kind,opts,false),'raw'),0,kind+action);
  }
  const cue=diff(live,sham,'raw'), sensed=diff(live,cut,'after'), returned=diff(live,cut,'raw');
  const brain=grow(kind);
  for(const f of live)assert.deepEqual(brain.step(f.before),f.raw);
  report[kind]={cells:brain.cells.length,cue,sensed,returned};
  assert(cue>0&&sensed>0&&returned>sensed,JSON.stringify(report));
  for(let i=1;i<live.length;i++)assert.deepEqual(live[i-1].after,live[i].before);
}
function tap(x,wire=2){
  const s=create('ciliate',{growth:{wire}});
  Object.assign(s.cue,{x,y:186,on:true});
  return s.tick().tick().raw.beat;
}
assert(tap(395)<0&&tap(265)>tap(0)&&tap(0)>.39);
// Shorten the genome's docking reach. Preserve vertical links but lose diagonals.
assert(tap(395,1.5)<0&&tap(265,1.5)===tap(0,1.5));
const worm=run('nematode');
assert(worm.some(f=>f.after.ingestion>0));
assert(worm.every(f=>f.raw['ventral.3']===0));
assert(run('nematode',{},false).some(f=>f.raw['ventral.3']>0));
const release=create('nematode');
Object.assign(release.cue,{x:348,y:186,on:true});
for(let i=0;i<64;i++)release.tick();
release.cue.on=false;
for(let i=0;i<7;i++)release.tick();
assert(release.raw['ventral.3']>0);
const s=create('larva');
for(const row of require('./body_orbit_79.json')){
  s.tick();
  assert.deepEqual(s.raw,row.raw);
}
console.log(JSON.stringify(report,null,2));
