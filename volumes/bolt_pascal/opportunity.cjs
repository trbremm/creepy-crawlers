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
function makeHost(seed,missing){
 const [w,b]=global.KnockPorts[seed].onset,m=new Memory(seed);
 let prev,last=-Infinity,high=false;
 const events=[],cues=[],plans=[];
 function sample(t,acc,x){
   let pulse=false;
   const packet=t%5===0&&t!==missing;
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
function execute(opts,delay,override,missing=-1){
 const host=makeHost(opts.seed,missing);
 const packets=[],actions=[];
 clock=-1;
 Pilot.prototype.step=function(packet){
   const out=step.call(this,packet),t=packet.tick;
   const x=Math.round(1000*packet.pose.pos[0]);
   host.sample(t,packet.acc,x);
   if(t%5===0)packets.push({t,x,acc:packet.acc});
   const plan=host.plans[0];
   if(plan&&t>=plan.t+delay/20&&t<plan.t+delay/20+5){
     actions.push({t,cmd:plan.cmd,wrong:plan.cmd*packet.pose.velocity[0]>0,native:out.wheels});
     // Independent local pilot accounts only for its own requests.
     if(override)out.wheels=[plan.cmd,plan.cmd];
   }
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=step;}
 assert(!rows.some(r=>r.fault||r.wall));
 return {rows,packets,score:{final:rows[230].projection,events:rows.filter(r=>r.pulse).map(r=>r.tick),
  travel:rows.slice(151,231).reduce((s,r,i)=>s+Math.hypot(...r.pos.map((v,k)=>v-rows[i+150].pos[k])),0),
  effort:rows.slice(150,230).reduce((s,r)=>s+(r.wheels[0]**2+r.wheels[1]**2)/2,0),actions}};
}
function replay(opts,packets,missing){
 const h=makeHost(opts.seed,missing);
 for(let t=0;t<opts.length;t++){
   const p=packets[t/5];
   h.sample(t,p?.acc,p?.x);
 }
 return {events:h.events,cues:h.cues,plan:h.plans[0]??null};
}
const data=[];
try{
 at=154;
 for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.094,-.416,.829,Math.PI-.112,Math.PI+.479,Math.PI-.903].entries())
 for(const strength of [.125,.135,.235]){
   const opts={seed,floor,angle,world:241600+i,mode:'hungry',taps:[105,150],strength,length:235};
   const row={opts,cases:[]};
   for(dir of [0,-1,1]){
     const base=execute(opts,40,false);
     const rec={dir,ordinary:base.score,packets:base.packets,variants:[],arms:{}};
     for(const missing of [-1,105,150,155]){
       const h=replay(opts,base.packets,missing);
       const key=JSON.stringify(h.plan);
       rec.variants.push({missing,...h,key});
       if(!h.plan||rec.arms[key])continue;
       const arms=rec.arms[key]={};
       for(const delay of [20,40,80]){
         const trial=execute(opts,delay,true,missing);
         assert.deepEqual(trial.rows.slice(0,h.plan.t+delay/20),base.rows.slice(0,h.plan.t+delay/20));
         assert.equal(trial.score.actions.length,5);
         assert.equal(trial.score.actions[0].cmd,h.plan.cmd);
         arms[delay]=trial.score;
       }
     }
     row.cases.push(rec);
   }
   data.push(row);
   if(data.length%18===0)console.log(data.length);
 }
}finally{RollingBall.prototype.step=move;}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});

