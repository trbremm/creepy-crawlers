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
function trial(opts,phase,budget,policy,drop,base){
 clock=-1; let held; const h=host(opts.seed,phase,budget),edits=[];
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
     if(policy==='held'&&p.slot===2){
       if(!held)held=out.wheels.slice();
       this.wheels=out.wheels=held.slice();
       Object.assign(edits.at(-1),{sent:held,cmd:held,wrong:null});
     }else {this.wheels=[cmd,cmd];out.wheels=[sent,sent];}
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
 const prefix=rows.slice(0,start+5).map(x=>[x.wheels,x.acc,x.pos,x.th]);
 const wheels=rows.slice(start+5,start+10).map(x=>x.wheels);
 return {prefix,wheels,plans:h.plans,edits,final:rows[t+80].projection,stop,takeover:rows[stop].wheels,
    first:rows.findIndex((r,i)=>r.wheels.some((v,j)=>v!==base[i].wheels[j]))};
}

const records=[];
const old=require('./results/dispatch.json').filter(r=>r.phases[0].results.length);
try{
 for(const [t,d] of [[0,0],[154,-1],[154,1],[157,-1],[157,1]]){
  at=t;dir=d;
  for(const r of old){
    const {opts}=r;
    const {rows,observers}=ordinary(opts);
    const ordinaryEndpoint=rows[opts.taps[1]+80].projection;
    assert.equal(observers[0].plans[0].capture,3000);
    for(const i of [0,2,4])for(const drop of [false,true]){
      const budget=budgets[i],z={};
      let prefix;
      for(const k of ['one','held','zero','retry']){
        const q=trial(opts,0,budget,k,drop,rows);
        const prior=r.phases[0].results[i][drop?'dropped':'delivered'];
        if(!d&&k!=='held')assert.equal(q.final,prior[k].final);
        if(!prefix)prefix=q.prefix;
        assert.deepEqual(prefix,q.prefix);
        delete q.prefix;
        z[k]=q;
      }
      for(const q of Object.values(z))assert.deepEqual(q.plans,z.one.plans);
      assert.deepEqual(z.one.wheels[0],z.held.wheels[0]);
      for(const w of z.held.wheels)assert.deepEqual(w,z.one.wheels[0]);
      if(!z.retry.plans[1].cmd)assert.equal(z.retry.final,z.zero.final);
      records.push({world:opts.world,t,d,delay:budget.reduce((x,y)=>x+y),drop,ordinary:ordinaryEndpoint,...z});
    }
  }
  console.log(t,d,records.length);
 }
}finally{RollingBall.prototype.step=move;}
fs.writeFileSync(process.argv[2],JSON.stringify(records),{flag:'wx'});

