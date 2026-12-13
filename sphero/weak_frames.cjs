'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const ear=require('../docs/bolt/tapear.js'), W=require('../docs/bolt/tapear-weights.js').hard;
const K=require('../docs/frankenbolt/listening.js');
const frames=[];
for(const batch of [13217,14629,15803]){
  let j=0;
  for(const [name,w] of Object.entries(K.words))for(let loss=0;loss<5;loss++)
    for(let target=0;target<5;target++)if(target!==loss)for(let rep=0;rep<2;rep++){
      const seed=batch*1000+j++, rng=ear.rng(seed+998000);
      const full=K.example(w,50,rng),start=rng.uniform(1.13,1.34);
      const taps=full.map(t=>start+t/1000);
      for(const d of [.25,1]){
        const [present,blank]=[true,false].map(on=>{
          const gains=taps.map((_,i)=>Number(i!==loss&&(on||i!==target)));
          const rec=ear.record('phrase',d,seed,null,taps,gains);
          const {p}=ear.listen(W,rec.rows);
          return {times:rec.rows.map(r=>r.t),p};
        });
        assert.deepEqual(present.times,blank.times);
        const {times,p}=present;
        times.forEach((t,i)=>{if(t<taps[target])assert.equal(p[i],blank.p[i]);});
        frames.push({batch,seed,name,d,loss,target,taps,times,p,blank:blank.p});
      }
    }
  console.log(batch,frames.length);
}
fs.writeFileSync(process.argv[2],require('node:zlib').gzipSync(JSON.stringify(frames)),{flag:'wx'});
