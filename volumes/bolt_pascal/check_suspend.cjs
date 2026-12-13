'use strict';
const assert=require('node:assert/strict');
const d=require(process.argv[2]||'./results/suspend.json');
const modes=['normal','rawZero','okZero','rawMatch','okMatch','rawBrake','okBrake'];
const arm=(x,k)=>k.endsWith('Match')?x.arms.normal.candidate?.ok?arm(x,k.replace('Match','Zero')):x.arms.normal:x.arms[k]||x.arms.normal;
const count=(rows,p)=>rows.filter(p).length;
const mean=(rows,f)=>+(1000*rows.reduce((s,x)=>s+f(x),0)/rows.length).toFixed(3);
const good=(x,k)=>arm(x,k).final*((['true','missingTrue'].includes(x.scenario.kind)&&x.scenario.gap<=49)?-1:1)>0;
assert.equal(d.length,132);
for(const x of d){
 for(const k of modes){
   const q=arm(x,k),p=q.candidate;
   if(!p){assert([50].includes(x.scenario.gap)||x.scenario.kind==='single');continue;}
   assert(p.b.t<p.t&&p.a.t===p.b.t-5);
   const Theta=p.b.h*Math.PI/180;
   const v=(p.b.p[0]-p.a.p[0])*Math.cos(Theta)+(p.b.p[1]-p.a.p[1])*Math.sin(Theta);
   assert.equal(p.ok,Math.abs(v)>=8);
   assert.equal(p.status,x.arms.normal.candidate.status);
   const active=k!=='normal'&&(k.startsWith('raw')||p.status==='approve')&&(k.endsWith('Zero')||p.ok);
   assert.equal(!!q.plan,active);
   if(active){
     const t=Math.max(p.free,p.t+(k.startsWith('raw')?1:3));
     assert.equal(t,q.plan.start);
     const cmd=k.endsWith('Brake')?-100*Math.sign(v):0;
     assert(q.tr.filter(u=>u.t>=t&&u.t<t+5).every(u=>u.w.every(b=>b===cmd)));
     if(k.endsWith('Brake'))assert.equal(t,arm(x,k.replace('Brake','Match')).plan.start);
   }
 }
}
for(const label of new Set(d.map(x=>x.scenario.kind+x.scenario.gap))){
 const rows=d.filter(x=>x.scenario.kind+x.scenario.gap===label);
 console.log(label,'eligible',count(rows,x=>x.arms.normal.candidate?.ok),'status',[...new Set(rows.map(x=>x.arms.normal.candidate?.status))].join(),'ok',modes.map(k=>count(rows,x=>good(x,k))).join('/'));
 if(rows[0].scenario.kind==='true'&&rows[0].scenario.gap<=49)console.log('motion',modes.map(k=>[mean(rows,x=>arm(x,k).tr[2].x-arm(x,k).tr[0].x),mean(rows,x=>arm(x,k).tr[2].v)].join(',')).join(' / '));
}
for(const [a,b] of [['normal','rawZero'],['normal','okZero'],['normal','rawBrake'],['normal','okBrake'],['rawMatch','rawBrake'],['okMatch','okBrake'],['okBrake','rawBrake']]){
 console.log(a,b,'wins',count(d,x=>!good(x,a)&&good(x,b)),'losses',count(d,x=>good(x,a)&&!good(x,b)));
}
const eligible=d.filter(x=>x.arms.okBrake);
for(const k of modes){
 console.log(k,'approved eligible',eligible.length,'approval dx,v',mean(eligible,x=>arm(x,k).tr[2].x-arm(x,k).tr[0].x),mean(eligible,x=>arm(x,k).tr[2].v),'at +160ms',mean(eligible,x=>arm(x,k).tr[8].x-arm(x,k).tr[0].x),mean(eligible,x=>arm(x,k).tr[8].v),'reversal ticks',eligible.reduce((s,x)=>s+arm(x,k).tr.filter(u=>u.t>=arm(x,k).plan?.start&&u.t<arm(x,k).plan.start+5&&u.v<0).length,0));
}
for(const x of d.filter(x=>x.scenario.kind==='missingTrue')){
 const y=d.find(r=>r.scenario.kind==='missingFalse'&&JSON.stringify(x.opts)===JSON.stringify(r.opts));
 for(const k of modes)assert.equal(arm(x,k).final,arm(y,k).final);
}

for(const k of ['rawBrake','okBrake']){
 const signed=d.filter(x=>x.scenario.kind==='true'&&[45,48,49].includes(x.scenario.gap));
 const key=x=>JSON.stringify(x.opts);
 const rescued=signed.filter(x=>!good(x,'normal')&&good(x,k));
 console.log(k,'unique rescues',new Set(rescued.map(key)).size,'by floor',rescued.map(x=>x.opts.seed+x.opts.floor));
 const veto=d.filter(x=>x.scenario.kind==='False'&&arm(x,k).plan);
 if(veto.length)console.log('unnecessary veto brakes',veto.length,'endpoint delta',mean(veto,x=>arm(x,k).final-arm(x,'normal').final));
}
if(process.argv[2])for(const x of eligible)for(const k of modes){
 assert.equal(arm(x,k).locks.at(-1).t,x.arms.normal.candidate.t+8);
}
