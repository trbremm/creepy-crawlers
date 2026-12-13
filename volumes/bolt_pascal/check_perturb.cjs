'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const {cut,rows}=require('./results/perturb.json');
const old=require('./results/either.json').rows;
const base=r=>old.find(x=>x.opts.world===r.opts.world);
const key=q=>[q.fault,q.width,q.dir].join('/');
const match=(r,q)=>r.cases.find(x=>key(x)===key(q));
const mean=a=>a.reduce((z,v)=>z+v,0)/a.length;
const chosen=(q,k)=>q.actions[k]?q.half:q.zero;
const flip=(q,k)=>Number(chosen(q,k)<0)-Number(q.zero<0);
const arms=['never','always','acc','progress','change','either'];
assert.equal(rows.length,144);
for(const r of rows){
 assert.equal(!!r.cmd,Math.abs(r.initial)>=8);
 assert.equal(r.cases.length,r.cmd?10:0);
 for(const q of r.cases){
   const x=q.packets.map(p=>p.x);
   const p=-Math.sign(r.cmd)*(x[10]-x[5]),delta=p-Math.abs(x[5]-x[0]);
   assert.equal(q.actions.acc,q.packets[10].a[0]*Math.sign(r.cmd)<=cut);
   assert.equal(q.actions.change,p>=6&&delta>=-2);
   assert.equal(q.actions.either,q.actions.acc||q.actions.change);
 }
}
const combined={};
for(const group of ['angle+','angle-','noise+','noise-','all']){
 const a=rows.filter(r=>group==='all'||r.name===group);
 const yes=a.filter(r=>r.cmd);
 const stats=combined[group]={eligible:yes.length,gained:yes.filter(r=>!base(r).cmd).length,
  dropped:a.filter(r=>base(r).cmd&&!r.cmd).length,starts:new Set(yes.map(r=>r.opts.world)).size};
 for(const k of arms){
   const s=stats[k]={branches:yes.length*10,success:0,rescues:0,loss:0,retry:0,wrong:0,retained:0,retainedLoss:0,newWins:0,newLosses:0,lostVsAcc:0};
   const perStart=new Map(),wins=new Set(),losses=new Set();
   for(const r of yes){
    const w=r.opts.world;
    if(!perStart.has(w))perStart.set(w,[]);
    for(const q of r.cases){
     const before=match(base(r),q),past=before?flip(before,k):0,f=flip(q,k);
     s.success+=Number(chosen(q,k)<0);
     s.retry+=Number(q.actions[k]&&!!q.sent);
     s.wrong+=q.actions[k]?q.wrong:0;
     s.lostVsAcc+=Number(chosen(q,'acc')<0&&chosen(q,k)>=0);
     if(f>0){wins.add(w);s.rescues++;if(past===1)s.retained++;else s.newWins++;}
     if(f<0){losses.add(w);s.loss++;if(past===-1)s.retainedLoss++;else s.newLosses++;}
     perStart.get(w).push((q.zero-chosen(q,k))*1000);
    }
   }
   s.winningStarts=wins.size;s.losingStarts=losses.size;
   const changes=Array.from(perStart.values(),mean);
   s.meanGainMM=mean(changes);s.range=[Math.min(...changes),Math.max(...changes)];
 }
 console.log(group,stats.eligible,stats.gained,stats.dropped,stats.acc.rescues,stats.change.rescues,stats.change.loss,stats.either.rescues,stats.either.loss);
}
const examples=[];
for(const r of old)for(const q of r.cases.filter(q=>flip(q,'either'))){
 const same=rows.filter(z=>z.opts.world===r.opts.world);
 const variants=same.map(z=>{
   const x=match(z,q);
   if(!x)return {name:z.name,ineligible:true};
   return {name:z.name,zero:x.zero*1000,half:x.half*1000,acc:x.actions.acc,change:x.actions.change,either:x.actions.either,flip:flip(x,'either')};
 });
 examples.push({world:r.opts.world,branch:key(q),zero:q.zero*1000,half:q.half*1000,variants});
}
console.log(combined.all);
for(const r of examples)console.log(r.world,r.branch,r.variants.map(v=>v.flip));
console.log(examples.find(x=>x.world===142132&&x.branch==='lost/1/1'));
fs.writeFileSync(process.argv[2],JSON.stringify({combined,examples},null,2),{flag:'wx'});
