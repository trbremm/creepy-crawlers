'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const file=require.resolve('./snapshot/docs/bolt/echo-pilot.js');
const {Pilot}=require(file),stock=Pilot.prototype.step;
const src=fs.readFileSync(file,'utf8');
const left=src.indexOf('const pulse ='),right=src.indexOf('this.before = this.last;');
assert(left>0&&right>left);
const patch=`
 const raw=!this.disconnect&&high&&!this.above&&tick-(this.rawAt??-Infinity)>=6;
 this.above=high;
 let pulse=false;
 if(this.pending){
   const {dir,base,edge,early}=this.pending;
   const q=this.missing?null:dot(sub(aligned,base),edge)/dot(edge,edge);
   if(tick===this.rawAt+1)this.first=q;
   else{
     const hit=this.first<-.10||q<-.10, missing=this.first===null||q===null;
     const admit=this.policy==="complete"?hit&&!missing:hit||(this.policy==="fallback"&&missing);
     this.seen.push({t:this.rawAt,first:this.first,second:q,admit,early});
     if(admit){
       this.expected=Number(this.rawAt-this.accepted<=49);
       if(!early){pulse=true;this.direction=dir;}
       this.accepted=this.rawAt;
     }else if(early&&this.cancel){
       this.brain.memory.line.fill(0);
       this.brain.queue.fill(0);
     }
     this.pending=null;
   }
 }
 if(raw){
   const start=this.before||this.last;
   const a=sub(this.last,start), b=sub(aligned,start);
   const v=norm(a)>norm(b)?a:b;
   const dir=v.map(x=>x/norm(v)),early=this.eager&&this.rawAt===undefined;
   this.pending={dir,base:this.last,edge:sub(aligned,this.last),early};
   if(early){pulse=true;this.direction=dir;this.expected=0;}
   this.rawAt=tick;
 }
 if(pulse){this.age=0;this.goal=null;}
`;
const box={exports:{}};
new Function('module','require',src.slice(0,left)+patch+src.slice(right))(box,require('node:module').createRequire(file));
const changed=box.exports.Pilot.prototype.step;


const waves={true:[1,-.25,.1],positive:[1,.25,.1],late:[1,0,-.25,.1],latePositive:[1,0,.25,.1]};
function play(opts,scenario,mode){
 const {kind,gap,mask,layer,phase}=scenario,at=105+gap;
 const seen=[],locks=[],arrivals=[],wheels=[],packets=[],events=[];
 let oldPacket,cap,held,goalWait=false,release=-1,candidate,plan,previous;
 Pilot.prototype.step=function(actual){
   const t=actual.tick;
   const add=.221*(([1,-.25,.1][t-105]||0)+(waves[kind][t-at]||0));
   if(add){
     const theta=opts.angle-actual.pose.th;
     actual.acc=[actual.acc[0]+add*Math.cos(theta),actual.acc[1]+add*Math.sin(theta)];
   }
   // Only the simulated transport knows which slots are lost.
   const drop=mask.includes(t-at);
   const arrived=drop&&layer==='local'?null:actual;
   const voter=drop?null:arrived.acc;
   const packet=arrived||{...oldPacket,tick:t};
   if(arrived)oldPacket=arrived;
   if(t>=at-1&&t<=at+3)arrivals.push({t,received:!!arrived,voter,a:packet.acc,p:packet.pose});
   if(cap){packets.push(cap);cap=null;}
   if(arrived&&t%5===phase)cap={t,p:packet.pose.pos.map(v=>Math.round(v*1000)),h:Math.round(packet.pose.th*180/Math.PI)};
   Object.assign(this,{eager:false,seen,missing:voter===null,policy:mode});
   const old=this.goal;
   const native=mode==='stock'||mode==='held';
   const out=(native?stock:changed).call(this,packet);
   if(out.pulse)events.push({t,prior:out.prior});
   if(!native&&this.rawAt===t&&t-this.accepted<=49){
     const a=packets.at(-2),b=packets.at(-1),th=b.h*Math.PI/180;
     const v=(b.p[0]-a.p[0])*Math.cos(th)+(b.p[1]-a.p[1])*Math.sin(th);
     candidate={t,a,b,v};
   }
   if(native&&out.pulse){
     if(t-previous<=49)candidate={t};
     previous=t;
   }
   if(mode!=='stock'){
     if(out.goal&&out.goal!==old)goalWait=true;
     if(!out.goal)goalWait=false;
     if(!native&&candidate&&t===candidate.t+2&&out.pulse&&Math.abs(candidate.v)>=8){
       plan={t:Math.max(release,t+1),cmd:-100*Math.sign(candidate.v)};
     }
     if(t>=release){
       if(plan&&t===plan.t){
         held=[plan.cmd,plan.cmd];release=t+5;locks.push({t,held,brake:true});
       }else if(goalWait&&(!candidate||t>=candidate.t+8)){
         held=out.wheels;release=t+5;locks.push({t,held});goalWait=false;
       }
     }
     if(t<release)out.wheels=held;
     else if(goalWait)out.wheels=[0,0];
   }
   wheels.push(out.wheels);
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=stock;}
 assert(!rows.some(r=>r.wall||r.fault));
 for(const l of locks)assert(wheels.slice(l.t,l.t+5).every(v=>v.join()===l.held.join()));
 if(plan)assert.equal(plan.t,at+3);
 return {arrivals,seen,events,candidate,plan,locks,wheels,final:rows[at+80].projection};
}
const data=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.486,Math.PI-.672].entries()){
 const opts={seed,floor,angle,world:389000+data.length,mode:'hungry',taps:[],length:244};
 const gap=i===0?45:49,phase=(seed*2+i)%5;
 for(const kind of Object.keys(waves))for(const layer of ['voter','local'])for(const mask of [[],[1],[2],[1,2]]){
   if(layer==='local'&&!mask.length)continue;
   const scenario={kind,layer,mask,gap,phase},arms={};
   for(const k of ['stock','held','complete','available','fallback']){
     const q=arms[k]=play(opts,scenario,k);
     if(!['stock','held'].includes(k))assert.deepEqual(q.seen.map(p=>p.t),[105,105+gap]);
   }
   for(const q of Object.values(arms)){
     q.change={};
     for(const [k,b] of Object.entries(arms))q.change[k]=q.wheels.findIndex((v,i)=>v.join()!==b.wheels[i].join());
   }
   for(const q of Object.values(arms))delete q.wheels;
   data.push({opts,scenario,arms});
 }
 console.log(data.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
