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
     const admit=this.accepted===undefined?hit:this.testBranch;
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


const waves={true:[1,-.25,.1],positive:[1,.25,.1],late:[1,0,-.25,.1],latePositive:[1,0,.25,.1],bi:[1,-.25],single:[]};
function play(opts,scenario,testBranch,strength=100){
 const mode="branch",sensors=[],motion=[];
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
   const drop=false;
   const arrived=drop&&layer==='local'?null:actual;
   const voter=drop?null:arrived.acc;
   const packet=arrived||{...oldPacket,tick:t};
   if(arrived)oldPacket=arrived;
   if(t>=at-1&&t<=at+3)arrivals.push({t,received:!!arrived,voter,a:packet.acc,p:packet.pose});
   if(cap){packets.push(cap);cap=null;}
   if(arrived&&t%5===phase)cap={t,p:packet.pose.pos.map(v=>Math.round(v*1000)),h:Math.round(packet.pose.th*180/Math.PI)};
   Object.assign(this,{eager:false,seen,missing:false,testBranch});
   if(t===106||(t>=at-1&&t<=at+3))sensors.push({t,a:actual.acc,h:actual.pose.th});
   if(t>=at&&t<=at+9)motion.push({t,v:packet.pose.velocity[0]*Math.cos(opts.angle)+packet.pose.velocity[1]*Math.sin(opts.angle),body:packet.pose.velocity[0]*Math.cos(packet.pose.th)+packet.pose.velocity[1]*Math.sin(packet.pose.th)});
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
     if(!native&&candidate&&t===candidate.t+2&&out.pulse&&strength!==null&&Math.abs(candidate.v)>=8){
       plan={t:Math.max(release,t+1),cmd:strength?-strength*Math.sign(candidate.v):0};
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
 if(plan)assert(plan.t>=at+3);
 return {sensors,motion,seen,events,candidate,plan,locks,wheels,final:rows[at+80].projection};
}

// Feed only arrived records with capture sequence, acceleration and simultaneous heading.
function read(sensors,at,scenario){
 const packets=new Map(sensors.map(x=>[x.t,x]));
 const align=({a,h})=>[Math.cos(h)*a[0]-Math.sin(h)*a[1],Math.sin(h)*a[0]+Math.cos(h)*a[1]];
 const base=align(packets.get(at-1));
 const delta=x=>align(x).map((a,i)=>a-base[i]);
 const edge=delta(packets.get(at));
 const dot=x=>x[0]*edge[0]+x[1]*edge[1];
 const timeout=[],unordered=[],tagged=[],slot=[],records=[];
 const enqueue=(time,p)=>{
   assert(p.t<=time);
   if(time>at+2){records.push({time,seq:p.t,late:true});return;}
   const q=dot(delta(p))/dot(edge);
   records.push({time,seq:p.t,q});
   unordered.push(q);
   if(time===p.t)timeout.push(q);
   const i=p.t-at;
   if(i===1||i===2){tagged.push(q);slot[i-1]=q;}
 };
 for(const [dt,seq] of scenario)enqueue(at+dt,packets.get(seq===0?106:at+seq));
 const hit=arr=>arr.some(q=>q<-.1);
 const modes={timeout:hit(timeout),unordered:hit(unordered),buffer:hit(slot),tagged:hit(tagged)};
 assert.equal(modes.buffer,modes.tagged);
 return {records,modes};
}
const schedules={
 clean:[[1,1],[2,2]],lateFirst:[[2,1],[2,2]],reverse:[[2,2],[2,1]],duplicate:[[1,1],[2,1],[2,2]],
 stale:[[1,0],[1,1],[2,2]],lateSecond:[[1,1],[3,2]],lostFirst:[[2,2]],lostBoth:[],staleOnly:[[1,0]]
};
module.exports={play,read};
if(require.main===module){
const data=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.515,Math.PI-.604].entries()){
 const opts={seed,floor,angle,world:405300+data.length,mode:'hungry',taps:[],length:244};
 const phase=(seed*2+i)%5;
 for(const [kind,gap] of [...Object.keys(waves).map(k=>[k,i?49:45]),['true',9],['true',50]]){
   const scenario={kind,gap,phase},at=105+gap;
   const yes=play(opts,scenario,true),no=play(opts,scenario,false);
   const change=yes.wheels.findIndex((v,i)=>v.join()!==no.wheels[i].join());
   const tests={};
   if(kind!=='single'){
     assert.equal(yes.seen[1].t,at);
     assert.deepEqual(yes.sensors.filter(s=>s.t<=at+2),no.sensors.filter(s=>s.t<=at+2));
     assert(change===-1||change>=at+2);
     for(const [label,s] of Object.entries(schedules))tests[label]=read(yes.sensors,at,s);
   }else assert.equal(change,-1);
   delete yes.wheels;delete no.wheels;
   data.push({opts,scenario,tests,yes,no,change});
 }
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
}
