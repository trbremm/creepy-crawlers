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
   const {dir,base,edge,early}=this.pending;
   const q=this.missing?null:dot(sub(aligned,base),edge)/dot(edge,edge);
   if(tick===this.rawAt+1)this.first=q;
   else{
     const admit=this.first<-.10||q<-.10;
     this.seen.push({t:this.rawAt,first:this.first,second:q,admit,early});
     if(admit){
       this.expected=Number(this.rawAt-this.accepted<=49);
       if(!early){pulse=true;this.direction=dir;}
       this.accepted=this.rawAt;
     }else if(early&&this.cancel){
       this.brain.memory.line.fill(0);
       this.brain.queue.fill(0);
     }
     this.pending=null;
   }
 }
 if(raw){
   const start=this.before||this.last;
   const a=sub(this.last,start), b=sub(aligned,start);
   const v=norm(a)>norm(b)?a:b;
   const dir=v.map(x=>x/norm(v)),early=this.eager&&this.rawAt===undefined;
   this.pending={dir,base:this.last,edge:sub(aligned,this.last),early};
   if(early){pulse=true;this.direction=dir;this.expected=0;}
   this.rawAt=tick;
 }
 if(pulse){this.age=0;this.goal=null;}
`;
const box={exports:{}};
new Function('module','require',src.slice(0,left)+patch+src.slice(right))(box,require('node:module').createRequire(file));
const changed=box.exports.Pilot.prototype.step;
function play(opts,scenario,arm){
 const seen=[],goals=[],events=[],wheel=[];
 const eager=['eager','cancel'].includes(arm),native=['stock','held'].includes(arm);
 let locked=-1,held,conflicts=0;
 Pilot.prototype.step=function(packet){
   const t=packet.tick;
   if(!t&&eager){
     const m=this.brain.memory,step=m.step;
     m.step=pulse=>{
       const out=step.call(m,pulse);
       if(pulse){this.brain.previous=0;out[1]=this.expected;}
       return out;
     };
   }
   Object.assign(this,{eager,seen,cancel:arm==='cancel',missing:scenario.mask&&[106,107].includes(t)});
   for(const [tick,kind] of scenario.peaks){
     const wave=kind==='veto'?[1,.25,.10]:[1,-.25,.1];
     const add=.221*(wave[t-tick]||0);
     if(add){
       const theta=opts.angle-packet.pose.th;
       packet.acc=[packet.acc[0]+add*Math.cos(theta),packet.acc[1]+add*Math.sin(theta)];
     }
   }
   const old=this.goal;
   const out=(native?stock:changed).call(this,packet);
   if(out.pulse)events.push({t,prior:out.prior,expected:this.expected});
   if(out.goal&&out.goal!==old){
     goals.push({t,motor:out.motor,w:out.wheels});
     if(arm!=='stock'){
       if(t>=locked){locked=t+5;held=out.wheels;}
       else conflicts++;
     }
   }
   if(t<locked)out.wheels=held;
   wheel.push(out.wheels);
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=stock;}
 assert(!rows.some(r=>r.wall||r.fault));
 assert.equal(conflicts,0);
 if(arm!=='stock')for(const g of goals)assert(wheel.slice(g.t,g.t+5).every(w=>w.join()===g.w.join()));
 const last=scenario.peaks.at(-1)[0],next=scenario.peaks[1]?.[0]??185;
 const first=wheel.findIndex(v=>v.some(Boolean));
 return {seen,goals,events,first,before:rows[next].projection,final:rows[last+80].projection,wheel};
}
const cases={
 single:[0],short:[0,12],g48:[0,48],g49:[0,49],g50:[0,50],
 vetoFirst:[0,49],maskedFirst:[0,49],vetoOnly:[0],maskedOnly:[0],middle:[0,23,49],expired:[0,23,55],triple:[0,23,55]
};
const data=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.538,Math.PI+.799].entries()){
 const opts={seed,floor,angle,world:333100+4*seed+i,mode:'hungry',taps:[],length:244};
 for(const [k,gaps] of Object.entries(cases)){
   const scenario={mask:k.startsWith('masked'),peaks:gaps.map((v,j)=>[105+v,(k.startsWith('veto')&&j===0||['middle','expired'].includes(k)&&j===1)?'veto':'true'])};
   const arms={};
   for(const arm of ['stock','held','delay','eager','cancel']){
     const q=arms[arm]=play(opts,scenario,arm);
     if(arm==='cancel'&&arms.eager.seen[0]?.admit)assert.deepEqual(q.wheel,arms.eager.wheel);
   }
   for(const arm of Object.values(arms)){
     arm.change={};
     for(const b of ['stock','held','delay','eager'])arm.change[b]=arm.wheel.findIndex((v,i)=>v.join()!==arms[b].wheel[i].join());
   }
   for(const arm of Object.values(arms))delete arm.wheel;
   data.push({opts,k,scenario,arms});
 }
 console.log(data.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
