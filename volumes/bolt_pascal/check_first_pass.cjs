'use strict';
const assert=require('node:assert/strict');
const d=require('./results/first_pass.json');
assert.equal(d.length,330);
const names=['stock','normal','rawMatch','rawBrake','fastMatch','fastBrake','okMatch','okBrake'];
const run=(x,k,p=x.phase)=>k==='stock'?x.base:x.paths[x.phases[p]?.dispatch[k]]||x.normal;
const count=(rows,p)=>rows.filter(p).length;
const unique=rows=>new Set(rows.map(x=>x.opts.world)).size;
const good=(x,k,p)=>run(x,k,p).final*(['single','bi','positive','expired'].includes(x.scenario.kind)?1:-1)>0;
for(const x of d){
 const c=x.normal.candidate;
 if(!c)continue;
 const q=x.normal.seen[1];
 for(const [p,o] of x.phases.entries()){
   const [b,a]=x.normal.samples.filter(u=>u.t%5===p).reverse();
   assert.equal(c.t-b.t,o.age);
   const v=(b.p[0]-a.p[0])*Math.cos(b.h*Math.PI/180)+(b.p[1]-a.p[1])*Math.sin(b.h*Math.PI/180);
   assert.equal(o.cmd,Math.abs(v)>=8?-Math.sign(v)*100:0);
   for(const k of names.slice(2)){
     const a=run(x,k,p),plan=a.plan;
     const admit=q.first<-.10||q.second<-.10;
     assert.equal(!!plan,!!o.cmd&&(k.startsWith('raw')||admit));
     if(plan){
       const dt=k.startsWith('raw')?1:k.startsWith('fast')&&q.first<-.10?2:3;
       assert.equal(plan.start,Math.max(c.free,c.t+dt));
       assert.equal(plan.cmd,k.endsWith('Match')?0:o.cmd);
       if(a.seen[1].admit)assert.equal(a.locks.at(-1).t,c.t+8);
     }
   }
 }
}
for(const k of new Set(d.map(x=>x.scenario.kind))){
 const rows=d.filter(x=>x.scenario.kind===k);
 console.log(k,'admit',count(rows,x=>x.normal.seen[1]?.admit),'eligible',count(rows,x=>x.phases[x.phase]?.cmd),'fast dt',...[2,3].map(t=>count(rows,x=>run(x,'fastBrake').plan?.start===105+x.scenario.gap+t)),'correct',names.map(a=>count(rows,x=>good(x,a))).join('/'),'feedback',count(rows,x=>run(x,'rawBrake').seen[1]?.admit!==x.normal.seen[1]?.admit));
}
for(const rows of [d,d.filter(x=>x.scenario.kind==='true')]){
 for(const [a,b] of [['normal','fastBrake'],['stock','fastBrake'],['fastMatch','fastBrake'],['okBrake','fastBrake'],['fastBrake','rawBrake']]){
   const w=rows.filter(x=>!good(x,a)&&good(x,b)),l=rows.filter(x=>good(x,a)&&!good(x,b));
   console.log(rows.length,a,b,'wins',w.length,unique(w),'losses',l.length,unique(l),'slick wins',count(w,x=>x.opts.floor==='slick'));
 }
}
const clean=d.filter(x=>x.scenario.kind==='true');
for(let age=1;age<=5;age++){
 const per=clean.map(x=>({...x,phase:x.phases.findIndex(p=>p.age===age)}));
 console.log(age,'eligible',count(per,x=>x.phases[x.phase].cmd),'success',names.map(a=>count(per,x=>good(x,a))).join('/'));
}
console.log('eligibility changes',count(clean,x=>new Set(x.phases.map(o=>o.cmd)).size>1));
for(const a of ['fastBrake','okBrake','rawBrake']){
 const wins=clean.filter(x=>x.phases.some((_,p)=>!good(x,'normal',p)&&good(x,a,p)));
 console.log(a,'possible wins',wins.length,'all phases',count(wins,x=>x.phases.every((_,p)=>good(x,a,p))));
}
