'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {RollingBall}=require('./snapshot/docs/bolt/twin.js');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const {rng}=require('./snapshot/docs/bolt/tapear.js');
const move=RollingBall.prototype.step,step=Pilot.prototype.step;
let trace,jitter,source,body,upto;
Pilot.prototype.step=function(p){
 const tick=p.tick;
 if(jitter)p.acc=p.acc.map((x,i)=>x+jitter[tick][i]);
 const out=step.call(this,p);
 const proposed=out.wheels.slice();
 if(source&&tick>=161&&tick<upto)out.wheels=this.wheels=source[tick].wheels.slice();
 trace.push({tick,acc:p.acc,pose:p.pose,...body,goal:out.goal,motor:out.motor,rest:out.rest,proposed,out});
 return out;
};
const {sim}=require('./half.cjs');
function cross(r,q){
 const opts=r.opts;
 assert.equal(opts.taps[1],151);
 const rand=rng(opts.world+50000);
 jitter=r.name?.startsWith('noise')?Array.from({length:opts.length},()=>[0,1].map(()=>rand.uniform(-.0015,.0015)*(r.name==='noise+'?1:-1))):null;
 let time;
 RollingBall.prototype.step=function(l,h){
   move.call(this,l,h);
   time++;
   if(time>156-q.width&&time<=156){this.velocity[0]+=q.dv;this.rim[0]+=q.dv;}
   body={rim:this.rim.slice(),motors:this.motors.slice(),applied:[l,h]};
 };
 function trial(force,stream=null,n=80){
   source=stream;upto=161+n;trace=[];time=-1;
   const result=sim(opts,q.fault,force);
   const rows=trace.map(({out,...x})=>({...x,wheels:out.wheels}));
   for(let i=1;i<rows.length;i++)assert.deepEqual(rows[i].applied,rows[i-1].wheels);
   return {rows,final:result.final*1000};
 }
 const a=trial(0),b=trial(50);
 assert.equal(a.final,q.zero*1000);assert.equal(b.final,q.half*1000);
 assert.deepEqual(a.rows.slice(0,156),b.rows.slice(0,156));
 assert.deepEqual(a.rows[156].pose,b.rows[156].pose);
 const c=trial(0,b.rows),d=trial(50,a.rows);
 for(const [x,before,after] of [[c,a,b],[d,b,a]]){
   assert.deepEqual(x.rows.slice(0,161),before.rows.slice(0,161));
   assert.deepEqual(x.rows[161].pose,before.rows[161].pose);
   assert.deepEqual(x.rows.slice(161).map(r=>r.wheels),after.rows.slice(161).map(r=>r.wheels));
 }
 const diff={};
 for(const k of ['wheels','motors','rim','pose','acc','goal','motor','rest','proposed']){
   const i=a.rows.findIndex((x,i)=>JSON.stringify(x[k])!==JSON.stringify(b.rows[i][k]));
   diff[k]=i<0?null:i;
 }
 const Y=[[a.final,c.final],[d.final,b.final]];
 const summary={name:r.name??'original',fault:q.fault,read:q.read,p:q.p,delta:q.delta,Y,
    actual:b.final-a.final,stateUnderZero:d.final-a.final,stateUnderHalf:b.final-c.final,
    steerFromZero:c.final-a.final,steerFromHalf:b.final-d.final,diff};
 const select=x=>x.rows.slice(146,232);
 return {summary,rows:[a,c,d,b].map(select)};
}
const cases=[];
try{
 const old=require('./results/either.json').rows,more=require('./results/perturb.json').rows;
 for(const r of [...old,...more].filter(r=>r.opts.world===142132)){
   for(const q of r.cases.filter(q=>q.dir===1&&((q.fault==='lost'&&q.width===1)||(q.fault==='drop'&&q.width===5)))){
     const rec=cross(r,q);cases.push(rec);
     const s=rec.summary;
     if(!r.name)console.log(s);
     else console.log(s.name,s.fault,s.actual,s.stateUnderZero,s.stateUnderHalf,s.diff.proposed);
   }
 }
}finally{RollingBall.prototype.step=move;Pilot.prototype.step=step;}
fs.writeFileSync(process.argv[2],JSON.stringify(cases),{flag:'wx'});
