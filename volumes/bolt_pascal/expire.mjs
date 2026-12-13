import {fits,makeSchooledReflex,save} from './local_port.mjs';
import {run} from './pilot.cjs';
import {Pilot} from './snapshot/docs/bolt/echo-pilot.js';
import twin from './snapshot/docs/bolt/twin.js'; const {RollingBall}=twin;
import assert from 'node:assert/strict';
const step=Pilot.prototype.step,move=RollingBall.prototype.step;
export function sim(opts,arm,fault){
 let local=fits.map(({part})=>makeSchooledReflex(part));
 const seen=[],hist=[],stops=[],stale=[];
 let tick=-1;let pending=false,last=null,request=0,sent=0,start=-100,clamp=false,slot;
 RollingBall.prototype.step=function(l,r){
   tick++;
   if(!clamp){
     move.call(this,l,r);
     if(opts.push&&tick>285&&tick<=300){
       const shove=.018*Math.sign(Math.cos(opts.angle));
       this.velocity[0]+=shove;
       this.rim[0]+=shove;
     }
     return;
   }
   this.velocity=[0,0];this.rim=[0,0];this.motors=[0,0];this.yawRate=0;
 };
 Pilot.prototype.step=function(packet){
   const out=step.call(this,packet),t=packet.tick;
   hist.push(Math.round(packet.pose.pos[0]*1000));
   const cue=!!(out.pulse&&this.brain.memory.late);
   if(cue){assert.equal(t%5,0);start=t;stops.push({t,slots:[]});}
   const age=t-start,open=age<10;
   if(t%5===0){
     const v=hist.at(-1)-(hist.at(-6)??hist[0]);
     const ack=last?.ack??false;
     const status=last?.status??'none';
     if(t<=155)seen.push({t,x:hist.at(-1),v,cue,status,prev:last?.request??0});
     if(age===10&&arm==='expire')local=fits.map(({part})=>makeSchooledReflex(part));
     const slower=!!last&&Math.abs(v)<Math.abs(last.v);
     const relief=slower?-Math.sign(last.request):0;
     let act,charge;
     if(arm==='local'||arm==='expire'){
       const votes=local.map(f=>f(cue?-v:0,relief,ack));
       for(const vote of votes)assert.deepEqual(vote,votes[0]);
       act=votes[0].action;charge=votes[0].charge;
     }else{
       if(cue)pending=Math.abs(v)>=8;
       else if(ack||!open||arm==='single'||(arm==='explicit'&&status!=='rejected'))pending=false;
       act=pending?-Math.sign(v):0;
     }
     request=open&&v*act<0?100*act:0;
     const first=stops.length===1&&cue;
     sent=first&&['drop','reject'].includes(fault)?0:request;
     const receipt=!!sent&&!(first&&fault==='lost');
     slot={t,v,act,charge,ack,slower,relief,request,sent,receipt,wrong:0,rest:0};
     if(open)stops.at(-1).slots.push(slot);
     else if(act)stale.push(slot);
     last={ack:receipt,v,request,status:!request?'none':receipt?'received':first&&fault==='reject'?'rejected':'missing'};
     assert(!sent||open&&sent*v<0);
   }
   clamp=fault==='clamp'&&open&&stops.length===1&&!!stops[0].slots[0].sent;
   if(open){
     // Pilot tracks its own request. Only delivered wheels enter the plant.
     this.wheels=[request,request];out.wheels=[sent,sent];
     const x=packet.pose.velocity[0];
     if(t%5===0)slot.truth=x;
     slot.wrong+=Number(sent*x>0);
     slot.rest+=Number(!!sent&&Math.abs(x)<=.015);
   }
   return out;
 };
 let rows;
 try{rows=run(opts,'direct').rows;}finally{Pilot.prototype.step=step;RollingBall.prototype.step=move;}
 assert.deepEqual(rows.filter(r=>r.pulse).map(r=>r.tick),opts.taps);
 assert.deepEqual(stops.map(s=>s.t),[150,300]);
 assert(!rows.some(r=>r.wall||r.fault));
 for(const s of stops){
   const t=s.t;
   assert.equal(s.slots.length,2);
   s.final=rows[t+80].projection;s.delta=rows[t+80].projection-rows[t].projection;
   s.travel=rows.slice(t+1,t+11).reduce((z,r,i)=>z+Math.abs(r.pos[0]-rows[t+i].pos[0])*1000,0);
   for(const [i,q] of s.slots.entries())assert(rows.slice(q.t,q.t+5).every(r=>r.wheels.every(w=>w===q.sent)));
   s.takeover=rows[t+10].wheels;
 }
 return {seen,stops,stale};
}

if(process.argv[2]==='exam'){
 const records=[];
 for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const angle of [-.32,Math.PI+.51,-.61,Math.PI+.19]){
  const fresh=angle===-.61||angle===Math.PI+.19;
  const opts={seed,floor,angle,taps:[105,150,255,300],world:(fresh?97800:96700)+seed*10+Number(angle>0),strength:.24,length:385,mode:'hungry',push:true};
  const r={opts,fresh};
  for(const fault of ['reject','drop','lost']){
    const row={};
    for(const arm of ['local','expire','explicit','latch'])row[arm]=sim(opts,arm,fault);
    r[fault]=row;
  }
  records.push(r);
 }
 save(process.argv[3],records);
}
