'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
const step=Pilot.prototype.step;
const norm=x=>Math.hypot(...x);
function read(packets,phase,seed){
 const m=new Memory(seed),[w,b]=global.KnockPorts[seed].onset;
 let prev,above=false,last=-Infinity,pending;
 const plans={},events=[];
 for(const p of packets){
   const t=p.t,seen=t%5===phase;
   let pulse=false,edge;
   if(seen&&prev){
     edge=norm(p.a.map((v,k)=>v-prev.a[k]));
     const high=w*edge+b>0;
     pulse=high&&!above&&t-last>=6;
     above=high;
     if(pulse){last=t;events.push(t);}
   }
   const older=m.step(pulse)[1];
   if(!seen)continue;
   if(pending&&t===pending.t+5&&pending.cmd*(p.x-prev.x)<0){
      plans.wait={...pending,t,post:norm(p.a)};
      if(norm(p.a)<=.05)plans.returned=plans.wait;
   }
   if(!pending&&pulse&&older&&m.line.subarray(40,50).some(Boolean)&&Math.abs(p.x-prev.x)>=8){
     pending={t,cmd:-100*Math.sign(p.x-prev.x),edge,pre:norm(prev.a)};
     plans.immediate=pending;
     if(edge>=.18)plans.strong=pending;
     if(pending.pre<=.05)plans.quiet=pending;
   }
   prev=p;
 }
 return {plans,events};
}
function execute(opts,kind,amp,plan){
 const packets=[];
 const genuine=kind==='true'?150:kind==='early'?153:0;
 Pilot.prototype.step=function(packet){
   const t=packet.tick;
   let add=0;
   if(genuine)add+=amp*([1,-.25,.1][t-genuine]??0);
   if(kind==='split'&&(t===145||t===150))add+=(t===145?-1:1)*amp/2;
   if(['spike','echo','early'].includes(kind)&&t===150)add+=amp;
   if(kind==='echo'&&t===155)add+=amp*.6;
   if(add){
     const theta=opts.angle-packet.pose.th;
     packet.acc=[packet.acc[0]+add*Math.cos(theta),packet.acc[1]+add*Math.sin(theta)];
   }
   packets.push({t,a:packet.acc,x:Math.round(packet.pose.pos[0]*1000),h:Math.round(packet.pose.th*180/Math.PI)});
   const out=step.call(this,packet);
   if(plan&&t>plan.t&&t<=plan.t+5)out.wheels=[plan.cmd,plan.cmd];
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=step;}
 assert(!rows.some(r=>r.wall||r.fault));
 if(plan)assert(rows.slice(plan.t+1,plan.t+6).every(r=>r.wheels.every(v=>v===plan.cmd)));
 return {packets,rows,final:rows[(genuine||150)+80].projection,events:rows.filter(r=>r.pulse).map(r=>r.tick)};
}
function scene(opts,kind,amp){
 const base=execute(opts,kind,amp),phases=[],arms={};
 for(let phase=0;phase<5;phase++){
   const h=read(base.packets,phase,opts.seed);
   phases.push(h);
   for(const [name,q] of Object.entries(h.plans)){
     assert.deepEqual(read(base.packets.slice(0,q.t+1),phase,opts.seed).plans[name],q);
     const key=q.t+'_'+q.cmd;
     if(key in arms)continue;
     const test=execute(opts,kind,amp,q);
     assert.deepEqual(base.rows.slice(0,q.t+1),test.rows.slice(0,q.t+1));
     arms[key]=test.final;
   }
 }
 return {final:base.final,events:base.events,phases,arms,packets:base.packets};
}
const data=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.309,-.649,Math.PI-.42,Math.PI+.824].entries()){
 const opts={seed,floor,angle,world:278100+i,mode:'hungry',strength:.235,taps:[105],length:240};
 const control=scene(opts,'single',0);
 for(const amp of [.145,.220]){
   const cases={single:control};
   for(const k of ['true','split','spike','echo','early'])cases[k]=scene(opts,k,amp);
   for(const k of ['spike','echo','early'])assert.deepEqual(cases.true.packets.slice(0,151),cases[k].packets.slice(0,151));
   assert.deepEqual(cases.spike.packets.slice(0,155),cases.echo.packets.slice(0,155));
   assert.deepEqual(cases.spike.packets.slice(0,153),cases.early.packets.slice(0,153));
   const records={};
   for(const [k,q] of Object.entries(cases))records[k]={...q,packets:q.packets.slice(100,161)};
   data.push({opts,amp,records});
 }
 console.log(data.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
