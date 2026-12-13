'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const {run}=require('./pilot.cjs');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
const {rng}=require('./snapshot/docs/bolt/tapear.js');
function detect(samples,seed){
 const [w,b]=global.KnockPorts[seed].onset;
 const edges=[],confirmed=[];
 let above=false;
 for(let i=1;i<samples.length;i++){
   const x=samples[i],pre=samples[i-1];
   const high=w*Math.hypot(x[0]-pre[0],x[1]-pre[1])+b>0;
   if(high&&!above&&i-(edges.at(-1)??-Infinity)>=6)edges.push(i);
   if(edges.at(-1)===i-1){
     const ref=samples[i-2],h=pre.map((v,j)=>v-ref[j]);
     if(h[0]*(x[0]-ref[0])+h[1]*(x[1]-ref[1])<-.10*(h[0]**2+h[1]**2))confirmed.push(i);
   }
   above=high;
 }
 function late(events){
   const m=new Memory(seed),out=[];
   for(let i=0;i<samples.length;i++){
     const z=m.step(events.includes(i));
     if(events.includes(i)&&z[1]&&m.line.subarray(40,50).some(Boolean))out.push(i);
   }
   return out;
 }
 return {edges,confirmed,fast:late(edges),tail:late(confirmed)};
}
const shapes={prompt:[1,-.35,.08],weak:[1,-.05,.1],delayed:[1,0,-.35,.1],
  positive:[1,.2,.05],spike:[1],disturbance:[1,-.2],quiet:[0]};
const data=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const gap of [45,49])for(let i=0;i<8;i++){
 const t=105+gap,world=125000+seed*1000+gap*10+i;
 const opts={seed,floor,world,angle:i*.82+.31,strength:.24,taps:[105],length:t+5};
 const rows=run(opts).rows;
 const rand=rng(world+110);
 const quiet=rows.map(r=>r.acc.map(v=>v+rand.uniform(-.006,.006)));
 const angle=opts.angle+(i%2)*Math.PI,rot=(i%4>=2?Math.PI/3:0),strength=[.17,.21,.26,.3][Math.floor(i/2)];
 const trials={};
 for(const [name,shape] of Object.entries(shapes)){
   const trace=quiet.map((x,j)=>{
     const th=angle-rows[j].th+(j>t?rot:0);
     return x.map((v,k)=>v+(shape[j-t]??0)*strength*[Math.cos(th),Math.sin(th)][k]);
   });
   const q=detect(trace,seed);
   for(let d=0;d<5;d++){
     const prefix=detect(trace.slice(0,t+d+1),seed);
     for(const k of Object.keys(q))assert.deepEqual(prefix[k],q[k].filter(j=>j<=t+d));
   }
   trials[name]=q;
 }
 data.push({opts,t,rot,strength,trials});
}
for(const k of Object.keys(shapes)){
 const n=f=>data.filter(r=>f(r.trials[k],r.t)).length;
 console.log(k,n((q,t)=>q.fast.includes(t))*5,n((q,t)=>q.tail.includes(t+1))*4);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
