// Choose extrema before looking at any held-out answers.
import assert from 'node:assert/strict';
import {step} from '../kraken/pressure_only.mjs';

export function timing({w,best,exam,start,replay,record,s,challenge}){
  const crossings=w.test.filter(best.spans);
  const local=w.test.filter(k=>!best.spans(k));
  assert(Math.min(crossings.length,local.length)>=16);
  const tests=[crossings.slice(16),local.slice(16)];
  const epoch=crossings.slice(0,16).concat(w.pairs);
  const lessons=Array(3).fill(epoch).flat();
  const t=14;
  function collect(corrupt){
    let state=start(corrupt);
    return epoch.slice(0,16).map((pair,index)=>{
      const {frames}=record(state,pair);
      const leaf=s.banks[1].leaves[pair[1]];
      state=frames.at(-1);
      return {index,pair,leaf,frames,margin:Math.abs(state[leaf.store])};
    });
  }
  const dirty=collect(true);
  const indices=['near','far'].map((name,k)=>dirty.reduce((a,b)=>
    (k?b.margin>a.margin:b.margin<a.margin)?b:a).index);
  const distance=(a,b)=>a.filter((v,i)=>v!==b[i]).length;
  function score(state){
    const panels=tests.map(xs=>exam(state,xs));
    return {answers:panels.flatMap(x=>x.answers),
      errors:panels.reduce((n,r)=>n+r.count-r.correct,0)};
  }
  const cases=[];
  for(const corrupt of [true,false]){
    const events=corrupt?dirty:collect(false);
    for(const [k,index] of indices.entries()){
      const {frames,leaf,pair}=events[index];
      const incoming=frames[t][leaf.down];
      const gate=i=>Math.tanh(12*frames[i][leaf.trace]);
      const tail=lessons.slice(index+1);
      function shift(dt,scale){
        let p=frames[t-1].slice();
        const pulse=scale?incoming*(gate(t)/gate(t+dt)):incoming;
        assert(Math.abs(pulse)<=2);
        for(let i=t-1;i<frames.length-1;i++){
          if(i===t)p[leaf.down]=0;
          if(i===t+dt)p[leaf.down]=pulse;
          p=step(s,p,[]);
        }
        if(dt===0)assert.deepEqual(p,frames.at(-1));
        return p;
      }
      const sham=shift(0,false);
      if(challenge){
        const forks=[shift(-1,false),sham,shift(1,false)];
        cases.push({corrupt,selection:k?'far':'near',lesson:index+1,pair,
          ...challenge({record,corrupt,k,forks,tail,tests,ordinary:epoch.slice(0,16),novel:local.slice(0,16)})});
        continue;
      }
      const measure=p=>({now:score(p),later:score(replay(p,tail))});
      const ref=measure(sham);
      const variants=[];
      for(const dt of [-1,1])for(const scale of [false,true]){
        const p=shift(dt,scale);
        const exact=p.every((v,i)=>v===sham[i]);
        const values=exact?ref:measure(p);
        variants.push({dt,scale,exact,write:p[leaf.store],values});
      }
      const [early,,late]=variants;
      const metrics=stage=>{
        const a=early.values[stage],b=late.values[stage];
        return {distance:distance(a.answers,b.answers),
          errors:[a.errors,ref[stage].errors,b.errors],
          fromSham:variants.map(v=>distance(v.values[stage].answers,ref[stage].answers))};
      };
      let sweep;
      if(corrupt&&k===0&&[204,206].includes(w.seed)){
        const refs=[ref,early.values,late.values];
        sweep=[0,.002,.01,.03,.06].map(size=>{
          const paired=[-size,size].map(value=>{
            const p=sham.slice();
            p[leaf.store]=value;
            return measure(p);
          });
          function stats(stage){
            const [negative,positive]=paired.map(x=>x[stage].answers);
            return {between:distance(negative,positive),
              distances:paired.map(x=>refs.map(r=>distance(x[stage].answers,r[stage].answers)))};
          }
          return {size,now:stats('now'),later:stats('later')};
        });
      }
      cases.push({sweep,corrupt,selection:k?'far':'near',lesson:index+1,pair,incoming,
        before:frames[t][leaf.store],write:sham[leaf.store],
        shifts:variants.map(({dt,scale,exact,write})=>({dt,scale,exact,write})),
        now:metrics('now'),later:metrics('later')});
    }
  }
  return {seed:w.seed,edge:best.edge,margins:dirty.map(q=>q.margin),cases};
}
