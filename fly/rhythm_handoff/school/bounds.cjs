'use strict';
// All legal integer adjacent pairs, both orders. Repeat the first gap
// so both neighbouring windows should give the same answer.
const gaps=Array.from({length:111},(_,i)=>48+i).filter(i=>i<=83||i>=113);
const scores={};
for(const name of ['s1','s2','s3']) {
  const make=require('./'+name+'.cjs');
  let low=1, high=0, late=0, bad=0;
  for(const a of gaps) for(const b of gaps) {
    const read=make();
    for(const gap of [0,a,b,a]) read({pulse:true,dt:gap/1000});
    const food=(a<98)!==(b<98);
    for(const t of [0,40,80,120,158,320]){
      const z=read({pulse:false,dt:(t===0?0:t===158?38:t===320?162:40)/1000});
      if(t===320) late=Math.max(late,z);
      else if(food) low=Math.min(low,z);
      else high=Math.max(high,z);
      if(food && t<320 ? z<.8 : z>.2) bad++;
    }
  }
  scores[name]={pairs:gaps.length**2,low,high,late,bad};
}
console.log(scores);
require('node:fs').writeFileSync('bounds.json',JSON.stringify(scores,null,2));
