import {roll} from './dreamscape.mjs';
import assert from 'node:assert/strict';

export function round(grow,{boards,seed,terrain}){
  const results={};
  let initial=null;
  for(const [id,b] of Object.entries(boards)){
    const seen=new Set();
    let stalls=0,effort=0,tick=0;
    const r=roll(grow(id,b),null,seed,5,b,terrain,({input,position,speed,d})=>{
      if(!tick++){
        initial??=structuredClone(input);
        assert.deepEqual(input,initial);
      }
      seen.add(position.map(z=>Math.floor(z/.016)).join(','));
      effort+=Math.round(speed*936);
      if(speed&&d<.0004)stalls++;
    });
    results[id]={places:seen.size,stalls,effort,distance:r.stats.distance};
  }
  return {seed,terrain,results};
}
