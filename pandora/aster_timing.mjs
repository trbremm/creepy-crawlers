import {trial} from './aster_twin.mjs';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;

// Independent replay of just the experienced face. Hold receptors and packets
// fixed even when alternative writes would have changed later movement.
function audit(events,rate,depth){
  const gains=events.map(e=>e.timing.gain);
  function score(schedule,check=false){
    const face=structuredClone(events[0].replay.face);
    let loss=0;
    events.forEach(({replay:{key,target,read},timing},t)=>{
      const eta=rate*schedule[t]/dot(key,key);
      let mse=0;
      face.forEach((v,i)=>{
        const recall=dot(v,key);
        mse+=(target[i]-read[i]*recall)**2;
        for(let j=0;j<v.length;j++)v[j]+=eta*key[j]*(target[i]-recall);
      });
      mse/=face.length;
      if(check&&Math.abs(mse-timing.actual)>1e-10)throw Error('isolated face mismatch');
      loss+=mse;
    });
    return Math.sqrt(loss/events.length);
  }
  const offsets=[1,7,23,60,97,113,119];
  const shifts=offsets.map(k=>score(gains.slice(k).concat(gains.slice(0,k))));
  return {own:score(gains,true),even:score(gains.map(()=>mean(gains))),
    shifted:mean(shifts),shifts,meanGain:mean(gains),
    locked:score(events.map(e=>1+depth*Math.cos(e.timing.delta)))};
}

export function run(grow,board,q){
  if(q.saved){
    const core=grow(board,q.saved);
    const rows=q.packets.map(p=>core.sense(p,q.cut));
    return hash([rows,core.save()]);
  }
  const lives={},mid=120;
  let restart,example;
  for(const name of ['adaptive','lock','reverse','steady','parent','retained']){
    let brain,checkpoint;
    const tail=[],packets=[],history=[];
    const result=trial(b=>{
      brain=grow(b);
      return {sense(p){
        const i=history.length;
        const cut=name==='retained'?{lock:i>=mid}:{[name]:true};
        if(i>=mid&&(name==='adaptive'||name==='retained'))cut.record=true;
        const r=brain.sense(p,cut);
        if(i===mid-1)checkpoint=brain.save();
        if(i>=mid){
          if(name==='adaptive'&&q.check){
            packets.push(p);
            const {replay,...rest}=r;
            tail.push(rest);
          }
        }
        history.push(r);
        return r;
      }};
    },board,q.seed,{},mid*2);
    const end=brain.save(),second=history.slice(mid);
    if(name==='adaptive'||name==='retained'){
      result.audit=audit(second,board.aster.rate,board.timing.depth);
      if(name==='retained'&&hash(end.timing.weights)!==hash(checkpoint.timing.weights))
        throw Error('timing still learning');
    }
    if(name==='adaptive'&&q.check){
      restart={saved:checkpoint,packets,cut:{adaptive:true},expected:hash([tail,end])};
      example=history.map(r=>r.timing??null);
    }
    result.atHalf=hash(checkpoint);
    result.weights=end.timing.weights;
    result.secondRMSE=Math.sqrt(mean(second.map(r=>r.aster.error)));
    lives[name]=result;
  }
  if(lives.adaptive.atHalf!==lives.retained.atHalf)throw Error('siblings differed before freeze');
  if(Object.values(lives).some(v=>hash(v.first)!==hash(lives.parent.first)))throw Error('birth');
  return {lives,restart,example};
}
