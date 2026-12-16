import {trial} from './aster_twin.mjs';
import {createHash} from 'node:crypto';

const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const row=r=>[r.speed,r.heading,r.aster];
export function examine(grow,q){
  const {board,cut,seed,steps}=q;
  if(q.saved){
    const brain=grow(board,q.saved);
    return digest([q.samples.map(p=>row(brain.sense(p,cut))),brain.save()]);
  }
  const packets=[],history=[];
  let saved,brain;
  const mid=steps/2;
  const run=trial(b=>{
    brain=grow(b);
    return {sense(p,c){
      packets.push(structuredClone(p));
      const r=brain.sense(p,c);
      history.push(row(r));
      if(history.length===mid&&q.check)saved=brain.save();
      return r;
    }};
  },board,seed,cut,steps);
  const fixed=grow(board);
  let error=0;
  for(const p of q.samples)error+=fixed.sense(p,cut).aster.error??0;
  if(q.samples.length)run.fixedRMSE=Math.sqrt(error/(q.samples.length-1));
  run.decisions=digest(history.map(([v,h])=>[v,h]));
  if(q.check){
    run.restart={saved,samples:packets.slice(mid),expected:digest([history.slice(mid),brain.save()])};
    run.history=history;
  }
  if(q.collect)run.packets=packets;
  return run;
}
