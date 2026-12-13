'use strict';
const assert=require('node:assert/strict');
const d=require('./results/unknown.json');
const names=['stock','held','complete','available','fallback'];
const count=(rows,p)=>rows.filter(p).length;
const unique=rows=>new Set(rows.map(x=>x.opts.world)).size;
const dir=x=>['true','late'].includes(x.scenario.kind)?-1:1;
const good=(x,k,m=0)=>x.arms[k].final*dir(x)>m;
assert.equal(d.length,336);
for(const x of d){
 const {scenario:s,arms}=x;
 for(const k of names){
   const q=arms[k];
   for(const [i,p] of q.arrivals.entries()){
     const drop=s.mask.includes(i-1);
     assert.equal(p.received,!(drop&&s.layer==='local'));
     assert.equal(p.voter===null,drop);
     if(!p.received){
       assert.deepEqual(p.a,q.arrivals[i-1].a);
       assert.deepEqual(p.p,q.arrivals[i-1].p);
     }
   }
   if(k==='stock'||k==='held')continue;
   const hit=q.seen[1].first<-.10||q.seen[1].second<-.10;
   assert.equal(q.seen[1].admit,k==='complete'?hit&&!s.mask.length:hit||k==='fallback'&&!!s.mask.length);
   assert.equal(!!q.plan,q.seen[1].admit&&Math.abs(q.candidate.v)>=8);
   assert(q.candidate.b.t<q.candidate.t);
   if(q.seen[1].admit)assert.equal(q.locks.at(-1).t,105+s.gap+8);
 }
}
for(const kind of ['true','positive','late','latePositive']){
 for(const mask of ['','1','2','12']){
   const rows=d.filter(x=>x.scenario.kind===kind&&x.scenario.mask.join('')===mask&&x.scenario.layer==='voter');
   console.log(kind,mask||'-','correct',names.map(k=>count(rows,x=>good(x,k))).join('/'),'robust',names.map(k=>count(rows,x=>good(x,k,.005))).join('/'));
 }
}
const pair=(rows,a,b,m=0)=>{
 const w=rows.filter(x=>good(x,b,m)&&!good(x,a,m)),l=rows.filter(x=>!good(x,b,m)&&good(x,a,m));
 return [w.length,l.length,unique(w),unique(l)].join('/');
};
for(const layer of ['voter','local']){
 const rows=d.filter(x=>x.scenario.layer===layer&&x.scenario.mask.length);
 for(const k of names){
   console.log(layer,k,'wins/losses/distinct vs stock',pair(rows,'stock',k),'5mm',pair(rows,'stock',k,.005),
   'retreats',count(rows,x=>dir(x)<0&&x.arms[k].final<0),'false retreats',count(rows,x=>dir(x)>0&&x.arms[k].final<0),
   'fallback gains/losses vs arm',pair(rows,k,'fallback'));
 }
 for(const kind of ['true','positive','late','latePositive']){
   const sub=rows.filter(x=>x.scenario.kind===kind);
   console.log(layer,kind,'available to fallback',pair(sub,'available','fallback'),pair(sub,'available','fallback',.005),'complete to available',pair(sub,'complete','available'));
 }
 const match=rows.filter(x=>dir(x)<0&&x.scenario.mask.includes(x.scenario.kind==='true'?1:2));
 for(const x of match){
   const y=rows.find(y=>y.opts.world===x.opts.world&&y.scenario.kind===(x.scenario.kind==='true'?'positive':'latePositive')&&y.scenario.mask.join()===x.scenario.mask.join());
   for(const k of names){
     const a=x.arms[k],b=y.arms[k];
     if(layer==='local')assert.deepEqual(a.arrivals,b.arrivals);
     else assert.deepEqual(a.arrivals.map(p=>p.voter),b.arrivals.map(p=>p.voter));
     assert.equal(a.final,b.final);
   }
 }
 console.log(layer,'matched',match.length,'changed',count(rows,x=>x.arms.fallback.change.available>=0),'offsets',[...new Set(rows.filter(x=>x.arms.fallback.change.available>=0).map(x=>x.arms.fallback.change.available-105-x.scenario.gap))]);
}
for(const k of names){
 const rows=d.filter(x=>x.scenario.layer==='local');
 const alt=x=>d.find(y=>x.opts.world===y.opts.world&&y.scenario.kind===x.scenario.kind&&y.scenario.layer==='voter'&&y.scenario.mask.join()===x.scenario.mask.join());
 console.log('layer differences',k,count(rows,x=>x.arms[k].final!==alt(x).arms[k].final),count(rows,x=>good(x,k)!==good(alt(x),k)));
}
