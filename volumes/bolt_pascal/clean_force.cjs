'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {play}=require('./packet_order.cjs');
const rows=[];
for(const seed of [1,2,3])for(const floor of ['nominal','slick'])for(const [i,angle] of [.19,-.59,.77,Math.PI-.81,Math.PI+.35,Math.PI-.56].entries()){
 const opts={seed,floor,angle,world:416900+rows.length,mode:'hungry',taps:[],length:244};
 const scenario={kind:'true',gap:[45,48,49][i%3],phase:(i+seed)%5},arms={};
 for(const [k,f] of Object.entries({off:null,zero:0,regular:100,strong:150})){
   const r=arms[k]=play(opts,scenario,true,f);
   assert(r.seen.every(p=>p.first<-.10||p.second<-.10));
   if(r.plan)assert.equal(r.plan.t,105+scenario.gap+3);
   r.first=r.wheels.findIndex((v,i)=>v.join()!==arms.off.wheels[i].join());
   const bi=play(opts,{...scenario,kind:'bi'},true,f);
   assert.deepEqual(bi.wheels,r.wheels);
   assert.equal(bi.final,r.final);
   assert(bi.seen[1].first<-.10);
 }
 for(const arm of Object.values(arms))delete arm.wheels;
 rows.push({opts,scenario,arms});
}
fs.writeFileSync(process.argv[2],JSON.stringify(rows),{flag:'wx'});
