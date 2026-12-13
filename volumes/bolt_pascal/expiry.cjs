'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
const file=require.resolve('./snapshot/docs/bolt/echo-pilot.js');
const {Pilot}=require(file),stock=Pilot.prototype.step;
const src=fs.readFileSync(file,'utf8');
const left=src.indexOf('const pulse ='),right=src.indexOf('this.before = this.last;');
assert(left>0&&right>left);
const patch=`
 const raw=!this.disconnect&&high&&!this.above&&tick-(this.rawAt??-Infinity)>=6;
 this.above=high;
 let pulse=false;
 if(this.pending&&tick===this.rawAt+this.delay){
   this.direction=this.pending;
   pulse=this.accept;
   if(pulse&&this.restore)this.brain.previous=this.saved;
   this.pending=null;
 }
 if(raw){
   const start=this.before||this.last;
   const a=sub(this.last,start), b=sub(aligned,start);
   const v=norm(a)>norm(b)?a:b;
   const dir=v.map(x=>x/norm(v)),gap=tick-this.rawAt;
   if(gap>=40&&gap<=49){
     this.pending=dir;
     const m=new Memory(this.seedId);
     m.line.set(this.brain.memory.line);
     this.saved=this.brain.previous||m.step(true)[1];
   } else {pulse=true;this.direction=dir;}
   this.rawAt=tick;
 }
 if(pulse){this.age=0;this.goal=null;}
`;
const box={exports:{}};
new Function('module','require','Memory',src.slice(0,left)+patch+src.slice(right))(box,require('node:module').createRequire(file),Memory);
const changed=box.exports.Pilot.prototype.step;
const norm=x=>Math.hypot(...x),sub=(a,b)=>a.map((v,i)=>v-b[i]);
function play(opts,wave,at,delay,accept=true,restore=false,hold=false,coast=false){
 const trace=[],events=[],host=new Memory(opts.seed);
 let prev,above=false,last=-Infinity,cmd=0,dispatch,n=0,plan,prior;
 Pilot.prototype.step=function(packet){
   const t=packet.tick,add=wave[t-at]||0;
   if(add){
     const theta=opts.angle-packet.pose.th;
     packet.acc=[packet.acc[0]+add*Math.cos(theta),packet.acc[1]+add*Math.sin(theta)];
   }
   let pulse=false;
   const x=Math.round(packet.pose.pos[0]*1000),a=packet.acc;
   if(t%5===0&&prev){
     const high=this.onset[0]*norm(sub(a,prev.a))+this.onset[1]>0;
     pulse=high&&!above&&t-last>=6;
     if(pulse)last=t;
     above=high;
   }
   const older=host.step(pulse)[1];
   if(pulse&&older&&host.line.subarray(40,50).some(Boolean)&&Math.abs(x-prev.x)>=8)plan={t,cmd:-100*Math.sign(x-prev.x)};
   if(t%5===0)prev={a,x};
   Object.assign(this,{delay,accept,restore,seedId:opts.seed});
   const out=(delay?changed:stock).call(this,packet);
   if(out.pulse){events.push(t);prior=out.prior;}
   if(hold&&plan&&t===plan.t+delay&&out.pulse){dispatch=t+1;cmd=plan.cmd;}
   if(coast&&this.rawAt===t-delay&&this.saved){dispatch=t+1;cmd=0;}
   if(t>=dispatch&&t<dispatch+5){out.wheels=[cmd,cmd];n++;}
   if(t>=at-1&&t<=at+2)trace.push({a,u:this.last,saved:this.saved,pulse:out.pulse,older:out.older,prior:out.prior,w:out.wheels});
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=stock;}
 assert(!rows.some(r=>r.wall||r.fault));
 assert.equal(n,dispatch?5:0);
 if(plan)assert.equal(plan.t,at);
 const final=rows[at+80].projection;
 const motor=rows.find(r=>r.tick>=at&&r.motor);
 return {events,prior,trace,final,plan,dispatch,motor:motor&&[motor.tick,motor.motor]};
}
function evidence(trace){
 const [pre,peak,...tail]=trace;
 const u=sub(peak.u,pre.u),a=sub(peak.a,pre.a);
 return tail.map(p=>({signed:sub(p.u,pre.u).reduce((s,v,i)=>s+v*u[i],0)/norm(u)**2,body:norm(sub(p.a,pre.a))/norm(a)}));
}
module.exports={play};
if(require.main===module){
const data=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.393,-.758,Math.PI-.361,Math.PI+.712].entries()){
 const opts={seed,floor,angle,world:294100+4*seed+i,mode:'hungry',strength:.235,taps:[105],length:240};
 const amp=[.154,.208,.184,.236][i],r=[.19,.28,.22,.33][i],b=[.07,.15,.13,.06][i];
 for(const gap of [45,48,49]){
   const at=105+gap;
   const waves={true:[amp,-r*amp,b*amp],late:[amp,0,-r*amp,b*amp],spike:[amp],positive:[amp,r*amp,b*amp],bi:[amp,-r*amp],single:[]};
   for(const [kind,wave] of Object.entries(waves)){
     const stock=play(opts,wave,at,0);
     if(kind==='single'){
       const check=play(opts,wave,at,2,false);
       assert.equal(stock.final,check.final);
       assert.deepEqual(stock.events,[105]);
       data.push({opts,gap,kind,wave,stock,check});continue;
     }
     const delay=play(opts,wave,at,2),skip=play(opts,wave,at,2,false);
     assert.deepEqual(stock.events,[105,at]);
     assert.deepEqual(delay.events,[105,at+2]);
     assert.deepEqual(skip.events,[105]);
     const saved=delay.prior===stock.prior?delay:play(opts,wave,at,2,true,true);
     assert.equal(saved.prior,stock.prior);
     for(const p of [skip,saved])assert.deepEqual(p.trace.map(q=>q.a),delay.trace.map(q=>q.a));
     const ev=evidence(delay.trace);
     const one=ev[0].signed<-.1?play(opts,wave,at,1):skip;
     if(one!==skip)assert.deepEqual(one.trace.slice(0,3).map(p=>p.a),delay.trace.slice(0,3).map(p=>p.a));
     const held=delay.plan?play(opts,wave,at,2,true,false,true):delay;
     if(delay.plan)assert.equal(held.dispatch,at+3);
     data.push({opts,gap,kind,wave,ev,stock,delay,saved,skip,one,held});
   }
 }
 console.log(data.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
}
