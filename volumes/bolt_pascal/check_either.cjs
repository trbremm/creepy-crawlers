'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const {rows,cut}=require('./results/either.json');
const eligible=rows.filter(r=>r.cmd);
for(const r of eligible){
 assert.equal(new Set(r.cases.map(q=>[q.width,q.dir,q.fault].join())).size,10);
 const first=r.cases[0].packets.slice(0,6);
 for(const q of r.cases){
   assert.deepEqual(q.packets.slice(0,6),first);
   const cmd=Math.sign(r.cmd),x=q.packets.map(p=>p.x);
   const p=(x[5]-x[10])*cmd,delta=p-(x[0]-x[5])*cmd;
   assert.equal(p,q.p);assert.equal(delta,q.delta);
   assert.equal(q.actions.either,q.actions.acc||q.actions.change);assert.equal(q.actions.change,p>=6&&delta>=-2);
   assert.equal(q.actions.progress,p>=6);
   assert.equal(q.actions.acc,q.packets[10].a[0]*cmd<=cut);
   assert.equal(q.effort,q.sent**2*5);
   assert.equal(q.dv,q.dir*.035*.02*9.81);
 }
}
const data=eligible.flatMap(r=>r.cases.map(q=>({...q,world:r.opts.world})));
function table(a){
 const t={};
 for(const k of ['never','always','acc','progress','change','either']){
   const sum=f=>a.reduce((z,q)=>z+Number(f(q)),0);
   const act=q=>q.actions[k],final=q=>act(q)?q.half:q.zero;
   t[k]={n:a.length,returns:sum(q=>final(q)<0),rescued:sum(q=>q.zero>=0&&final(q)<0),
     lost:sum(q=>q.zero<0&&final(q)>=0),missed:sum(q=>q.zero>=0&&q.half<0&&!act(q)),
     wrong:sum(q=>act(q)?q.wrong:0),wrongMagnitude:sum(q=>act(q)?q.wrongForce:0),
     retries:sum(q=>act(q)&&!!q.sent),effort:sum(q=>act(q)?q.effort:0),diagnosis:sum(q=>act(q)===(q.fault==='drop')),
     lostVsAcc:sum(q=>(q.actions.acc?q.half:q.zero)<0&&final(q)>=0),
     gainVsAcc:sum(q=>(q.actions.acc?q.half:q.zero)>=0&&final(q)<0)};
 }
 return t;
}
const groups={all:table(data)};
for(const f of ['drop','lost'])groups[f]=table(data.filter(q=>q.fault===f));
for(const w of [0,1,5])groups['width'+w]=table(data.filter(q=>q.width===w));
for(const d of [-1,1])groups['sign'+d]=table(data.filter(q=>q.dir===d));
console.log('eligible',eligible.length);
for(const k of ['all','drop','lost','width0','width1','width5']){console.log(k);for(const key in groups[k])console.log(key,...Object.values(groups[k][key]));}
for(const pair of [['acc','change'],['change','acc']]){
 const r=data.find(q=>q.zero>=0&&q.half<0&&q.actions[pair[0]]&&!q.actions[pair[1]]);
 if(r)console.log(pair,r.world,r.fault,r.width,r.dir,r.p,r.delta,r.read,r.zero,r.half);
}
fs.writeFileSync(process.argv[2],JSON.stringify(groups,null,2),{flag:'wx'});

