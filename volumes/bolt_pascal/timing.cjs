'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {RollingBall}=require('./snapshot/docs/bolt/twin.js');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const move=RollingBall.prototype.step,step=Pilot.prototype.step;
const {cut}=require('./results/observable_exam.json');
let trace;
Pilot.prototype.step=function(p){
 trace.push({a:p.acc,x:Math.round(1000*p.pose.pos[0]),raw:p.pose.pos[0]});
 return step.call(this,p);
};
const {sim}=require('./half.cjs');
function decide(cmd,initial,current,acc){
 const p=-Math.sign(cmd)*current,delta=p-Math.abs(initial),read=acc*Math.sign(cmd);
 return {p,delta,read,actions:{never:false,always:true,acc:read<=cut,relaxed:read<=.050,
    guarded:read<=cut||(read<=.050&&p>=8&&delta>=-2)}};
}
function trial(opts,width,dir,end,fault,cmd){
 const t=opts.taps[1],dv=.035*.02*9.81*dir;
 let tick;
 RollingBall.prototype.step=function(l,h){
   move.call(this,l,h);
   tick++;
   if(tick>t+end-width&&tick<=t+end){
     this.velocity[0]+=dv;
     this.rim[0]+=dv;
   }
 };
 function execute(force){
   trace=[];tick=-1;
   const q=sim(opts,fault,force);
   assert.equal(q.slots[0].command,cmd);
   return {q,prior:trace.slice(0,t+6),take:trace[t+10].raw};
 }
 const a=execute(0);
 const sockets=a.q.slots,initial=sockets[0].v,current=sockets[1].v;
 const choice=decide(cmd,initial,current,a.prior.at(-1).a[0]);
 const b=execute(50);
 assert.deepEqual(a.prior,b.prior);
 assert.equal(a.q.slots[1].v,b.q.slots[1].v);
 return {fault,width,dir,end,cmd,dv,initial,current,...choice,zero:a.q.final,half:b.q.final,
    take:[a.take,b.take],slot:b.q.slots[1],packets:a.prior.slice(-11)};
}
const dev=require('./results/matched.json').rows.flatMap(r=>r.cases);
const readings=q=>[q.packets[9].a[0]*Math.sign(q.cmd),q.read,(q.packets[9].a[0]*Math.sign(q.cmd)+q.read)/2];
const cuts=[0,1,2].map(i=>{
 const a=dev.map(q=>readings(q)[i]).sort((x,y)=>x-y);
 return i===1?cut:(a[143]+a[144])/2;
});
cuts.forEach((v,i)=>assert.equal(dev.filter(q=>readings(q)[i]<=v).length,144));
const rows=[];
try{
 for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const angle of [.529,Math.PI+.296])for(let i=0;i<3;i++){
  const n=rows.length,opts={seed,floor,taps:[105,seed===1?149:152],length:240,mode:'hungry',
    strength:seed===1?.235:.255,world:168300+n,angle};
  RollingBall.prototype.step=move;trace=[];
  const cmd=sim(opts,'drop',0).slots[0].command;
  const cases=[];
  const pushes=[[0,0,0]];
  for(const width of [1,3])for(const dir of [-1,1])for(const end of [4,5])pushes.push([width,dir,end]);
  if(cmd)for(const [width,dir,end] of pushes)for(const fault of ['drop','lost'])
    cases.push(trial(opts,width,dir,end,fault,cmd));
  for(const q of cases){q.decisions=readings(q).map((v,i)=>v<=cuts[i]);} rows.push({opts,cmd,cases});
  if((n+1)%6===0)console.log(n+1,rows.filter(r=>r.cmd).length);
 }
}finally{RollingBall.prototype.step=move;Pilot.prototype.step=step;}
fs.writeFileSync(process.argv[2],JSON.stringify({cuts,rows}),{flag:'wx'});

