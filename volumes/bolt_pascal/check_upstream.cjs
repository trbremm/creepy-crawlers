'use strict';
const data=require('./results/upstream.json');
const {fixture}=require('./upstream.cjs');
const {Memory}=require('./snapshot/docs/bolt/echo.js');
const fs=require('node:fs'),assert=require('node:assert/strict');
const report=[];
for(const t of [150,154]){
 const src=data.filter(r=>r.opts.taps[1]===t);
 const replay=src[0];
 assert.deepEqual(JSON.parse(JSON.stringify(fixture(replay.opts))),replay);
 const a=src.flatMap(r=>r.phases),stats={t,n:a.length,same:a.filter(x=>x.same).length};
 for(const key of ['frozen','weak','sensitive','bit','timed']){
   stats[key]={};
   for(const scene of ['knock','quiet','weakTap','spike']){
     const n=f=>a.filter(x=>f(x.signals[scene][key],x)).length;
     stats[key][scene]={event:n((q,x)=>q.onsets.includes(x.d)),late:n((q,x)=>q.late.includes(x.d)),
       early:n((q,x)=>q.late.some(i=>i<x.d)),atOnset:n((q,x)=>q.late.includes(t)&&x.d===t)};
   }
 }
 stats.check={};
 for(const scene of ['knock','quiet','weakTap','spike','matchedSpike']){
   let event=0,late=0;
   for(const r of src)for(const p of r.phases){
     const q=r.quiet,k=r.knock;
     assert.equal(p.same,!q.some((x,i)=>i<=p.d&&i%5===p.p&&x.some((v,j)=>k[i][j]!==v)));
     const m=new Memory(r.opts.seed),[w,b]=global.KnockPorts[r.opts.seed].onset;
     const trace=q.slice(0,p.d+1).map((x,i)=>x.map((v,j)=>{
       if(scene==='knock'||(scene==='matchedSpike'&&i===t))return k[i][j];
       const scale=scene==='weakTap'?.25:scene==='spike'&&i===t?.19/.24:0;
       return v+scale*(k[i][j]-v);
     }));
     if(scene==='matchedSpike')assert.deepEqual(trace.slice(0,t+1),k.slice(0,t+1));
     let above=false,last=-Infinity,pending=null;
     for(let i=0;i<trace.length;i++){
       const sample=trace[i],pre=trace[i-1]||sample;
       let confirm=false;
       if(pending){
         const {h,ref}=pending;
         const dot=h[0]*(sample[0]-ref[0])+h[1]*(sample[1]-ref[1]);
         confirm=dot<-.10*(h[0]**2+h[1]**2);
       }
       const h=sample.map((v,j)=>v-pre[j]),high=w*Math.hypot(...h)+b>0;
       pending=high&&!above&&i-last>=6?{h,ref:pre}:null;
       if(pending)last=i;
       above=high;
       const older=m.step(confirm)[1];
       if(confirm&&i===t+1){
         event++;
         if(older&&m.line.subarray(40,50).some(Boolean))late++;
       }
     }
   }
   stats.check[scene]={event,late};
 }
 report.push(stats);
 console.log(JSON.stringify(stats));
}
fs.writeFileSync(process.argv[2],JSON.stringify(report,null,2),{flag:'wx'});
