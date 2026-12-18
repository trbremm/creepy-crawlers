// #306. A launch is an experimental intervention, never a motor policy.
import {createTwin} from '../docs/sphero/twin.mjs';
import {develop} from '../volumes/genesis_bolt.mjs';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const {board,saved,pairs}=JSON.parse(readFileSync(0,'utf8'));
const clone=x=>JSON.parse(JSON.stringify(x));
function episode(state,{cue,slope},steps,velocity,learn,flat=false){
  const brain=develop(board,clone(state));
  const twin=createTwin({parameters:{width:1,height:.3,observeEvery:4},
    start:[.5,.15],velocity:[velocity,0]});
  let sample=twin.observe();
  const trace=[];
  for(let i=0;i<=steps;i++){
    const light=50+(flat?0:80*slope*(sample.position[0]-.5));
    const v=sample.velocity[0];
    const {drive,response,ask}=brain.sense({cue,onset:i===0,light,v},learn);
    assert.equal(ask,null);
    trace.push({light,v,drive,response});
    sample=twin.interval({speed:Math.abs(drive),heading:drive<0?Math.PI:0},{},velocity?4:20);
  }
  return {state:brain.save(),trace,cm:100*slope*(sample.position[0]-.5)};
}
const result=[];
for(const [target,sibling] of pairs){
  const first=(s,t=target)=>episode(s,t,0,0,false).trace[0].drive*t.slope;
  assert(first(saved)<0 && first(saved,sibling)>0);
  for(const dose of [1,3,6])for(const flat of [true,false]){
    const {state,trace}=episode(saved,target,dose,.65*target.slope,true,flat);
    assert(trace.every(({light,v},i)=>v*target.slope>0 &&
      (!i || (flat?light===50:light>trace[i-1].light))));
    const contacts=Object.values(state.memory.contacts);
    const cut=clone(state);
    cut.memory.contacts={};
    const frozen=episode(state,sibling,11,0,false).state;
    const practiced=episode(state,sibling,11,0,true).state;
    assert.deepEqual(frozen.rhythm,practiced.rhythm);
    assert.deepEqual(frozen.memory,state.memory);
    const swapped={memory:state.memory,rhythm:saved.rhythm};
    const travel=episode(state,target,11,0,false).cm;
    result.push({cue:target.cue,sibling:sibling.cue,dose,flat,trace,contacts,
      immediate:first(state),cut:first(cut),other:first(state,sibling),reset:first(swapped),travel,
      frozen:first(frozen),practiced:first(practiced),otherAfter:first(practiced,sibling)});
  }
}
console.log(JSON.stringify(result));
