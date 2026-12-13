'use strict';
// Offline experiment. No setting identity or source bearing enters the ear.
const assert = require('node:assert/strict');
const {features,fit,headings} = require('./directional-taps.cjs');
const wrap = i => (i+8)%8;
const best = v => v.indexOf(Math.max(...v));
function calibrate(rows) {
  // Histogram of source minus predicted response, in 45 degree increments.
  const counts = headings.map(()=>0);
  for(const {side,response} of rows) counts[wrap(side-response)]++;
  const offsets = counts.map(n=>n/rows.length);
  const pairs = offsets.slice(0,4).map((p,i)=>p+offsets[i+4]);
  const side = best(offsets), axis = best(pairs);
  const mode = offsets[side]>=.75 ? 'side' : pairs[axis]>=.75 ? 'axis' : 'unresolved';
  return {offsets,mode,side,axis};
}
function evaluate(model,rows) {
  const rate = f=>rows.filter(f).length/rows.length;
  const error = r=>wrap(r.side-r.response);
  return {...model, blind:rate(r=>error(r)===0),
    forcedSide:rate(r=>error(r)===model.side),
    coverage:model.mode==='unresolved' ? null : rate(r=>model.mode==='side'
      ? error(r)===model.side : error(r)%4===model.axis)};
}
function run(interval,base) {
  function recordings(kind,start,count) {
    return Array.from({length:count},(_,i)=>headings.map(side=>({
      side,field:features(kind,interval,base+start+i,side,true).field
    }))).flat();
  }
  const read = fit(['shell','horizontal'].flatMap(k=>recordings(k,0,8)),'field');
  function observations(kind) {
    return recordings(kind,8,24).map(r=>({response:read(r),side:r.side}));
  }
  const bump=observations('shell'), table=observations('horizontal');
  // Reuse identical traces under alternative source mappings. Each sign is
  // equally represented, not a new independent vibration or a learned law.
  function shifted(rows,...offsets) {
    return rows.flatMap(r=>offsets.map(o=>({...r,side:wrap(r.side+o)})));
  }
  const conditions={bump,table,glancing:shifted(bump,-1,1),
    deflected:shifted(table,2), reversal:shifted(table,0,4),
    grain:observations('grain'), vertical:observations('vertical')};
  const result={};
  for(const [name,rows] of Object.entries(conditions)) {
    const split=rows.length/3;
    result[name]=evaluate(calibrate(rows.slice(0,split)),rows.slice(split));
  }
  result.stale=evaluate(calibrate(table.slice(0,64)),conditions.deflected.slice(64));
  assert.equal(result.vertical.mode,'unresolved');
  assert.equal(result.vertical.forcedSide,1/8);
  assert.equal(result.deflected.forcedSide,result.table.forcedSide);
  assert(result.reversal.forcedSide<=.5);
  return {interval,base,result};
}
const runs=[];
for(const interval of [.02,.1]) for(const base of [101000,111000,121000]){
  runs.push(run(interval,base));
  console.error('finished',interval,base);
}
console.log(JSON.stringify(runs,null,2));
