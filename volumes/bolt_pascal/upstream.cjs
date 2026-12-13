'use strict';
const {run}=require('./pilot.cjs');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
const assert=require('node:assert/strict'),fs=require('node:fs');
const original=Pilot.prototype.step;
function capture(opts,fixed){
 const packets=[];
 Pilot.prototype.step=function(packet){
   packets.push({acc:packet.acc,pose:packet.pose});
   const out=original.call(this,packet);
   if(fixed)this.wheels=out.wheels=fixed[packet.tick].wheels.slice();
   return out;
 };
 try{return {packets,rows:run(opts).rows};}finally{Pilot.prototype.step=original;}
}
function edges(acc,seed,step,phase,threshold){
 const [w,b]=global.KnockPorts[seed].onset;
 let above=false,last,prev=-Infinity;
 const out=[];
 for(let i=phase;i<acc.length;i+=step){
  const x=acc[i],score=last?Math.hypot(x[0]-last[0],x[1]-last[1]):0;
  const high=threshold?score>threshold:w*score+b>0;
  if(high&&!above&&i-prev>=6){out.push(i);prev=i;}
  above=high;last=x;
 }
 return out;
}
function memory(events,n,seed){
 const m=new Memory(seed),late=[];
 for(let t=0;t<n;t++){
   const pulse=events.includes(t);
   const older=m.step(pulse)[1];
   if(pulse&&older&&m.line.subarray(40,50).some(Boolean))late.push(t);
 }
 return late;
}
function score(acc,seed,p){
 const n=acc.length,deadline=n-1;
 const deliver=t=>t+(p-t%5+5)%5;
 const report={};
 for(const [key,threshold] of [['frozen',0],['weak',.04],['sensitive',.018]]){
   const onsets=edges(acc,seed,5,p,threshold);
   report[key]={onsets,late:memory(onsets,n,seed)};
 }
 const raw=edges(acc,seed,1,0,0);
 const onsets=[...new Set(raw.map(deliver))];
 assert(onsets.every(t=>t<=deadline));
 report.bit={onsets,late:memory(onsets,n,seed)};
 report.timed={onsets,late:memory(raw,n,seed).map(deliver),raw};
 return report;
}
function fixture(opts){
 const t=opts.taps[1],seed=opts.seed;
 const base=capture({...opts,taps:[105]});
 const hit=capture(opts,base.rows);
 assert.deepEqual(base.packets.slice(0,t),hit.packets.slice(0,t));
 assert.deepEqual(base.packets.map(x=>x.pose),hit.packets.map(x=>x.pose));
 assert.deepEqual(base.rows.map(x=>x.wheels),hit.rows.map(x=>x.wheels));
 const quiet=base.packets.map(x=>x.acc),knock=hit.packets.map(x=>x.acc);
 const diff=knock.map((x,i)=>x.map((v,j)=>v-quiet[i][j]));
 assert.deepEqual(diff.flatMap((x,i)=>Math.hypot(...x)>0?[i]:[]),[t,t+1,t+2]);
 const scale=(a,one)=>quiet.map((x,i)=>x.map((v,j)=>v+(one&&i!==t?0:a*diff[i][j])));
 const scenes={quiet,knock,weakTap:scale(.25,false),spike:scale(.19/.24,true)};
 const phases=[];
 for(let p=0;p<5;p++){
   const d=t+(p-t%5+5)%5;
   const inputs=Object.fromEntries(Object.entries(scenes).map(([k,x])=>[k,x.slice(0,d+1)]));
   const host=x=>x.filter((_,i)=>i%5===p);
   const same=JSON.stringify(host(inputs.quiet))===JSON.stringify(host(inputs.knock));
   assert.equal(same,d>=t+3);
   const rec={p,d,same,delta:Math.hypot(...diff[d]),signals:{}};
   for(const [k,x] of Object.entries(inputs))rec.signals[k]=score(x,seed,p);
   phases.push(rec);
 }
 return {opts,quiet,knock,phases};
}
if(require.main===module){
 const a=[];
 for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const gap of [45,49])for(let i=0;i<4;i++){
   a.push(fixture({seed,floor,taps:[105,105+gap],mode:'hungry',strength:.24,length:110+gap,world:102000+seed*100+gap+i,angle:.21+i*1.45}));
 }
 fs.writeFileSync(process.argv[2],JSON.stringify(a),{flag:'wx'});
}
module.exports={fixture,score};
