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
   const {dir,base,edge,anchor}=this.pending;
   const q=dot(sub(aligned,base),edge)/dot(edge,edge);
   if(tick===this.rawAt+1)this.first=q;
   else{
     pulse=this.first<-.10||q<-.10;
     this.seen.push({t:this.rawAt,first:this.first,second:q,pulse});
     if(pulse){
       this.direction=dir;
       const gap=this.rawAt-this.accepted;
       this.flag=gap>=40&&gap<=49&&this.first<-.10;
       this.repeat=gap>=40&&gap<=49;
       if(!this.repeat)this.anchor=anchor;
       this.accepted=this.rawAt;
     }
     this.pending=null;
   }
 }
 if(raw){
   const start=this.before||this.last;
   const a=sub(this.last,start), b=sub(aligned,start);
   const v=norm(a)>norm(b)?a:b;
   this.pending={dir:v.map(x=>x/norm(v)),base:this.last,edge:sub(aligned,this.last),anchor:this.arrived};
   this.rawAt=tick;
 }
 if(pulse){this.age=0;this.goal=null;}
`;
const goal=`
 let displacement=this.direction.map(x=>.0025*choice.motor*x);
 if(this.repeat){
   if(this.flag&&this.arm==='half')displacement=displacement.map(x=>x/2);
   if(this.flag&&['anchor','offset','drift','reverseDrift'].includes(this.arm))
      displacement=sub(this.anchor.pos,this.arrived.pos);
   this.issued={t:tick,flag:this.flag,anchor:this.anchor,current:this.arrived,displacement};
 }
`;
const box={exports:{}};
const source=(src.slice(0,left)+patch+src.slice(right)).replace('const displacement = this.direction.map(x=>.0025*choice.motor*x);',goal);
assert(source.includes('this.issued='));
new Function('module','require',source)(box,require('node:module').createRequire(file));
const changed=box.exports.Pilot.prototype.step;
function play(opts,at,wave,arm){
 const seen=[];
 let issued,n=0,pending,held;
 Pilot.prototype.step=function(packet){
   const t=packet.tick,add=wave[t-at]||0;
   if(add){
     const theta=opts.angle-packet.pose.th;
     packet.acc=[packet.acc[0]+add*Math.cos(theta),packet.acc[1]+add*Math.sin(theta)];
   }
   if(pending){this.arrived=pending;pending=null;}
   if(t%5===0){
     const bias=arm==='offset'?30:arm==='drift'?.2*t:arm==='reverseDrift'?-.2*t:0;
     pending={t,pos:packet.pose.pos.map((v,i)=>(Math.round(v*1000)+(i?0:bias))/1000)};
   }
   Object.assign(this,{arm,seen});
   const out=changed.call(this,packet);
   if(this.issued&&!issued){
      issued=this.issued;
      assert(issued.anchor.t<seen[0].t&&issued.current.t<t);
      held=out.wheels;
   }
   if(issued&&t<issued.t+5){out.wheels=held;n++;}
   return out;
 };
 let rows;
 try{rows=run(opts).rows;}finally{Pilot.prototype.step=stock;}
 assert(!rows.some(r=>r.wall||r.fault));
 assert.equal(n,issued?5:0);
 if(issued)assert(rows.slice(issued.t,issued.t+5).every(r=>r.wheels.join()===held.join()));
 const final=rows[at+80].projection;
 return {seen,issued,held,final,events:rows.filter(r=>r.pulse).map(r=>[r.tick,r.prior]),wheel:rows.map(r=>r.wheels)};
}
const data=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.342,-.734,Math.PI-.46,Math.PI+.684].entries()){
 const opts={seed,floor,angle,world:317200+4*seed+i,mode:'hungry',strength:.235,taps:[105],length:240};
 const amp=[.164,.211,.197,.229][i];
 for(const gap of [45,49]){
   const at=105+gap;
   const waves={match:[amp,-.25*amp,.1*amp],late:[amp,0,-.25*amp,.1*amp],single:[]};
   for(const [kind,wave] of Object.entries(waves)){
     const cases={};
     for(const arm of ['full','half','anchor','offset','drift','reverseDrift']){
       const q=cases[arm]=play(opts,at,wave,arm);
       const b=cases.full;
       assert.deepEqual(q.seen.slice(0,2),b.seen.slice(0,2));
       q.change=q.wheel.findIndex((v,i)=>v.join()!==b.wheel[i].join());
       if(!b.issued?.flag)assert.equal(q.change,-1);
       if(q.change>=0)assert(q.change>=b.issued.t);
     }
     for(const q of Object.values(cases))delete q.wheel;
     data.push({opts,gap,kind,wave,cases});
   }
 }
 if(data.length%36===0)console.log(data.length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
