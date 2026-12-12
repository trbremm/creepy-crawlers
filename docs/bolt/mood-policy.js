import {scratch} from './mood-memory.js';
import {policies} from './mood-policy-weights.js';
import {search} from './light-mood.js';
import {starts} from './mood-weights.js';

export function logits(x,net){
  for(let k=0;k<net.params.length;k+=2){
    const bias=net.params[k+1];
    x=net.params[k].map((row,i)=>{
      const v=row.reduce((a,w,j)=>a+x[j]*w,bias[i]);
      return k===net.params.length-2?v:Math.tanh(v);
    });
  }
  return x;
}

export function makePolicy(start=0,kind='pascal',policy=policies[start]){
  let memory;
  return (map,walk,raw)=>{
    memory??=scratch(map,kind);
    const votes=logits(memory.sense(walk),policy.route);
    const choice=votes.indexOf(Math.max(...votes));
    const mass=votes.map(v=>Math.exp(v-Math.max(...votes)));
    const state=mass.map(v=>v/mass.reduce((a,b)=>a+b));
    const out={action:['Familiar','Investigating','Resting'][choice],state,calls:0,index:-1,learned:true};
    if(choice===2)return out;
    const direct=choice===0;
    const result=direct?{index:raw(),confidence:1}:search(map,walk,starts[0].params);
    out.calls++;
    const {index}=result,conf=index<0?0:result.confidence;
    const candidate=index>=0?memory.inspect(walk,index,direct,conf):null;
    memory.remember(candidate,direct,conf);
    if(!candidate)return out;
    out.proposed=index;
    out.offset=candidate.offset;
    const [hold,use]=logits(candidate.x,policy.admit);
    if(use>hold){
      out.index=index;
      if(!direct)out.adjusted=walk.map(w=>({...w,lux:w.lux-out.offset}));
    }
    return out;
  };
}
