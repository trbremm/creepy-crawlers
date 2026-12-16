// The only intrinsic payoff is a better forecast on a subsequent observation.
// Each action has its own forecast and previous forecast. No room labels.
import {prepare,createStepper} from '../volumes/engine.mjs';

const key=a=>a.name+'/'+a.slot;
const rms=(x,y)=>Math.sqrt(x.reduce((s,v,i)=>s+(v-y[i])**2,0)/x.length);
export function explorer({program,plan},memory={},control='progress'){
  const step=createStepper(prepare(program,[]));
  function value(before,after,prior){
    return step(Object.entries({before,after,prior}).map(([k,v])=>[program.inputs[k][0],v]))[0];
  }
  function rank(a){
    const row=memory[key(a)];
    if(!row)return 2+(a.name===plan.first?.1:0);
    // A small sampling budget keeps neglected alternatives testable.
    const prior=1/(1+row.visits);
    if(control==='surprise')return prior+row.error;
    if(control==='cut')return value(0,0,prior);
    return value(row.before,row.after,prior);
  }
  function choose(pool){
    return pool.reduce((a,b)=>rank(b)>rank(a)?b:a);
  }
  function observe(a,trace){
    if(!trace.length||!trace.every(Number.isFinite))throw Error('Missing observation');
    const id=key(a), old=memory[id];
    const current=old?.forecast??trace.map(()=>0);
    if(current.length!==trace.length)throw Error('Changed observation window');
    const previous=old?.previous??current;
    // Both predictions were frozen before this trial. Compare on identical data.
    const left=rms(previous,trace),right=rms(current,trace);
    const scale=1+left+right;
    const before=left/scale,after=right/scale;
    const row=memory[id]={
      visits:(old?.visits??0)+1,previous:current,
      forecast:current.map((x,i)=>x+plan.rate*(trace[i]-x)),
      before:.5*(old?.before??0)+.5*before,
      after:.5*(old?.after??0)+.5*after,
      error:right
    };
    return {visits:row.visits,error:right,progress:value(row.before,row.after,0),score:rank(a)};
  }
  return {choose,observe,rank,memory};
}
