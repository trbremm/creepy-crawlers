'use strict';
// Resample the original trajectories. No position, heading or velocity in the detector.
const fs=require('node:fs'), assert=require('node:assert/strict');
const {run}=require('./pilot.cjs');
const records=require('./results/exam.json').records;
function detect(samples,seed) {
  const [w,b]=globalThis.KnockPorts[seed].onset;
  const events=[];
  let last,above=false;
  for(const {tick,acc} of samples){
    const high=!!last && w*Math.hypot(acc[0]-last[0],acc[1]-last[1])+b>0;
    if(high&&!above&&tick-(events.at(-1)??-Infinity)>=6) events.push(tick);
    last=acc;
    above=high;
  }
  return events;
}
const trials=[];
for(const {opts,base,expanded} of records){
  const {rows}=run(opts);
  assert.equal(rows[opts.taps[1]+80].projection,base.final);
  const rescue=base.final>=0&&expanded.final<0;
  for(const step of [1,2,5]) for(let phase=0;phase<step;phase++){
    const samples=rows.filter(r=>r.tick%step===phase).map(({tick,acc})=>({tick,acc}));
    const events=detect(samples,opts.seed);
    const both=opts.taps.every(t=>events.some(e=>e>=t&&e<t+5));
    const overlap=opts.taps.every(t=>samples.some(s=>s.tick>=t&&s.tick<t+3));
    const extra=events.filter(e=>!opts.taps.some(t=>e>=t&&e<t+5));
    const late=both&&events.length===2&&events[1]-events[0]>=40&&events[1]-events[0]<50;
    trials.push({opts,rescue,step,phase,events,both,overlap,extra,late});
  }
}
for(const step of [1,2,5]) for(const gap of [45,49]){
  const g=trials.filter(t=>t.step===step&&t.opts.taps[1]-t.opts.taps[0]===gap);
  const count=f=>g.filter(f).length;
  console.log({ms:step*20,gap,n:g.length,overlap:count(t=>t.overlap),both:count(t=>t.both),
    extra:count(t=>t.extra.length),late:count(t=>t.late),rescues:count(t=>t.rescue),
    eligibleRescues:count(t=>t.rescue&&t.late)});
}
fs.writeFileSync(process.argv[2],JSON.stringify(trials),{flag:'wx'});
