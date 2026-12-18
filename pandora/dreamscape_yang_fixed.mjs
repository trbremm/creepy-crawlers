// Compare rehearsal schedules on exactly the same future sensory packets.
import assert from 'node:assert/strict';
import {roll} from './dreamscape.mjs';

export function round(grow,{boards:{yang},seed,modes}){
  const make=memory=>grow('yang',yang,structuredClone(memory));
  const first=make();
  let before;
  const waking={...first,dream(mode){
    before=first.save();
    return first.dream(mode);
  }};
  const {state}=roll(waking,null,seed,0,yang);
  const arms={};
  for(const mode of modes){
    const copy=make(before);
    const ids=copy.dream(mode);
    assert.equal(new Set(ids).size,mode==='none'?0:yang.sleep.budget);
    arms[mode]=copy.save();
  }
  assert.deepEqual(arms.none,before);
  assert.deepEqual(arms.cycle,state.memory);
  const results=[];
  for(const index of [1,2]){
    // Fork both rooms from the same still-room exit. Only the awake
    // reference's actions affect these trajectories.
    const packets=[];
    const {stats}=roll(make(before),{...state,memory:before},seed+index,index,
      yang,false,({input})=>packets.push(structuredClone(input)));
    assert.equal(packets.length,180);
    const scores={};
    for(const mode of modes){
      const brain=make(arms[mode]);
      let sum=0,early;
      for(const [i,p] of packets.entries()){
        const error=brain.sense(structuredClone(p)).aster.error;
        assert(Number.isFinite(error));
        sum+=error;
        if(i===15)early=Math.sqrt(sum/16);
      }
      scores[mode]={early,full:Math.sqrt(sum/packets.length)};
    }
    assert.equal(scores.none.full,stats.forecast);
    results.push({seed,room:stats.room,scores});
  }
  return results;
}
