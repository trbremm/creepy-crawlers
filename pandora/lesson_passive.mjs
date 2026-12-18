import {round as school} from "./dreamscape_school.mjs";
import assert from "node:assert/strict";
import {isDeepStrictEqual as same} from "node:util";

export function round(grow,{boards,seed,gripOffset,offset}){
  const origin=[0,0];
  const nursery=school(grow,{boards,seed,mask:0,offset:origin}).state;
  function fork(grip,tape){
    const inputs=[];
    function observe(...args){
      const brain=grow(...args);
      return {...brain,sense(p){
        const index=inputs.length;
        inputs.push(structuredClone(p));
        return brain.sense(tape?structuredClone(tape[index]):p);
      }};
    }
    const {row,state}=school(observe,{boards,seed,mask:7,offset:origin,passive:true,
      prior:structuredClone(nursery),gripOffset:grip});
    assert.equal(inputs.length,180);
    assert.equal(row.effort,0);
    assert.equal(state.tick,360);
    assert(inputs.every(p=>p.ports.applied_roll.every(v=>v===0)));
    return {row,state,inputs};
  }
  const a=fork(origin), b=fork(gripOffset);
  const sham=fork(origin,a.inputs),full=fork(origin,b.inputs);
  assert.deepEqual(sham.state,a.state);
  assert.deepEqual(full.state.memory,b.state.memory);
  const imu=["accelerometer","gyroscope"];
  const imuChanged=a.inputs.flatMap((p,i)=>
    imu.some(k=>!same(p.ports[k],b.inputs[i].ports[k]))?[i]:[]);
  function hybrid(one){
    const tape=structuredClone(a.inputs);
    for(const i of one?[1]:imuChanged)
      for(const k of imu)tape[i].ports[k]=b.inputs[i].ports[k];
    return fork(origin,tape);
  }
  const arms={original:a,shifted:b,tick1:hybrid(true),allImu:hybrid(false)};
  const states={},corners={},changed={};
  for(const [key,f] of Object.entries(arms)){
    states[key]=f.state;
    changed[key]=Object.keys(a.state.memory).filter(k=>!same(f.state.memory[k],a.state.memory[k]));
    corners[key]=school(grow,{boards,seed,mask:7,offset,corner:true,
                              prior:structuredClone(f.state)}).row;
  }
  return {states,row:{seed,original:a.row,shifted:b.row,shamMatched:true,fullMemoryMatched:true,
    firstImu:imuChanged[0]??null,imuChanges:imuChanged.length,changed,corners}};
}
