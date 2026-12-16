import {trial} from './aster_twin.mjs';
import {develop as immediate} from '../volumes/aster_timing.mjs';
import {estimate} from '../volumes/aster_resonance.mjs';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);

// Independent omission audit from the recorded oriented face.
function audit(rows,board){
  function loss(start,end,schedule){
    const face=structuredClone(rows[start].replay.face);
    const errors=[];
    for(let i=start;i<=end;i++){
      const {key,read,target}=rows[i].replay;
      let error=0;
      const eta=board.aster.rate*schedule(i)/dot(key,key);
      face.forEach((v,j)=>{
        const recall=dot(v,key);
        error+=(target[j]-read[j]*recall)**2;
        for(let k=0;k<v.length;k++)v[k]+=eta*key[k]*(target[j]-recall);
      });
      errors.push(error/face.length);
    }
    return errors;
  }
  const gain=i=>rows[i].timing.gain;
  const times=new Map(rows.map((r,i)=>[r.time,i]));
  const wakes=rows.flatMap(r=>r.wakes);
  for(const w of wakes){
    const start=times.get(w.born),end=times.get(w.t);
    const omitted=loss(start,end,i=>i===start?0:gain(i)).at(-1);
    if(Math.abs(omitted-w.omitted)>1e-10)throw Error('dormant omission mismatch');
  }
  const second=rows.slice(120),avg=mean(second.map(r=>r.timing.gain));
  const score=f=>Math.sqrt(mean(loss(120,239,f)));
  const own=score(gain);
  if(Math.abs(own-Math.sqrt(mean(second.map(r=>r.timing.actual))))>1e-10)
    throw Error('replay mismatch');
  return {own,even:score(()=>avg),shifted:mean([1,7,23,60,97,113,119].map(k=>
    score(i=>gain(120+(i-120+k)%120))))};
}

export function run(grow,board,q){
  if(q.saved){
    const brain=grow(board,q.saved);
    return hash([q.packets.map(p=>brain.sense(p)),brain.save()]);
  }
  const lives={},packets=[];
  let restart,example;
  for(const name of ['resonant','flatAge','blind','immediate']){
    const make=()=>grow(board,undefined,name==='immediate'?immediate:undefined);
    const brain=make(),history=[];
    const cut={[name]:true};
    let checkpoint;
    const result=trial(()=>({sense(p){
      const i=history.length;
      const r=brain.sense(p,{...cut,record:name==='resonant'});
      if(name==='resonant')packets.push(structuredClone(p));
      history.push({...r,time:p.t});
      if(i===119)checkpoint=brain.save();
      return r;
    }}),board,q.seed,{},240);
    const end=brain.save();
    if(name==='resonant'){
      const second=history.slice(120).flatMap(r=>r.wakes);
      const frozen=checkpoint.resonance.history;
      result.audit=audit(history,board);
      const predictions=second.map(w=>({...estimate(frozen,w.age,board.resonance),y:Math.abs(w.credit)}));
      if(!predictions.length||!frozen.length)throw Error('missing returns');
      const mse=k=>mean(predictions.map(p=>(p[k]-p.y)**2));
      result.age={learned:mse('local'),pooled:mse('pool'),train:frozen.length,test:second.length};
      result.profile=[.2,.5,1,2,4,8].map(t=>estimate(frozen,t,board.resonance).local);
      if(q.check){
        const tail=history.slice(120).map(({time,replay,...r})=>r);
        restart={saved:checkpoint,packets:packets.slice(120),expected:hash([tail,end])};
        example=history.map(r=>({time:r.time,timing:r.timing,wakes:r.wakes}));
      }
    }
    if(name!=='immediate'){
      if(end.resonance.evictions)throw Error('capacity reached');
      result.sleep=end.resonance.sleep.length;
      result.returns=end.resonance.history;
      result.fixed=name==='resonant'?result.forecast:Math.sqrt(mean(
        ((copy)=>packets.map(p=>copy.sense(p,cut).aster.error).slice(1))(make())));
    }else{
      const copy=make();
      result.fixed=Math.sqrt(mean(packets.map(p=>copy.sense(p,cut).aster.error).slice(1)));
    }
    lives[name]=result;
  }
  if(Object.values(lives).some(v=>hash(v.first)!==hash(lives.immediate.first)))throw Error('birth');
  return {lives,restart,example};
}
