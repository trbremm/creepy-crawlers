'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {table,assess,mean}=require('./check_trust.cjs');
const {threshold}=require('./results/loop_trust.json').trusted;
const cases={same:[false],shift:[true],soft:[false,.5],loud:[false,2],
  crest:[false,1,1],trough:[false,1,.5],shiftCrest:[true,1,1],shiftTrough:[true,1,.5],
  repeat:[false,1,.5,true],shiftRepeat:[true,1,.5,true]};
const out={threshold,scenarios:{}};
for(const [name,args] of Object.entries(cases)){
  const rows=[];
  for(const batch of [24301,25711,26813]){
    let first=0,both=0,ms=0;
    for(let i=0;i<40;i++){
      const t=table(batch*100+i,...args);
      const old=assess(t,'fixed');
      assert.equal(old.detected,12);
      assert.equal(old.extra,0);
      assert.equal(old.rings.length,1);
      const limit=threshold+mean(old.early.slice(1,4));
      if(old.early[4]>limit){
        first++;
        if(old.early[5]>limit)both++;
      }
      ms+=(t.onsets[5]-t.onsets[4])*1000/60;
    }
    rows.push({batch,first,both,waitMs:ms/40});
  }
  out.scenarios[name]=rows;
  console.log(name,rows.map(r=>r.first),rows.map(r=>r.both));
}
if(process.argv[2])fs.writeFileSync(process.argv[2],JSON.stringify(out,null,2),{flag:'wx'});
