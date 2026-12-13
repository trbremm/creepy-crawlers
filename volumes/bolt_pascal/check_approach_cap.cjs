'use strict';
const assert=require('node:assert/strict');
const d=require('./results/approach_cap.json'),old=require('./results/clean_force.json');
const count=(rows,p)=>rows.filter(p).length;
const mean=(rows,f,n=1)=>+(n*rows.reduce((s,x)=>s+f(x),0)/rows.length).toFixed(3);
const modes=['base','uniform','cap'];
for(const floor of ['nominal','slick']){
 const pre=old.filter(x=>x.opts.floor===floor&&x.arms.regular.plan);
 for(const x of pre){
   const {regular:a,strong:b}=x.arms;
   assert.deepEqual(a.motion.slice(0,4),b.motion.slice(0,4));
   assert.equal(a.plan.t,b.plan.t);
   assert.equal(a.locks.at(-1).t,b.locks.at(-1).t);
 }
 console.log(floor,'entry to release mm/s');
 for(const k of ['regular','strong'])console.log(k,[3,4,5,6,7,8].map(i=>mean(pre,x=>x.arms[k].motion[i].v,1000)));
 const rows=d.filter(x=>x.opts.floor===floor);
 for(const policy of modes){
   const arm=(x,k)=>x.cases[k][policy],single=x=>arm(x,'single'),repeat=x=>arm(x,'canonical');
   for(const x of rows)for(const cases of Object.values(x.cases)){
     const q=cases[policy];
     for(const [i,t] of q.scaleTrace.entries()){
        assert.equal(t.t,q.scaleTrace[0].t+i*5);
        assert(t.b.t<t.t&&t.b.t-t.a.t===5);
        const v=Math.hypot(...t.b.p.map((p,j)=>p-t.a.p[j]));
        assert.equal(t.gain,policy==='uniform'||policy==='cap'&&v>=8?.70:1);
     }
   }
   console.log(policy,'single mm',mean(rows,x=>single(x).approach,1000),'t50 n',count(rows,x=>single(x).t50!==null),'conditional ms',mean(rows.filter(x=>single(x).t50!==null),x=>single(x).t50,20),'peak mm and mm/s',mean(rows,x=>repeat(x).atPeak,1000),mean(rows,x=>repeat(x).motion[0].v,1000),'brakes',count(rows,x=>repeat(x).plan));
   console.log('strict,5mm',Object.keys(rows[0].cases).map(k=>{
     const sign=['canonical','short'].includes(k)?-1:1;
     return [k,...[0,.005].map(v=>count(rows,x=>sign*arm(x,k).final>v))].join('/');
   }).join(' '));
   console.log('wins losses',count(rows,x=>repeat(x).final<0&&x.cases.canonical.base.final>=0),count(rows,x=>repeat(x).final>=0&&x.cases.canonical.base.final<0),'changed eligibility',count(rows,x=>!!repeat(x).plan!==!!x.cases.canonical.base.plan),'delayed 50',count(rows,x=>single(x).t50>x.cases.single.base.t50));
 }
}
