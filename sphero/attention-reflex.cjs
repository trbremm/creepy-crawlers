'use strict';
// Reference reflex only. Input after quiet calibration, x/y in quiet-noise units.
// Emit one advisory message per accepted crossing. No motor or goal writes.
function attentionReflex() {
  let above=false, pending=null;
  return function sample(t,p,x,y,ambiguous=false) {
    const rising=p>.5 && !above;
    above=p>.5;
    let event=null;
    if(pending && t-pending.onset>=.12-1e-9) {
      const weak=pending.horizontal<4;
      event={...pending,t,weak,request:weak || pending.ambiguous};
      pending=null;
    }
    if(rising && !pending) pending={onset:t,ambiguous,horizontal:0};
    if(pending) pending.horizontal=Math.max(pending.horizontal,Math.hypot(x,y));
    return event;
  };
}
module.exports={attentionReflex};

if(require.main===module) {
  const assert=require('node:assert/strict');
  const {recording}=require('./directional-taps.cjs');
  const ear=require('../docs/bolt/tapear.js');
  const weights=require('../docs/bolt/tapear-weights.js').mix;
  const runs=[];
  for(const interval of [.02,.1]) for(const base of [151000,161000,171000]) {
    const result={};
    for(const kind of ['quiet','hum','shell','horizontal','vertical']) {
      const stats={windows:32,detected:0,requested:0,offTarget:0};
      result[kind]=stats;
      for(let i=0;i<stats.windows;i++) {
        const {rows,taps}=recording(kind,interval,base+i,i%8);
        const {x,dt,quietCount}=ear.ownUnits(rows);
        const p=ear.hear(weights,x,dt,ear.sphere(16,716));
        const normal=attentionReflex(), uncertain=attentionReflex();
        let detected=false,requested=false,offTarget=false;
        for(let k=quietCount;k<rows.length;k++) {
          const args=[rows[k].t,p[k],x[k][0],x[k][1]];
          const a=normal(...args), b=uncertain(...args,true);
          assert.equal(!!a,!!b);
          if(!a) continue;
          assert(b.request && b.onset===a.onset);
          if(!taps.length || (a.onset>=taps[0] && a.onset<=taps[0]+.4)) {
            detected=true;
            requested ||= a.request;
          } else offTarget ||= a.request;
        }
        stats.detected+=Number(detected);
        stats.requested+=Number(requested);
        stats.offTarget+=Number(offTarget);
      }
    }
    runs.push({interval,base,result});
  }
  console.log(JSON.stringify(runs,null,2));
}
