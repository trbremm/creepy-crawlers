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
     const admit=this.first<-.10||q<-.10;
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

const sync=process.argv[3]==='sync';
const modes=['normal','rawZero','okZero','rawMatch','okMatch','rawBrake','okBrake'];
function play(opts,scenario,mode){
 const seen=[],goals=[],packets=[],tape=[],locks=[];
 const {kind,gap}=scenario,at=105+gap;
 let release=-1,held,goalWait=false,candidate,plan,dispatch,cap;
 const raw=mode.startsWith('raw'),matched=mode.endsWith('Match')||mode.endsWith('Brake');
 function issue(t){
   if(mode==='normal'||!candidate||matched&&!candidate.ok)return;
   plan={request:t,start:Math.max(t+1,release),cmd:mode.endsWith('Brake')?-100*Math.sign(candidate.progress):0};
 }
 Pilot.prototype.step=function(packet){
   const t=packet.tick;
   if(cap){packets.push(cap);cap=null;}
   if(t%5===0)cap={t,p:packet.pose.pos.map(v=>Math.round(v*1000)),h:Math.round(packet.pose.th*180/Math.PI)};
   const wave=kind.includes('False')?[1,.25,.10]:[1,-.25,.1];
   const add=.221*(([1,-.25,.1][t-105]||0)+(kind==='single'?0:wave[t-at]||0));
   if(add){
     const theta=opts.angle-packet.pose.th;
     packet.acc=[packet.acc[0]+add*Math.cos(theta),packet.acc[1]+add*Math.sin(theta)];
   }
   Object.assign(this,{eager:false,seen,missing:kind.includes('missing')&&[at+1,at+2].includes(t)});
   const old=this.goal;
   const out=changed.call(this,packet);
   if(out.goal&&out.goal!==old){goals.push({t,motor:out.motor});goalWait=true;}
   if(!out.goal)goalWait=false;
   if(t>=release){
     if(plan&&t===plan.start){
       held=[plan.cmd,plan.cmd];release=t+5;dispatch=t;
       locks.push({t,held,override:true});
     }else if(goalWait&&(!sync||!candidate||t>=candidate.t+8)){
       held=out.wheels;release=t+5;goalWait=false;
       locks.push({t,held,override:false});
     }
   }
   if(this.rawAt===t&&t-this.accepted<=49){
     const a=packets.at(-2),b=packets.at(-1),th=b.h*Math.PI/180;
     const progress=(b.p[0]-a.p[0])*Math.cos(th)+(b.p[1]-a.p[1])*Math.sin(th);
     candidate={t,a,b,progress,ok:Math.abs(progress)>=8,free:release};
     if(raw)issue(t);
   }
   if(candidate&&t===candidate.t+2){
     const q=seen.at(-1);
     candidate.status=q.admit?'approve':q.first===null&&q.second===null?'unknown':'veto';
     if(!raw&&q.admit)issue(t);
   }
   if(t<release)out.wheels=held;
   else if(sync&&goalWait&&candidate&&t<candidate.t+8)out.wheels=[0,0];
   const theta=opts.angle;
   tape.push({t,w:out.wheels,v:packet.pose.velocity[0]*Math.cos(theta)+packet.pose.velocity[1]*Math.sin(theta)});
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=stock;}
 assert(!rows.some(r=>r.wall||r.fault));
 for(const [i,l] of locks.entries()){
    if(i)assert(l.t>=locks[i-1].t+5);
    assert(rows.slice(l.t,l.t+5).every(r=>r.wheels.join()===l.held.join()));
 }
 if(plan)assert.equal(dispatch,plan.start);
 assert.deepEqual(seen.map(p=>p.t),kind==='single'?[105]:[105,at]);
 const tr=tape.slice(at,at+15).map(q=>({...q,x:rows[q.t].projection}));
 return {tr,goals,seen,locks,candidate,plan,final:rows[at+80].projection};
}
const data=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.422,Math.PI+.642].entries()){
 const opts={seed,floor,angle,world:354200+4*seed+i,mode:'hungry',taps:[],length:244};
 for(const [gap,kind] of [[9,'true'],[12,'true'],[45,'true'],[48,'true'],[49,'true'],[50,'true'],[45,'False'],[49,'False'],[45,'missingTrue'],[45,'missingFalse'],[45,'single']]){
   const scenario={gap,kind},arms={};
   for(const mode of modes){
     const n=arms.normal;
     if(n&&(!n.candidate||mode.startsWith('ok')&&n.candidate.status!=='approve'||!n.candidate.ok&&!mode.endsWith('Zero')))continue;
     if(n&&mode.endsWith('Match'))continue;
     arms[mode]=play(opts,scenario,mode);
     const q=arms[mode];
     if(n){
       assert.equal(q.candidate.ok,n.candidate.ok);
       if(q.plan)assert.deepEqual(q.tr.slice(0,q.plan.start-q.candidate.t),n.tr.slice(0,q.plan.start-q.candidate.t));
     }
   }
   data.push({opts,scenario,arms});
 }
 console.log(data.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});

