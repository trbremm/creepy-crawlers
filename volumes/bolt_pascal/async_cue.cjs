'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const {cut}=require('./results/observable_exam.json');
const step=Pilot.prototype.step;
function makeHost(seed,phase){
 const [w,b]=global.KnockPorts[seed].onset,m=new Memory(seed);
 let prev,last=-Infinity,high=false;
 const events=[],cues=[],plans=[];
 function sample(t,acc,x){
   let pulse=false;
   const packet=t%5===phase;
   if(packet){
     const peak=!!prev&&w*Math.hypot(acc[0]-prev.acc[0],acc[1]-prev.acc[1])+b>0;
     pulse=peak&&!high&&t-last>=6;
     if(pulse){last=t;events.push(t);}
     high=peak;
   }
   const older=m.step(pulse)[1];
   if(!packet)return;
   if(pulse&&older&&m.line.subarray(40,50).some(Boolean)){
      const v=x-prev.x;
      cues.push({t,v});
      if(!plans.length&&t-prev.t===5&&Math.abs(v)>=8)plans.push({t,v,cmd:-100*Math.sign(v)});
   }
   prev={acc,x,t};
 }
 return {sample,events,cues,plans};
}

const delays=[20,40,80];
function execute(opts,noise,phase,delay,benchmark){
 const hosts=Array.from({length:5},(_,i)=>makeHost(opts.seed,i));
 const positions=[],actions=[];
 let plan=null;
 Pilot.prototype.step=function(packet){
   const t=packet.tick;
   if(noise&&t===150)packet.acc[0]+=.075;
   if(noise===2&&t===145)packet.acc[0]-=.075;
   const out=step.call(this,packet);
   positions.push(Math.round(1000*packet.pose.pos[0]));
   for(const h of hosts)h.sample(t,packet.acc,positions[t]);
   if(benchmark){
     // Separate diagnostic only; the true time never enters a host decision.
     if(t===opts.taps[1]){
       const v=positions[t]-positions[t-5];
       if(Math.abs(v)>=8)plan={t,v,cmd:-100*Math.sign(v)};
     }
   }else if(phase!==null)plan=hosts[phase].plans[0]??null;
   if(plan&&t>=plan.t+delay/20&&t<plan.t+delay/20+5){
     out.wheels=[plan.cmd,plan.cmd];
     actions.push({t,wrong:plan.cmd*packet.pose.velocity[0]>0});
   }
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=step;}
 assert(!rows.some(r=>r.fault||r.wall));
 const t=opts.taps[1]??150;
 const v=positions[t]-positions[t-5];
 const ideal=opts.taps.length===2&&Math.abs(v)>=8?{t,v,cmd:-100*Math.sign(v)}:null;
 return {rows,plan,ideal,hosts:hosts.map(h=>({events:h.events,cues:h.cues,plan:h.plans[0]??null})),
  score:{final:rows[t+80].projection,events:rows.filter(r=>r.pulse).map(r=>r.tick),actions}};
}
function trial(opts,noise){
 const base=execute(opts,noise,null,0,false);
 const arms={};
 const gather=(plan,phase,benchmark)=>{
   if(!plan)return null;
   const key=plan.t+'_'+plan.cmd;
   if(!arms[key]){
    arms[key]={};
    for(const delay of delays){
      const x=execute(opts,noise,phase,delay,benchmark);
      assert.deepEqual(x.plan,plan);
      assert.deepEqual(x.rows.slice(0,plan.t+delay/20),base.rows.slice(0,plan.t+delay/20));
      assert.equal(x.score.actions.length,5);
      arms[key][delay]=x.score;
    }
   }
   return key;
 };
 const hosts=base.hosts.map((h,p)=>({...h,phase:p,key:gather(h.plan,p,false)}));
 return {opts,noise,ordinary:base.score,hosts,ideal:base.ideal,reference:gather(base.ideal,null,true),arms};
}
const data=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.223,-.715,Math.PI+.394,Math.PI-.851].entries()){
 const fixture={seed,floor,angle,world:254700+i,mode:'hungry',strength:.235,length:240};
 const trials=[];
 for(const noise of [0,1,2])trials.push(trial({...fixture,taps:[105]},noise));
 for(let gap=40;gap<=49;gap++)for(const noise of [0,2])trials.push(trial({...fixture,taps:[105,105+gap]},noise));
 data.push(trials);
 console.log('fixture',data.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
