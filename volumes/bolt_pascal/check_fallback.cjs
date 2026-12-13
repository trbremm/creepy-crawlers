'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const data=require('./results/fallback.json');
const report={};
for(const fresh of [false,true]){
 const all=data.filter(r=>r.fresh===fresh),a=all.filter(r=>r.trials.length);
 let t=report[fresh?'fresh':'prior']={n:all.length,eligible:a.length,ordinary:a.filter(r=>r.base<0).length,
  ordinaryEnergy:a.reduce((z,r)=>z+r.energy,0)/a.length};
 console.log(t);
 for(const copy of fresh?['request','native']:['request']){
  for(const transport of ['sent','silent','fallback'])for(const second of [false,true]){
    const pick=r=>r.trials.find(q=>q.effortCopy===copy&&q.transport===transport&&q.second===second);
    for(const r of a){
      const x=pick(r);
      for(const [i,q] of x.commands.entries()){
        assert.equal(q.t,152+i);
        const first=r.trials[0].commands[0].request;
        assert.deepEqual(q.request,i<5?first:second?x.choice:null);
        assert.deepEqual(q.applied,i<5?(transport==='sent'?first:transport==='silent'?[0,0]:q.native):second?x.choice:q.native);
      }
    }
    const key=[copy,transport,second?'two':'one'].join('-');
    const count=f=>a.filter(r=>f(pick(r),r)).length;
    const mean=f=>a.reduce((z,r)=>z+f(pick(r),r),0)/a.length;
    const v=t[key]={returns:count(x=>x.final<0),saved:count((x,r)=>x.final<0&&r.base>=0),
      lost:count((x,r)=>x.final>=0&&r.base<0),different:count(x=>x.first>=0),
      mm:mean((x,r)=>(r.base-x.final)*1000),effort:mean(x=>x.energy),energyDelta:mean((x,r)=>x.energy-r.energy)};
    console.log(key,...Object.values(v).map(x=>+x.toFixed(3)));
  }
 }
}
fs.writeFileSync(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'});
