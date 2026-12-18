// No access to ground truth, channel delays or world identity.
import {readFileSync} from 'node:fs';
import {develop} from '../volumes/synchrony.mjs';
const {board,streams,initial,practice=false,modes}=JSON.parse(readFileSync(0,'utf8'));
const trials=streams.map(stream=>{
  const result={};
  for(const mode of modes){
    const reader=develop(board,mode,structuredClone(initial?.[mode]));
    const actions=[],events=[],raw=[];
    stream.forEach((frame,t)=>{
      const r=reader.step(frame,practice);
      if(!r)return;
      r.command.forEach((v,k)=>{if(v)actions.push([t,k,...r.lags,...r.valid]);});
      for(const k of r.events)events.push([t,k]);
      for(const k of r.raw)raw.push([t,k]);
    });
    result[mode]={actions,events,raw,end:reader.save()};
  }
  return result;
});
console.log(JSON.stringify(trials));
