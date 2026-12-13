'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const data=require('./results/opportunity.json');
const branches=data.flatMap((r,i)=>r.cases.map(q=>({...q,...r.opts,id:i})));
for(const r of branches){
 assert.deepEqual(r.variants[0].plan,r.variants[3].plan);
 for(const variant of r.variants){
   if(!variant.plan)continue;
   const {t,v,cmd}=variant.plan;
   assert.equal(v,r.packets[t/5].x-r.packets[t/5-1].x);
   assert.equal(cmd,-Math.sign(v)*100);
   assert(Math.abs(v)>=8&&t!==variant.missing);
   for(const delay of [20,40,80]){
     const q=r.arms[variant.key][delay];
     assert.deepEqual(q.actions.map(x=>x.t),[0,1,2,3,4].map(j=>t+delay/20+j));
     assert(q.actions.every(x=>x.cmd===cmd));
   }
 }
}
function summarize(g,i=0){
 const eligible=g.filter(x=>x.variants[i].plan);
 const n=(a,f)=>a.filter(f).length;
 const out={n:g.length,starts:new Set(g.map(r=>r.id)).size,eligible:eligible.length,eligibleStarts:new Set(eligible.map(r=>r.id)).size,
   fail:n(g,x=>x.ordinary.final>=0),zero:n(g,x=>x.ordinary.final===0),eligibleFail:n(eligible,x=>x.ordinary.final>=0),
   failStarts:new Set(eligible.filter(x=>x.ordinary.final>=0).map(x=>x.id)).size,
   hostBoth:n(g,x=>String(x.variants[i].events)==='105,150'),pilotBoth:n(g,x=>String(x.ordinary.events)==='105,150')};
 for(const d of [20,40,80]){
  const a=eligible.map(r=>({r,b:r.ordinary,y:r.arms[r.variants[i].key][d]}));
  const win=q=>q.b.final>=0&&q.y.final<0,loss=q=>q.b.final<0&&q.y.final>=0;
  const mean=f=>a.length?a.reduce((s,q)=>s+f(q),0)/a.length:null;
  out[d]={wins:n(a,win),loss:n(a,loss),winStarts:new Set(a.filter(win).map(q=>q.r.id)).size,lossStarts:new Set(a.filter(loss).map(q=>q.r.id)).size,
    mm:mean(q=>1000*(q.b.final-q.y.final)),travel:mean(q=>1000*(q.y.travel-q.b.travel)),
    wrong:a.reduce((z,q)=>z+q.y.actions.filter(x=>x.wrong).length,0),
    regress:n(a,q=>q.y.final>q.b.final),pilotMiss:n(a,q=>String(q.b.events)!=='105,150')};
 }
 return out;
}
const groups={all:summarize(branches)};
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])groups[seed+floor]=summarize(branches.filter(q=>q.seed===seed&&q.floor===floor));
for(const strength of [.125,.135,.235])groups['s'+strength]=summarize(branches.filter(r=>r.strength===strength));
for(const dir of [0,-1,1])groups['dir'+dir]=summarize(branches.filter(r=>r.dir===dir));
for(let i=1;i<=3;i++)groups['omit'+i]=summarize(branches,i);
for(const [k,g] of Object.entries(groups))console.log(k,g.n,g.eligible,g.fail,g.eligibleFail,g.hostBoth,g.pilotBoth,...[20,40,80].map(d=>[g[d].wins,g[d].loss,g[d].mm?.toFixed(2),g[d].travel?.toFixed(2),g[d].wrong].join('/')));
console.log(groups.all);
fs.writeFileSync(process.argv[2],JSON.stringify(groups,null,2),{flag:'wx'});
