'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
const step=Pilot.prototype.step;
const vec=a=>[Math.cos(a),Math.sin(a)];
const dot=(x,y)=>x[0]*y[0]+x[1]*y[1];
const sub=(x,y)=>x.map((v,j)=>v-y[j]);
const rot=(x,a)=>[x[0]*Math.cos(a)-x[1]*Math.sin(a),x[0]*Math.sin(a)+x[1]*Math.cos(a)];
const cosine=(x,y)=>dot(x,y)/Math.hypot(...x)/Math.hypot(...y);
const filters=['none','body','aligned'];
function read(stream,seed,offset=0){
 const [w,b]=global.KnockPorts[seed].onset,m=new Memory(seed);
 let prev,prior,high=false,last=-Infinity;
 const events=[],candidates=[],plans={};
 for(let t=0;t<=stream.at(-1).t;t++){
   const p=stream[t];
   let pulse=false,edge;
   if(p&&prev){
     edge={body:sub(p.a,prev.a),aligned:sub(rot(p.a,p.h+offset),rot(prev.a,prev.h+offset))};
     const active=w*Math.hypot(...edge.body)+b>0;
     pulse=active&&!high&&t-last>=6;
     high=active;
   }
   const older=m.step(pulse)[1];
   if(pulse){
     if(older&&m.line.subarray(40,50).some(Boolean)&&prior){
       const v=p.x-prev.x;
       const q={t,v,cmd:-100*Math.sign(v),body:cosine(prior.body,edge.body),aligned:cosine(prior.aligned,edge.aligned),turn:p.h-prior.h};
       candidates.push(q);
       for(const filter of filters)if(!plans[filter]&&Math.abs(v)>=8&&(filter==='none'||q[filter]>=.5))plans[filter]=q;
     }
     events.push(t);prior={...edge,h:p.h};last=t;
   }
   if(p)prev=p;
 }
 return {events,candidates,plans};
}
function sample(opts,turn,distract,plan,delay,fixed){
 const packets=[],second=opts.taps[1];
 Pilot.prototype.step=function(packet){
   const t=packet.tick,th=packet.pose.th;
   function add(amount,angle){
     const u=vec(angle-th);
     packet.acc=packet.acc.map((v,k)=>v+amount*u[k]);
   }
   if(turn&&t>=second&&t<=second+2){
     const v=opts.strength*[1,-.25,.1][t-second];
     add(-v,opts.angle);add(v,opts.angle+turn);
   }
   if(distract!==null&&(t===145||t===150))add(t===145?-.075:.075,opts.angle+distract);
   packets.push({t,a:packet.acc,h:Math.round(th*180/Math.PI)*Math.PI/180,x:Math.round(packet.pose.pos[0]*1000)});
   const out=step.call(this,packet);
   if(fixed)out.wheels=this.wheels=fixed[t].wheels.slice();
   if(plan&&t>=plan.t+delay/20&&t<plan.t+delay/20+5)out.wheels=[plan.cmd,plan.cmd];
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=step;}
 assert(!rows.some(r=>r.fault||r.wall));
 const final=dot(rows[(second??150)+80].pos,vec(opts.angle+turn));
 return {rows,packets,final};
}
function stream(packets,p){
 const s=[];for(const x of packets)if(x.t%5===p)s[x.t]=x;return s;
}
function scene(opts,turn,distract,single){
 const base=sample(opts,turn,distract);
 const second=opts.taps[1];
 if(second)assert.deepEqual(base.packets.slice(0,second),single.packets.slice(0,second));
 const matched=second&&!turn&&distract===null?sample(opts,turn,distract,null,0,single.rows):null;
 const phases=[],arms={};
 for(let p=0;p<5;p++){
   const input=stream(base.packets,p);
   const r=read(input,opts.seed);
   const shift=read(input,opts.seed,Math.PI/2);
   assert.deepEqual(Object.keys(r.plans),Object.keys(shift.plans));
   r.candidates.forEach((q,i)=>assert(Math.abs(q.aligned-shift.candidates[i].aligned)<1e-10));
   if(matched){
     const deadline=second+(p-second%5+5)%5;
     const u=stream(matched.packets,p).slice(0,deadline+1),v=stream(single.packets,p).slice(0,deadline+1);
     r.same=JSON.stringify(u)===JSON.stringify(v);
     assert.equal(r.same,deadline-second>=3);
     r.relative=deadline-second;
     r.delta=Math.hypot(...sub(u[deadline].a,v[deadline].a));
   }
   for(const [k,q] of Object.entries(r.plans)){
     const key=q.t+'_'+q.cmd;
     if(arms[key])continue;
     arms[key]={};
     assert.deepEqual(read(input.slice(0,q.t+1),opts.seed).plans[k],q);
     for(const delay of [20,40,80]){
       const next=sample(opts,turn,distract,q,delay);
       assert.deepEqual(next.packets.slice(0,q.t+1),base.packets.slice(0,q.t+1));
       const start=q.t+delay/20;
       assert(next.rows.slice(start,start+5).every(row=>row.wheels.every(v=>v===q.cmd)));
       arms[key][delay]=next.final;
     }
   }
   phases.push(r);
 }
 return {record:{opts,turn,distract,final:base.final,phases,arms,packets:base.packets.slice(100,160)},base};
}
const data=[];
for(const fixture of require('./results/async_cue.json')){
 const opts=fixture[0].opts,cases={};
 for(const [name,d] of [['clean',null],['parallel',0],['orthogonal',Math.PI/2],['opposite',Math.PI]]){
   const single=scene(opts,0,d);
   cases[name+'Single']=single.record;
   for(const [gap,turn] of d===null?[[40,0],[45,0],[48,0],[45,Math.PI/2],[45,Math.PI]]:[[48,0]]){
     const r=scene({...opts,taps:[105,105+gap]},turn,d,single.base).record;
     cases[name+gap+'_'+Math.round(turn*180/Math.PI)]=r;
     if(d===null&&!turn)assert.equal(r.final,fixture.find(x=>x.opts.taps[1]===105+gap&&!x.noise).ordinary.final);
   }
 }
 data.push(cases);console.log(data.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
