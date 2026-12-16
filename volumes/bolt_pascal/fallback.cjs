'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const {cut}=require('./results/observable_exam.json');
const step=Pilot.prototype.step;
const {RollingBall}=require('./snapshot/docs/bolt/twin.js');
const move=RollingBall.prototype.step;
let at,dir,clock;
RollingBall.prototype.step=function(l,r){
 move.call(this,l,r);
 if(++clock===at){
   const dv=.035*.02*9.81*dir;
   this.velocity[0]+=dv;
   this.rim[0]+=dv;
 }
};
const budgets=[[0,0,0],[10,5,5],[20,5,15],[50,10,20],[60,10,30]];
function host(seed,phase,budget){
 const m=new Memory(seed),[w,b]=global.KnockPorts[seed].onset;
 const [transport,compute,motor]=budget;
 let prev,above=false,last=-Infinity,anchor=null;
 const events=[],cues=[],plans=[];
 function sample(t,acc,x){
   let pulse=false;
   const packet=t%5===phase;
   if(packet){
     const high=!!prev&&w*Math.hypot(acc[0]-prev.acc[0],acc[1]-prev.acc[1])+b>0;
     pulse=high&&!above&&t-last>=6;
     above=high;
     if(pulse){last=t;events.push(t);}
   }
   const older=m.step(pulse)[1];
   if(!packet)return;
   const capture=t*20,receive=capture+transport,ready=receive+compute,execute=ready+motor;
   const v=prev?x-prev.x:0;
   const info={capture,receive,ready,execute,v,x,acc};
   // Fixed latency pipeline. Plans can first affect wheels at execute.
   if(anchor&&t===anchor.tick+5){
     const sign=Math.sign(anchor.cmd);
     const retry=v*sign<0&&sign*acc[0]<=cut;
     plans.push({...info,slot:2,cmd:retry?50*sign:0});
   }
   if(pulse&&older&&m.line.subarray(40,50).some(Boolean)){
      cues.push(t);
      if(!anchor&&Math.abs(v)>=8){
        anchor={cmd:-100*Math.sign(v),tick:t};
        plans.push({...info,slot:1,cmd:anchor.cmd});
      }
   }
   prev={acc,x};
 }
 return {sample,events,cues,plans};
}
function ordinary(opts){clock=-1;
 const observers=Array.from({length:5},(_,p)=>host(opts.seed,p,budgets[0]));
 Pilot.prototype.step=function(packet){
   for(const h of observers)h.sample(packet.tick,packet.acc,Math.round(packet.pose.pos[0]*1000));
   return step.call(this,packet);
 };
 try{return {rows:run(opts).rows,observers};}finally{Pilot.prototype.step=step;}
}

const {ShelfController}=require('./snapshot/docs/bolt/twin.js');
const {orient}=require('./snapshot/docs/bolt/echo-pilot.js');
const quant=(x,n)=>Math.round(n*x)/n;
function sense(p){
 return {pos:p.pose.pos.map(v=>quant(v,1000)),th:quant(p.pose.th,180/Math.PI),acc:p.acc.slice(),time:p.tick*20};
}
const subtract=(a,b)=>a.map((v,i)=>v-b[i]);
function estimate(a,b){
 return {pos:b.pos,th:b.th,velocity:subtract(b.pos,a.pos).map(x=>10*x),yawRate:10*Math.atan2(Math.sin(b.th-a.th),Math.cos(b.th-a.th))};
}
function ask(shelf,pose,goal,end,rest){
 const th=pose.th+(end===1?0:Math.PI);
 const [l,r]=shelf.step({...pose,th},goal);
 const [x,y]=subtract(goal,pose.pos);
 const f=Math.max(0,(Math.cos(th)*x+Math.sin(th)*y)/Math.max(.001,Math.hypot(x,y)));
 const turn=(l-r)/2,drive=.65*(l+r)/2*f;
 return orient([drive+turn,drive-turn],end).map(v=>Math.round(v*(1-rest)));
}
function aligned({acc:[x,y],th}){
 return [Math.cos(th)*x-Math.sin(th)*y,Math.sin(th)*x+Math.cos(th)*y];
}

function reader([before,cue,now],delay,mode,shelf){
 const pose=estimate(cue,now);
 const vec=subtract(aligned(cue),aligned(before));
 const displacement=vec.map(v=>-.25*v/Math.hypot(...vec));
 const goal=pose.pos.map((v,i)=>v+displacement[i]);
 const end=displacement[0]*Math.cos(pose.th)+displacement[1]*Math.sin(pose.th)<0?-1:1;
 
 let pair;
 for(let j=0;j<=(mode==='one'?0:delay/20);j++){
   const dt=mode==='linear'?j*.02:0;
   pair=ask(shelf,{...pose,pos:pose.pos.map((v,i)=>v+dt*pose.velocity[i]),th:pose.th+dt*pose.yawRate},goal,end,0);
 }
 return pair;
}
const effort=rows=>rows.slice(150,230).reduce((s,r)=>s+(r.wheels[0]**2+r.wheels[1]**2)/2,0);

const previous=require('./results/settle.json').filter(r=>r.fresh&&r.cases.length);
function arbiter(native,request,transport){
 if(!request)return native;
 return transport==='sent'?request:transport==='silent'?[0,0]:native;
}
function trial(opts,transport,second,effortCopy,base){
 const h=host(opts.seed,0,budgets[2]),packets=[],commands=[];
 const shelf=new ShelfController();
 let choice;
 clock=-1;
 Pilot.prototype.step=function(packet){
   const out=step.call(this,packet),t=packet.tick;
   h.sample(t,packet.acc,Math.round(packet.pose.pos[0]*1000));
   if(t%5===0)packets.push(sense(packet));
   const p=h.plans.find(x=>t*20>=x.execute&&t*20<x.execute+100);
   if(p){
     const native=out.wheels;
     if(!choice&&p.slot===2){
       const received=packets.filter(x=>x.time<=p.capture).slice(-3);
       assert.equal(received.at(-1).time+40,t*20);
       choice=reader(received,40,'repeat',shelf);
     }
     const request=p.slot===1?[p.cmd,p.cmd]:second?choice:null;
     // Both copies are chosen by architecture. Neither sees a receipt.
     if(effortCopy==='request'&&request)this.wheels=request;
     out.wheels=arbiter(native,request,p.slot===1?transport:'sent');
     commands.push({t,native,request,applied:out.wheels});
   }
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=step;}
 assert.deepEqual(rows.slice(0,152),base.slice(0,152));
 assert.deepEqual(rows.filter(r=>r.pulse).map(r=>r.tick),opts.taps);
 assert(!rows.some(r=>r.wall||r.fault));
 assert.equal(commands.length,10);
 assert.equal(commands[0].t,152);
 assert.equal(commands[5].t,157);
 if(effortCopy==='native'&&transport==='fallback'&&!second)assert.deepEqual(rows,base);
 return {transport,second,effortCopy,commands,choice,final:rows[230].projection,energy:effort(rows),
  first:rows.findIndex((r,i)=>r.wheels.some((v,j)=>v!==base[i].wheels[j]))};
}
const fresh=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])
 for(const [i,angle] of [.045,-.245,.534,-.765,Math.PI-.071,Math.PI+.328,Math.PI-.598,Math.PI+.857].entries()){
   fresh.push({seed,floor,angle,world:216000+fresh.length,mode:'hungry',taps:[105,150],strength:.19+.03*(i%4),length:235});
 }
const data=[];
try{
 at=-1;dir=0;
 for(const opts of [...previous.map(r=>r.opts),...fresh]){
   const {rows,observers}=ordinary(opts);
   const record={opts,fresh:fresh.includes(opts),base:rows[230].projection,energy:effort(rows),trials:[]};
   if(observers[0].plans.length){
     for(const effortCopy of record.fresh?['request','native']:['request']){
       for(const transport of ['sent','silent','fallback']){
         const pair=[false,true].map(second=>trial(opts,transport,second,effortCopy,rows));
         assert.deepEqual(pair[0].commands.slice(0,5),pair[1].commands.slice(0,5));
         assert.deepEqual(pair[0].choice,pair[1].choice);
         record.trials.push(...pair);
         if(!record.fresh&&transport!=='fallback'){
           const ref=previous.find(r=>r.opts.world===opts.world).cases.find(q=>q.delay===40&&q.drop===(transport==='silent'));
           assert.equal(pair[1].final,ref.choices.repeat.final);
         }
       }
     }
   }
   data.push(record);
   if(data.length%8===0)console.log(data.length,data.filter(r=>r.trials.length).length);
 }
}finally{RollingBall.prototype.step=move;}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
