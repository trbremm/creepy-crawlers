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
const {run}=require("./pilot.cjs");const {sim}=require('./half.cjs');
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
 assert.equal(a.q.slots[1].v,b.q.slots[1].v); assert.equal(b.q.slots[1].sent,50*Math.sign(cmd));
 return {fault,width,dir,end,cmd,dv,initial,current,...choice,zero:a.q.final,half:b.q.final,
    take:[a.take,b.take],slot:b.q.slots[1],packets:a.prior.slice(-11)};
}

const records=[];
const earlier=require('./results/arrival.json').rows;
function ordinary(opts,end,dir){
 let tick=-1;
 const t=opts.taps[1];
 RollingBall.prototype.step=function(l,h){
   move.call(this,l,h);tick++;
   if(end&&tick===t+end){const dv=.035*.02*9.81*dir;this.velocity[0]+=dv;this.rim[0]+=dv;}
 };
 trace=[];
 const rows=run(opts,'direct').rows;
 assert.deepEqual(rows.filter(r=>r.pulse).map(r=>r.tick),opts.taps);
 return {prior:trace.slice(0,t+1),final:rows[t+80].projection};
}
try{
 for(const aligned of [false,true])for(const old of earlier){
   const opts=aligned?{...old.opts,taps:[105,150]}:old.opts;
   const first=ordinary(opts,0,0);
   const u=first.prior.at(-1).x-first.prior.at(-6).x;
   const cmd=Math.abs(u)>=8?-100*Math.sign(u):0;
   if(!aligned)assert.equal(cmd,old.cmd);
   const cases=[];
   if(cmd){
    for(const [end,dir] of [[0,0],...[1,2,3,4,5].flatMap(t=>[[t,-1],[t,1]])]){
      const fallback=ordinary(opts,end,dir);
      assert.deepEqual(first.prior,fallback.prior);
      for(const fault of ['drop','lost']){
        const q=aligned?trial(opts,Number(!!end),dir,end,fault,cmd):old.cases.find(x=>x.end===end&&x.dir===dir&&x.fault===fault);
        assert.deepEqual(first.prior.slice(-6),q.packets.slice(0,6));
        cases.push({end,dir,fault,post:q.packets.slice(6),half:q.half,zero:q.zero,fallback:fallback.final,wrong:q.slot.wrong});
      }
    }
   }
   records.push({opts,aligned,prior:first.prior,cases,cmd});
   if(records.length%12===0)console.log(records.length);
 }
}finally{RollingBall.prototype.step=move;Pilot.prototype.step=step;}
fs.writeFileSync(process.argv[2],JSON.stringify(records),{flag:'wx'});
