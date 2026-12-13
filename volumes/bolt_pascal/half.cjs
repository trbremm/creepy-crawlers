'use strict';
const {run}=require('./pilot.cjs');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const step=Pilot.prototype.step;
function detector(seed,period,phase){
 const [w,b]=global.KnockPorts[seed].onset;
 const history=new Memory(seed);
 let last,high=false,prev=-Infinity;
 const events=[];
 return {events,sense(t,acc){
  let pulse=false;
  if(t%period===phase){
    const active=!!last&&w*Math.hypot(acc[0]-last[0],acc[1]-last[1])+b>0;
    pulse=active&&!high&&t-prev>=6;
    if(pulse){events.push(t);prev=t;}
    high=active;last=acc;
  }
  const older=history.step(pulse)[1];
  return !!(pulse&&older&&history.line.subarray(40,50).some(Boolean));
 }};
}
// Blind selector receives only signed motion, previous request eligibility and a fixed retry magnitude.
const retry=(v,pending,force)=>pending?-Math.sign(v)*force:0;
const explicit=(v,pending,force,status)=>status==='rejected'?retry(v,pending,force):0;
function sim(opts,fault,force,mode='blind'){
 const sensors=Array.from({length:5},(_,i)=>detector(opts.seed,5,i));
 const cues=sensors.map(()=>[]),hist=[],slots=[];
 let start=-Infinity,pending=false,command=0,sent=0,status='none';
 Pilot.prototype.step=function(packet){
  const out=step.call(this,packet),t=packet.tick;
  const on=sensors.map((d,i)=>{const q=d.sense(t,packet.acc);if(q)cues[i].push(t);return q;});
  if(mode==='aligned'?on[0]:out.pulse&&this.brain.memory.late)start=t;
  hist.push(Math.round(packet.pose.pos[0]*1000));
  const age=t-start;
  if(age<10){
    if(age%5===0){
      const v=hist.at(-1)-hist.at(-6);
      if(age===0)pending=Math.abs(v)>=8;
      command=age===0?retry(v,pending,100):mode==='explicit'?explicit(v,pending,force,status):retry(v,pending,force);
      sent=age===0&&['drop','reject'].includes(fault)?0:command;
      const incoming=status;
      status=!command?'none':age===0&&fault==='reject'?'rejected':age===0&&['lost','drop'].includes(fault)?'missing':'received';
      slots.push({v,command,sent,incoming,wrong:0,wrongForce:0,effort:0,rest:0});
    }
    this.wheels=[command,command];out.wheels=[sent,sent];
    const q=slots.at(-1);
    const x=packet.pose.velocity[0];
    if(sent*x>0){q.wrong++;q.wrongForce+=Math.abs(sent);}
    q.effort+=sent**2;
    if(sent&&Math.abs(x)<=.015)q.rest++;
  }
  return out;
 };
 let rows;
 try{rows=run(opts,'direct').rows;}finally{Pilot.prototype.step=step;}
 const t=opts.taps[1];
 assert.deepEqual(rows.filter(r=>r.pulse).map(r=>r.tick),opts.taps);
 assert.equal(start,t);
 assert(!rows.some(r=>r.fault||r.wall));
 assert.equal(slots.length,2);
 for(let i=0;i<10;i++)assert(rows[t+i].wheels.every(x=>x===slots[Math.floor(i/5)].sent));
 return {slots,final:rows[t+80].projection,travel:rows.slice(t+1,t+11).reduce((z,r,i)=>z+Math.abs(r.pos[0]-rows[t+i].pos[0])*1000,0),
  cues,events:sensors.map(d=>d.events)};
}
function compare(opts,fresh){
 const cases={};
 for(const fault of ['drop','lost']){
  const byForce={};
  for(const f of [0,50,100]){
    byForce[f]=sim(opts,fault,f,'blind');
    if(!byForce[f].slots[0].command)return {opts,fresh,ineligible:byForce[f]};
    const q=byForce[f];
    assert.equal(q.slots[1].incoming,'missing');
    assert.deepEqual(q.cues[0],[opts.taps[1]]);
  }
  cases[fault]=byForce;
 }
 return {opts,fresh,...cases};
}
if(require.main===module){
 const rows=[];
 for(const r of require('./results/expire.json')){
  rows.push(compare({...r.opts,taps:[105,150],length:235,push:false},false));
 }
 for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const gap of [40,45])for(let i=0;i<4;i++){
   rows.push(compare({seed,floor,taps:[105,105+gap],length:235,mode:'hungry',strength:.24,
    world:99100+seed*100+gap+i,angle:[.15,-.72,Math.PI-.44,Math.PI+.27][i]},true));
 }
 fs.writeFileSync(process.argv[2],JSON.stringify(rows),{flag:'wx'});
}
module.exports={sim};
