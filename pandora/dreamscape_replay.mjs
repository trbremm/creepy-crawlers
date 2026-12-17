import {roll} from './dreamscape.mjs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';

const id='aster_resonance';
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const cmd=r=>[Math.min(20,Math.round(r.speed*936)),Math.round(r.heading*180/Math.PI)];
const diff=(a,b)=>a[0]!==b[0]||a[1]!==b[1];

// Independent sufficient-statistics check. Never feeds the brain.
function summary(history,key,board){
  const bins=new Map(),g=board.resonance,floor=board.timing.floor;
  let total=0,count=0,worst=0,queries=0;
  function add(age,y){
    const a=key(age);
    if(!bins.has(a))bins.set(a,[0,0]);
    const b=bins.get(a);
    b[0]++; b[1]+=y; total+=y; count++;
  }
  for(const [a,y] of history)add(a,y);
  const initial=bins.size;
  return {
    observe(wakes){
      for(const h of wakes){
        const pool=total/count;
        let sum=g.prior*pool, mass=g.prior;
        for(const [age,[n,y]] of bins){
          const w=Math.exp(-.5*(Math.log(h.age/age)/g.bandwidth)**2);
          sum+=w*y; mass+=w*n;
        }
        const weight=Math.min(2,(sum/mass+floor)/(pool+floor));
        worst=Math.max(worst,Math.abs(weight-h.weight));
        queries++;
      }
      for(const h of wakes)add(h.age,Math.abs(h.credit));
    },
    stats:()=>({initial,queries,worst})
  };
}

export function round(grow,{board,prior,index,seed}){
  const history=prior.memory.resonance.history;
  const exact=summary(history,x=>x,board);
  const ticks=summary(history,x=>Math.round(x*10)/10,board);
  const make=memory=>grow(id,board,structuredClone(memory));
  const live=make(prior.memory),packets=[],commands=[],errors=[];
  const full=roll({
    sense(packet){
      packets.push(structuredClone(packet));
      const r=live.sense(packet);
      commands.push(cmd(r)); errors.push(r.aster.error);
      exact.observe(r.wakes); ticks.observe(r.wakes);
      return r;
    },save:()=>live.save()
  },prior,seed,index,board);
  const result={seed,full:full.stats,packets:hash(packets),exact:exact.stats(),ticks:ticks.stats()};
  for(const arm of ['intact','recent','empty','rotate','flat']){
    const copy=structuredClone(prior.memory);
    if(arm==='recent')copy.resonance.history=history.slice(-512);
    if(arm==='empty')copy.resonance.history=[];
    if(arm==='rotate')copy.resonance.history=history.map(([a],i)=>
      [a,history[(i+Math.floor(history.length/2))%history.length][1]]);
    const brain=make(copy);
    let error=0,changed=0,first=null;
    packets.forEach((p,k)=>{
      const r=brain.sense(structuredClone(p),{flatAge:arm==='flat'});
      error+=r.aster.error;
      if(diff(cmd(r),commands[k])){ changed++; first??=k; }
      if(arm==='intact')assert.equal(r.aster.error,errors[k]);
    });
    if(arm==='intact'){
      assert.equal(changed,0);
      assert.equal(hash(brain.save()),hash(full.state.memory));
    }
    result[arm]={forecast:Math.sqrt(error/packets.length),changed,first};
    if(arm==='recent'||arm==='empty'){
      const fork=roll(make(copy),{...prior,memory:copy},seed,index,board);
      result[arm].live=fork.stats;
    }
  }
  return result;
}
