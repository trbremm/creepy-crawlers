import {trial} from './aster_twin.mjs';
import {develop as immediate} from '../volumes/aster_timing.mjs';
import {estimate,develop as age} from '../volumes/aster_resonance.mjs';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);

// Independent omission audit from the recorded oriented face.
function audit(rows,board){
  function loss(start,end,schedule){
    const face=structuredClone(rows[start].replay.face);
    const errors=[];let strength;
    for(let i=start;i<=end;i++){
      const {key,read,target}=rows[i].replay;
      let error=0;strength=0;
      const eta=board.aster.rate*schedule(i)/dot(key,key);
      face.forEach((v,j)=>{
        const recall=dot(v,key);
        if(i===end)strength+=(read[j]*(recall-dot(rows[i].replay.face[j],key)))**2;
        error+=(target[j]-read[j]*recall)**2;
        for(let k=0;k<v.length;k++)v[k]+=eta*key[k]*(target[j]-recall);
      });
      errors.push(error/face.length);
    }
    return {errors,strength:Math.sqrt(strength/face.length)};
  }
  const gain=i=>rows[i].timing.gain;
  // Match departures independently. Only the evaluator sees birth indices.
  const active=[],events=[];
  for(let i=1;i<rows.length;i++){
    const {key}=rows[i].replay;
    const queue=rows[i].wakes.slice();
    for(const h of active){
      const sim=dot(key,h.key)/dot(key,key);
      if(sim<board.resonance.depart)h.away=true;
      if(h.away&&sim>=board.resonance.return_at){
        const w=queue.shift(),start=h.start;
        const replay=loss(start,i,j=>j===start?0:gain(j));
        if(!w||Math.abs(replay.errors.at(-1)-w.omitted)>1e-10||
           Math.abs(replay.strength-w.strength)>1e-10)throw Error('wrong surviving effect');
        events.push({...w,start,end:i,age:(i-start)/10});
        h.done=true;
      }
    }
    if(queue.length)throw Error('unmatched return');
    for(let k=active.length-1;k>=0;k--)if(active[k].done)active.splice(k,1);
    active.push({key,start:i});
  }
  const fit=events.filter(w=>w.end<120),test=events.filter(w=>w.end>=120);
  const model=k=>fit.map(w=>[w[k],Math.abs(w.credit)]);
  const predict=(k,w)=>estimate(model(k),w[k],board.resonance);
  const mse=k=>mean(test.map(w=>{
    const value=k==='pool'?predict('strength',w).pool:predict(k,w).local;
    return (value-Math.abs(w.credit))**2;
  }));
  const probe={strength:mse('strength'),age:mse('age'),pool:mse('pool'),
    fit:fit.length,test:test.length};
  const second=rows.slice(120),avg=mean(second.map(r=>r.timing.gain));
  const score=f=>Math.sqrt(mean(loss(120,239,f).errors));
  const own=score(gain);
  if(Math.abs(own-Math.sqrt(mean(second.map(r=>r.timing.actual))))>1e-10)
    throw Error('replay mismatch');
  return {events,probe,own,even:score(()=>avg),shifted:mean([1,7,23,60,97,113,119].map(k=>
    score(i=>gain(120+(i-120+k)%120))))};
}

export function run(grow,board,q){
  if(q.saved){
    const brain=grow(board,q.saved);
    return hash([q.packets.map(p=>brain.sense(p)),brain.save()]);
  }
  const lives={},packets=[];
  let restart,example;
  for(const name of ['equal','survival','inverse','age','immediate','steady']){
    const make=()=>grow(board,undefined,name==='age'?age:
      ['immediate','steady'].includes(name)?immediate:undefined);
    const brain=make(),history=[];
    const cut={[name]:true};
    let checkpoint;
    const result=trial(()=>({sense(p){
      const i=history.length;
      const packet={...p,t:i/10};
      const r=brain.sense(packet,{...cut,record:name==='survival'});
      if(name==='equal')packets.push(structuredClone(packet));
      history.push({r,packet});
      if(i===119)checkpoint=brain.save();
      return r;
    }}),board,q.seed,{},240);
    const end=brain.save();
    if(name==='survival'){
      const {events,...scores}=audit(history.map(h=>h.r),board);
      result.audit=scores;
      result.sleep=end.survival.sleep.length;
      if(events.length+result.sleep!==239)throw Error('lost traces');
      if(q.check){
        const tail=history.slice(120).map(({r:{replay,...r}})=>r);
        const scrambled=history.slice(120).map(({packet},i)=>({...packet,t:(-1)**i*(i+10)**2}));
        restart={saved:checkpoint,packets:scrambled,expected:hash([tail,end])};
        example=events;
      }
    }
    const copy=make();
    result.fixed=name==='equal'?result.forecast:Math.sqrt(mean(
      packets.map(p=>copy.sense(p,cut).aster.error).slice(1)));
    lives[name]=result;
  }
  if(Object.values(lives).some(v=>hash(v.first)!==hash(lives.immediate.first)))throw Error('birth');
  return {lives,restart,example};
}
