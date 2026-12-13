'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const {cut}=require('./results/observable_exam.json');
const step=Pilot.prototype.step;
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
function ordinary(opts){
 const observers=Array.from({length:5},(_,p)=>host(opts.seed,p,budgets[0]));
 Pilot.prototype.step=function(packet){
   for(const h of observers)h.sample(packet.tick,packet.acc,Math.round(packet.pose.pos[0]*1000));
   return step.call(this,packet);
 };
 try{return {rows:run(opts).rows,observers};}finally{Pilot.prototype.step=step;}
}
function trial(opts,phase,budget,policy,drop,base){
 const h=host(opts.seed,phase,budget),edits=[];
 Pilot.prototype.step=function(packet){
   const out=step.call(this,packet);
   h.sample(packet.tick,packet.acc,Math.round(packet.pose.pos[0]*1000));
   const ms=packet.tick*20;
   const p=h.plans.find(x=>ms>=x.execute&&ms<x.execute+100);
   if(p&&(p.slot===1||policy!=='one')){
     const cmd=policy==='mask'||(p.slot===2&&policy==='zero')?0:p.cmd;
     const sent=drop&&p.slot===1?0:cmd;
     edits.push({tick:packet.tick,slot:p.slot,cmd,sent,native:out.wheels,
        wrong:sent*packet.pose.velocity[0]>0});
     this.wheels=[cmd,cmd];out.wheels=[sent,sent];
   }
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=step;}
 const t=opts.taps[1],start=edits[0].tick,stop=edits.at(-1).tick+1;
 assert.deepEqual(rows.slice(0,start),base.slice(0,start));
 assert.equal(edits.length,policy==='one'?5:10);
 assert.equal(stop-start,edits.length);
 assert.equal(start*20,h.plans[0].execute);
 assert.equal(h.plans[1].execute,h.plans[0].execute+100);
 assert.deepEqual(rows.filter(r=>r.pulse).map(r=>r.tick),opts.taps);
 assert(!rows.some(r=>r.wall||r.fault));
 return {plans:h.plans,edits,final:rows[t+80].projection,stop,takeover:rows[stop].wheels,
    first:rows.findIndex((r,i)=>r.wheels.some((v,j)=>v!==base[i].wheels[j]))};
}
const records=[];
for(const {opts,aligned} of require('./results/clock.json')){
 const {rows,observers}=ordinary(opts);
 const rec={opts,aligned,ordinary:rows[opts.taps[1]+80].projection,phases:[]};
 for(const [phase,h] of observers.entries()){
   const q={phase,events:h.events,cues:h.cues,first:h.plans[0],results:[]};
   if(h.plans.length)for(const budget of budgets){
     const mask=trial(opts,phase,budget,'mask',false,rows);
     const arms={};
     for(const drop of [false,true]){
       const z={};
       for(const policy of ['one','zero','retry'])z[policy]=trial(opts,phase,budget,policy,drop,rows);
       assert.deepEqual(z.zero.plans,z.retry.plans);
       assert.deepEqual(z.one.edits,z.retry.edits.slice(0,5));
       arms[drop?'dropped':'delivered']=z;
     }
     q.results.push({budget,mask,...arms});
   }
   rec.phases.push(q);
 }
 records.push(rec);
 if(records.length%12===0)console.log(records.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(records),{flag:'wx'});
