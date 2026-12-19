// Reapply emitted reward pulses outside the learner. All indices are zero-based
// except the reported lesson numbers, which start at one.
import assert from 'node:assert/strict';

export function feedback({w,best,stores,truth,exam,unit,start,replay,teach}){
  assert.equal(w.seed,105);
  const x=w.test.filter(best.spans),extra=x.slice(0,16);
  const tests=[x.slice(16),w.test.filter(k=>!best.spans(k)).slice(16)];
  const grid=w.pairs.concat(w.test);
  const repeat=list=>Array(8).fill(list).flat();
  const keys=repeat(extra.concat(w.pairs));
  const init=start(true),a=replay(init,repeat(w.pairs.concat(extra)));
  const b=replay(init,keys),site=stores[10];
  const distance=(x,y)=>x.filter((v,i)=>v!==y[i]).length;
  function run(value,tape,swap){
    let state=a.slice();
    state[site]=value;
    const now=grid.map(key=>unit(state,key));
    const steps=keys.map((pair,i)=>{
      if(i===swap?.after)state[stores[swap.leaf]]=swap.value;
      const {answer,diff,state:next}=teach(state,pair,tape?.[i]);
      const target=truth(pair)*(pair===best.edge?-1:1);
      const reward=tape?.[i]??(answer===target?1:-1);
      state=next;
      return {answer,diff,reward,values:stores.map(j=>state[j])};
    });
    const results=tests.map(t=>exam(state,t));
    return {now,steps,state,answers:results.flatMap(t=>t.answers),
      errors:results.reduce((n,t)=>n+t.count-t.correct,0)};
  }
  const live=[run(a[site]),run(b[site])];
  const tapes=live.map(r=>r.steps.map(t=>t.reward));
  const report=r=>({errors:r.errors,initialChanges:distance(r.now,live[0].now),
    distances:live.map(v=>distance(v.answers,r.answers))});
  const first=(u,v,test)=>u.steps.findIndex((s,i)=>test(s,v.steps[i]))+1;
  function compare([u,v]){
    return {outcomes:[report(u),report(v)],disagree:distance(u.answers,v.answers),
      firstDecision:first(u,v,(p,q)=>p.answer!==q.answer),
      firstSign:first(u,v,(p,q)=>p.values.some((a,i)=>Math.sign(a)!==Math.sign(q.values[i])))};
  }
  const adaptive=compare(live);
  assert.equal(adaptive.disagree,73);
  const frozen=tapes.map((tape,i)=>{
    const forks=[run(a[site],tape),run(b[site],tape)];
    assert.deepEqual(forks[i],live[i]);
    return compare(forks);
  });
  const trace=[];
  for(let i=0;i<keys.length;i++){
    const [p,q]=live.map(r=>r.steps[i]);
    const changes=p.values.flatMap((v,j)=>Math.sign(v)!==Math.sign(q.values[j])?[j]:[]);
    if(i===0||keys[i][0]===10||changes.length||p.answer!==q.answer){
      trace.push({lesson:i+1,pair:keys[i],diff:[p.diff,q.diff],rewards:[p.reward,q.reward],
        leaf10:[p.values[10],q.values[10]],changes});
    }
  }
  const sweep=Array.from({length:17},(_,i)=>{
    const value=i===16?b[site]:a[site]+(b[site]-a[site])*i/16;
    return {value,...report(run(value))};
  });
  const fine=[-.03,-.01,-.003,-.001,-.0003,-.0001,-.00003,-.00001,
    .00001,.00003,.0001,.0003,.001,.003,.01,.03].map(offset=>
      ({offset,...report(run(a[site]+offset))}));
  const swaps=[];
  for(const after of [43,64])for(const leaf of [10,31])for(const recipient of [0,1]){
    const value=live[1-recipient].steps[after-1].values[leaf];
    const fork=run(recipient?b[site]:a[site],undefined,{after,leaf,value});
    swaps.push({after,leaf,recipient,value,decision67:fork.steps[66].answer,
      firstChanged:first(live[recipient],fork,(p,q)=>p.answer!==q.answer),...report(fork)});
  }
  return {seed:w.seed,edge:best.edge,adaptive,frozen,sweep,tapes,trace,fine,swaps};
}
