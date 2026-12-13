'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const rows=require('./results/dispatch.json'),earlier=require('./results/clock.json');
const {cut}=require('./results/observable_exam.json');
const all=rows.flatMap((r,i)=>r.phases.map(p=>({p,base:r.ordinary,old:earlier[i],world:r.opts.world})));
const active=all.filter(r=>r.p.results.length);
console.log('all',all.length,'cue',all.filter(x=>x.p.cues.length).length,'active',active.length);
assert(active.every(x=>x.old.aligned&&x.p.phase===0));
const report=[];
for(let i=0;i<5;i++){
 for(const fault of ['delivered','dropped']){
  const a=active.map(({world,p,base,old})=>{
   const r=p.results[i],arms=r[fault];
   const [d,c,m]=r.budget;
   const prior=old.cases.find(q=>q.end===0&&q.fault===(fault==='delivered'?'lost':'drop'));
   assert.equal(prior.fallback,base);
   for(const k of ['one','zero','retry']){
     const {plans,edits,stop}=arms[k];
     const [first,follow]=plans;
     for(const z of plans)assert(z.receive===z.capture+d&&z.ready===z.receive+c&&z.execute===z.ready+m);
     assert.equal(first.cmd,-Math.sign(first.v)*100);
     assert.equal(follow.v,follow.x-first.x);
     const s=Math.sign(first.cmd);
     assert.equal(follow.cmd,follow.v*s<0&&s*follow.acc[0]<=cut?50*s:0);
     assert.equal(20*stop,first.execute+(k==='one'?100:200));
     for(const e of edits)assert(e.tick*20>=plans[e.slot-1].execute&&e.tick*20<plans[e.slot-1].execute+100);
   }
   if(!i){assert.equal(arms.zero.final,prior.zero);assert.equal(arms.retry.final,arms.retry.plans[1].cmd?prior.half:prior.zero);}
   return {world,base,mask:r.mask.final,one:arms.one.final,zero:arms.zero.final,retry:arms.retry.final,
     active:!!arms.retry.plans[1].cmd,wrong:arms.retry.edits.filter(x=>x.wrong).length};
  });
  const result={ms:[0,20,40,80,100][i],fault,tries:a.filter(x=>x.active).length,wrong:a.reduce((z,x)=>z+x.wrong,0)};
  const compare=(k,b)=>({ok:a.filter(x=>x[k]<0).length,save:a.filter(x=>x[k]<0&&x[b]>=0).length,
    loss:a.filter(x=>x[k]>=0&&x[b]<0).length,mm:1000*a.reduce((z,x)=>z+x[b]-x[k],0)/a.length});
  for(const key of ['base','mask','one','zero','retry'])result[key]=compare(key,'base');
  result.retryVsZero=compare('retry','zero');result.zeroVsOne=compare('zero','one');result.retryVsOne=compare('retry','one');
  console.log(result.ms,fault,result.tries,result.wrong,...['base','mask','one','zero','retry','retryVsZero','zeroVsOne','retryVsOne'].map(k=>[result[k].ok,result[k].save,result[k].loss,result[k].mm.toFixed(2)].join('/')));
  report.push({...result,a});
 }
}
fs.writeFileSync(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'});
