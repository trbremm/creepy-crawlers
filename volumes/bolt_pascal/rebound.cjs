'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const file=require.resolve('./snapshot/docs/bolt/echo-pilot.js');
const {Pilot}=require(file),stock=Pilot.prototype.step;
const src=fs.readFileSync(file,'utf8');
const left=src.indexOf('const pulse ='),right=src.indexOf('this.before = this.last;');
assert(left>0&&right>left);
const patch=`
 const raw=!this.disconnect&&high&&!this.above&&tick-(this.rawAt??-Infinity)>=6;
 this.above=high;
 let pulse=false;
 if(this.pending){
   const {dir,base,edge}=this.pending;
   this.ratio=dot(sub(aligned,base),edge)/dot(edge,edge);
   pulse=!this.checkTail||this.ratio<-.10;
   if(pulse)this.direction=dir;
   this.pending=null;
 }
 if(raw){
   const start=this.before||this.last;
   const a=sub(this.last,start), b=sub(aligned,start);
   const v=norm(a)>norm(b)?a:b;
   const dir=v.map(x=>x/norm(v)),gap=tick-this.rawAt;
   if(gap>=40&&gap<=49)this.pending={dir,base:this.last,edge:sub(aligned,this.last)};
   else {pulse=true;this.direction=dir;}
   this.rawAt=tick;
 }
 if(pulse){this.age=0;this.goal=null;}
`;
const box={exports:{}};
new Function('module','require',src.slice(0,left)+patch+src.slice(right))(box,require('node:module').createRequire(file));
const changed=box.exports.Pilot.prototype.step;
const waves={true:[1,-.25,.1],spike:[1],late:[1,0,-.25,.1],positive:[1,.25,.1],biphasic:[1,-.25],single:[]};
function play({opts,amp,records},kind,arm,hold){
 const trace=[],events=[],wheel=[],choices=[];
 const old=records[kind==='single'?'single':'true'];
 const plan=old.phases[0].plans.immediate;
 if(plan)assert.equal(plan.t,150);
 let brake=0,n=0;
 Pilot.prototype.step=function(packet){
   const t=packet.tick,add=amp*(waves[kind][t-150]||0);
   if(add){
     const theta=opts.angle-packet.pose.th;
     packet.acc=[packet.acc[0]+add*Math.cos(theta),packet.acc[1]+add*Math.sin(theta)];
   }
   if(t>=100&&t<=150){
     const p=old.packets[t-100];
     assert.deepEqual(packet.acc,p.a);
     assert.equal(Math.round(packet.pose.pos[0]*1000),p.x);
   }
   this.checkTail=arm==='check';
   const out=(arm==='stock'?stock:changed).call(this,packet);
   if(out.pulse)events.push(t);
   if(hold&&plan&&t===plan.t+1&&out.pulse)brake=plan.cmd;
   if(brake&&t>=plan.t+2&&t<plan.t+7){out.wheels=[brake,brake];n++;}
   const {pulse,recent,older,prior,motor,flee,score,wheels}=out;
   if(t>=148&&t<=160)trace.push({t,a:packet.acc,u:this.last,score,high:this.above,pulse,ratio:this.ratio,recent,older,prior,motor,flee,wheels});
   choices.push([pulse,recent,older,prior,motor,flee]);
   wheel.push(wheels);
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=stock;}
 assert(!rows.some(r=>r.wall||r.fault));
 assert.equal(n,brake?5:0);
 const final=rows[230].projection;
 if(arm==='stock'&&records[kind])assert.equal(final,records[kind].final);
 return {events,trace,final,brake,wheel,choices};
}
const data=[];
for(const fixture of require('./results/impostor.json')){
 const {opts,amp}=fixture,results={};
 for(const k of Object.keys(waves)){
   const r=results[k]={};
   for(const a of ['stock','delay','check']){
     r[a]=play(fixture,k,a,false);
     if(a!=='stock'){
       const h=play(fixture,k,a,true);
       r[a+'Hold']={brake:h.brake,final:h.final,events:h.events};
       if(!h.brake)assert.equal(h.final,r[a].final);
     }
   }
   for(const field of ['wheel','choices']){
     const first=r.check[field].findIndex((v,i)=>JSON.stringify(v)!==JSON.stringify(r.delay[field][i]));
     r['first_'+field]=first;
     if(k==='single')assert.deepEqual(r.stock[field],r.check[field]);
   }
 }
 for(const field of ['wheel','choices'])assert.deepEqual(results.true.stock[field],results.spike.stock[field]);
 for(const r of Object.values(results))for(const a of ['stock','delay','check']){
   delete r[a].wheel;delete r[a].choices;
 }
 data.push({opts,amp,results});
 if(data.length%12===0)console.log(data.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
