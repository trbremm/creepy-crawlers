'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {RollingBall}=require('./snapshot/docs/bolt/twin.js');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const move=RollingBall.prototype.step,step=Pilot.prototype.step;
const {cut}=require('./results/observable_exam.json');
let trace;
Pilot.prototype.step=function(p){
 trace.push({a:p.acc,x:Math.round(1000*p.pose.pos[0])});
 return step.call(this,p);
};
const {sim}=require('./half.cjs');
function decide(cmd,initial,current,acc){
 const p=-Math.sign(cmd)*current,delta=p-Math.abs(initial),read=acc*Math.sign(cmd);
 return {p,delta,read,actions:{never:false,always:true,acc:read<=cut,progress:p>=6,change:p>=6&&delta>=-2,either:read<=cut||(p>=6&&delta>=-2)}};
}
function trial(opts,width,dir,fault,cmd){
 const t=opts.taps[1],dv=.035*.02*9.81*dir;
 let tick;
 RollingBall.prototype.step=function(l,h){
   move.call(this,l,h);
   tick++;
   if(tick>t+5-width&&tick<=t+5){
     this.velocity[0]+=dv;
     this.rim[0]+=dv;
   }
 };
 function execute(force){
   trace=[];tick=-1;
   const q=sim(opts,fault,force);
   assert.equal(q.slots[0].command,cmd);
   return {q,prior:trace.slice(0,t+6)};
 }
 const a=execute(0);
 const sockets=a.q.slots,initial=sockets[0].v,current=sockets[1].v;
 const choice=decide(cmd,initial,current,a.prior.at(-1).a[0]);
 const b=execute(50);
 assert.deepEqual(a.prior,b.prior);
 assert.equal(a.q.slots[1].v,b.q.slots[1].v);
 return {fault,width,dir,cmd,dv,initial,current,...choice,zero:a.q.final,half:b.q.final,
    ...b.q.slots[1],packets:a.prior.slice(-11),travel:[a.q.travel,b.q.travel]};
}
const rows=[];
try{
 for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(let i=0;i<6;i++){
  const n=rows.length,opts={seed,floor,taps:[105,145+((7*n+2)%10)],length:240,mode:'hungry',
    strength:.195+.025*(n%5),world:142100+n,angle:Math.PI*2*((n*.61803398875+.741)%1)};
  RollingBall.prototype.step=move;trace=[];
  const cmd=sim(opts,'drop',0).slots[0].command;
  const cases=[];
  if(cmd)for(const [width,dir] of [[0,0],[1,-1],[1,1],[5,-1],[5,1]])for(const fault of ['drop','lost'])
    cases.push(trial(opts,width,dir,fault,cmd));
  rows.push({opts,cmd,cases});
  if((n+1)%20===0)console.log(n+1,rows.filter(r=>r.cmd).length);
 }
}finally{RollingBall.prototype.step=move;Pilot.prototype.step=step;}
fs.writeFileSync(process.argv[2],JSON.stringify({cut,rows}),{flag:'wx'});

