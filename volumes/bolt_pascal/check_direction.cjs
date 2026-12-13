'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const data=require('./results/direction.json');
const report={};
for(const name of Object.keys(data[0])){
 const a=data.flatMap((f,id)=>f[name].phases.map((q,p)=>({r:f[name],id,p,q})));
 const second=a[0].r.opts.taps[1];
 const eligible=a.filter(x=>x.q.plans.none);
 const stats={n:a.length,same:a.filter(x=>x.q.same).length,zero:a.filter(x=>x.q.relative===0).length,
  weak:a.filter(x=>x.q.relative>0&&!x.q.same).length,
  maxTurn:Math.max(0,...eligible.map(x=>Math.abs(x.q.plans.none.turn)*180/Math.PI)),
  flip:eligible.filter(x=>!!x.q.plans.aligned!==!!x.q.plans.body).length};
 for(const k of ['none','body','aligned']){
   const b=stats[k]={};
   for(const delay of [20,40,80]){
     const d=a.map(({q,p,r,id})=>{
       const plan=q.plans[k];
       if(plan){
         assert.equal(plan.t%5,p);assert(Math.abs(plan.v)>=8);
         if(k!=='none')assert(plan[k]>=.5);
       }
       const result=plan?r.arms[plan.t+'_'+plan.cmd][delay]:r.final;
       const s=second?-1:1;
       return {id,plan,prior:s*r.final>0,ok:s*result>0,early:!!(second&&plan&&plan.t<second),mm:1000*s*(result-r.final)};
     });
     const n=f=>d.filter(f).length;
     b[delay]={act:n(x=>x.plan),starts:new Set(d.filter(x=>x.plan).map(x=>x.id)).size,early:n(x=>x.early),
      wins:n(x=>!x.prior&&x.ok),loss:n(x=>x.prior&&!x.ok),mm:d.reduce((z,x)=>z+x.mm,0)/d.length};
   }
 }
 report[name]=stats;
 console.log(name,stats.same,stats.weak,stats.flip,stats.maxTurn.toFixed(1),...['none','body','aligned'].map(k=>[stats[k][20].act,stats[k][20].early,stats[k][20].wins,stats[k][20].loss,stats[k][40].wins,stats[k][40].loss,stats[k][80].wins,stats[k][80].loss].join('/')));
}
for(const f of data)for(const d of ['parallel','opposite','orthogonal']){
 const a=f[d+'Single'],b=f[d+'48_0'];
 assert.deepEqual(a.packets.slice(0,53),b.packets.slice(0,53));
 for(let p=0;p<5;p++)for(const k of ['none','body','aligned']){
   const q=b.phases[p].plans[k];
   if(q&&q.t<153)assert.deepEqual(q,a.phases[p].plans[k]);
 }
}
fs.writeFileSync(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'});
