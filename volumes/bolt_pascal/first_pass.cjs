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

const sync=true;

function play(opts,scenario,mode,phase){
 const samples=[];
 const native=mode==="stock";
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
   if(t%5===phase)cap={t,p:packet.pose.pos.map(v=>Math.round(v*1000)),h:Math.round(packet.pose.th*180/Math.PI)};
   const wave=kind==='positive'?[1,.25,.10]:kind.startsWith('late')?[1,0,-.25,.1]:kind==='bi'?[1,-.25]:[1,-.25,.1];
   const add=.221*(([1,-.25,.1][t-105]||0)+(kind==='single'?0:wave[t-at]||0));
   if(add){
     const theta=opts.angle-packet.pose.th;
     packet.acc=[packet.acc[0]+add*Math.cos(theta),packet.acc[1]+add*Math.sin(theta)];
   }
   Object.assign(this,{eager:false,seen,missing:(kind.endsWith('Drop1')&&t===at+1)||(kind.endsWith('Drop2')&&t===at+2)});
   if(t>=at-10&&t<at)samples.push({t,p:packet.pose.pos.map(v=>Math.round(v*1000)),h:Math.round(packet.pose.th*180/Math.PI)});
   if(native)return stock.call(this,packet);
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
   if(candidate&&t===candidate.t+1&&this.first<-.10&&mode.startsWith('fast'))issue(t);
   if(candidate&&t===candidate.t+2){
     const q=seen.at(-1);
     candidate.status=q.admit?'approve':q.first===null&&q.second===null?'unknown':'veto';
     if(!raw&&q.admit&&!plan)issue(t);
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
 if(native)return {final:rows[at+80].projection,events:rows.filter(r=>r.pulse).map(r=>r.tick)};
 for(const [i,l] of locks.entries()){
    if(i)assert(l.t>=locks[i-1].t+5);
    assert(rows.slice(l.t,l.t+5).every(r=>r.wheels.join()===l.held.join()));
 }
 if(plan)assert.equal(dispatch,plan.start);
 assert.deepEqual(seen.map(p=>p.t),kind==='single'?[105]:[105,at]);
 const tr=tape.slice(at,at+15).map(q=>({...q,x:rows[q.t].projection}));
 return {samples,tr,goals,seen,locks,candidate,plan,final:rows[at+80].projection};
}

const modes=['raw','fast','ok'];
function odometry(q,p){
 const [a,b]=q.samples.filter(x=>x.t%5===p);
 const th=b.h*Math.PI/180;
 const v=(b.p[0]-a.p[0])*Math.cos(th)+(b.p[1]-a.p[1])*Math.sin(th);
 return {age:q.candidate.t-b.t,v,cmd:Math.abs(v)>=8?-100*Math.sign(v):0};
}
function scene(opts,scenario,phase){
 const normal=play(opts,scenario,'normal',phase),base=play(opts,scenario,'stock',phase);
 const results={opts,scenario,phase,normal,base,paths:{},phases:[]};
 if(!normal.candidate)return results;
 for(let p=0;p<5;p++){
   const o=odometry(normal,p),c=normal.candidate;
   const q=normal.seen[1];
   const dispatch={};
   if(o.cmd)for(const mode of modes){
     if(mode!=='raw'&&!q.admit)continue;
     const dt=mode==='raw'?1:mode==='fast'&&q.first<-.1?2:3;
     const time=Math.max(c.t+dt,c.free);
     for(const a of ['Brake','Match']){
       const key=time+'_'+(a==='Brake'?o.cmd:0);
       dispatch[mode+a]=key;
       if(results.paths[key])continue;
       const r=play(opts,scenario,mode+a,p);
       assert.equal(r.plan.start,time);
       assert.equal(r.plan.cmd,a==='Brake'?o.cmd:0);
       assert.deepEqual(r.tr.slice(0,time-c.t),normal.tr.slice(0,time-c.t));
       assert.deepEqual(r.samples,normal.samples);
       assert.equal(r.seen[1].first,normal.seen[1].first);
       if(time>=c.t+2)assert.deepEqual(r.seen,normal.seen);
       delete r.samples;
       results.paths[key]=r;
     }
   }
   results.phases.push({...o,dispatch});
 }
 return results;
}
let state=387502;
const rand=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296);
const data=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(let i=0;i<5;i++){
 const angle=(i%2?Math.PI:0)+(rand()-.5)*1.8,phase=Math.floor(rand()*5);
 const opts={seed,floor,angle,world:368100+data.length,mode:'hungry',taps:[],length:244};
 const gap=[45,48,49][Math.floor(rand()*3)];
 for(const kind of ['true','late','trueDrop1','trueDrop2','lateDrop1','lateDrop2','positive','bi','short','expired','single']){
   data.push(scene(opts,{kind,gap:kind==='short'?9:kind==='expired'?50:gap},phase));
 }
 console.log(data.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});

