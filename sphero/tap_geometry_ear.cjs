/* Framed input fixtures for the existing simulated stationary ear. */
'use strict';
const fs=require('node:fs'), ear=require('../docs/bolt/tapear.js');
const W=require('../docs/bolt/tapear-weights.js').hard;
const {words,example}=require('../docs/frankenbolt/listening.js');
const out=[];
for(const d of [1,.25,0])for(const batch of [8141,8663,9049]){
  let j=0;
  for(const [name,word] of Object.entries(words)){
    for(let i=0;i<10;i++){
      const seed=batch*1000+j++, R=ear.rng(seed+998000);
      const full=example(word,50,R).map(x=>x/1000);
      const start=R.uniform(1.13,1.34);
      const taps=full.map(x=>start+x);
      for(let loss=-1;loss<5;loss++){
        const a=taps.filter((_,k)=>k!==loss);
        const rec=ear.record('phrase',d,seed,null,a);
        const heard=ear.listen(W,rec.rows);
        out.push({d,batch,name,seed,loss,ms:a.map(t=>t*1000),ps:heard.pulses.map(t=>t*1000)});
      }
    }
  }
  for(const kind of ['quiet','single','quick','spaced','step','hum'])for(let i=0;i<8;i++){
    const seed=batch*1000+j++,rec=ear.record(kind,d,seed);
    out.push({d,batch,kind,seed,name:null,loss:-1,ps:ear.listen(W,rec.rows).pulses.map(t=>t*1000)});
  }
  console.log('Finished',d,batch);
}
fs.writeFileSync(process.argv[2],JSON.stringify(out),{flag:'wx'});
