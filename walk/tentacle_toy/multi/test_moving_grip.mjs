import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {makePair, muscleSense, verifyPair} from '../../../docs/tentacle/self-sense.mjs';
import {movingGrip, shareGrip} from '../../../docs/tentacle/moving-grip.mjs';
import {makeDepthReflex, updateDepthReflex} from '../../../docs/tentacle/spatial.mjs';
const load=path=>JSON.parse(readFileSync(new URL(path,import.meta.url),'utf8'));
const model=verifyPair(load('../../../docs/tentacle/change-pair.json'));
const contact=load('../../../docs/tentacle/contact-reflex.json').part;

for(const side of [-1,1]){
  const feel=(v,load)=>muscleSense({activation:side>0?[.8,.1]:[.1,.8],velocity:side*v,opposition:load});
  assert(feel(-2,0).shortfall>feel(2,0).shortfall);
  assert(feel(0,1).shortfall>feel(0,0).shortfall);
  assert.equal(feel(2,1).travel,2);
  assert.equal(feel(2,1).command*side,.8-.1);
}

// Isolate transfer sequencing from the field decoder by imposing a peak.
for(const direction of [1,-1]){
  const arm={held:1,kc:10,S:Array.from({length:16},(_,k)=>k),suck:[],relief:.5};
  const data={ctrl:new Float64Array(16)};
  const step=(peak,sites)=>{
    arm.patches=sites.map(k=>({k,z:(k+.5)*.1,force:2,object:1,side:1}));
    arm.patches.push({k:15,z:1.55,force:20,object:2,side:1});
    movingGrip(arm,{drumCells:()=>({nc:64,s:.025}),drumField:()=>{
      const seg=new Float64Array(32); seg[2*peak]=1; return {seg};
    }},.025);
    shareGrip(arm,data);
  };
  const next=10+direction;
  step(10,[10]);
  step(next,[10,next]);
  assert(data.ctrl[10]>0 && data.ctrl[next]>0);
  step(next,[10,next]);
  assert.equal(data.ctrl[10],0);
  assert(data.ctrl[next]>0 && !arm.transfers);
  step(next,[next]);
  assert.equal(arm.transfers,1);
  step(next,[]);
  step(10,[10]);
  assert.equal(arm.transfers,1);
  arm.held=-1;
  step(10,[]);
  assert.equal(arm.gripMap,null);
}

const fixture=load('../../results/tentacle_sensory_capacitor_20261211_confirmed.json');
const scores={};
for(const t of fixture.trials) {
  for(const type of ['buffered','short','long','change']){
    const cell=makeDepthReflex(contact,type==='buffered'), memory=makePair(model);
    const row=(scores[t.scene]??={})[type]??={fires:0,wrong:0,late:0};
    let fired=false,wrong=false,late=false;
    t.trace.forEach(({touch},i)=>{
      const y=memory(Math.tanh(touch/4));
      const force=type==='buffered'?touch:4*y[type];
      const {action}=updateDepthReflex(cell,0,force,Math.abs(touch));
      fired ||= !!action;
      wrong ||= action===t.side;
      late ||= i>=32 && !!action;
    });
    row.fires+=Number(fired); row.wrong+=Number(wrong); row.late+=Number(late);
  }
}
console.log('Muscle mirrors, transfer order, gap and object isolation passed.');
console.log(JSON.stringify(scores));
