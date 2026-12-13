'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {run,stats,worlds,vote}=require('./pilot.cjs');
const {Pilot}=require('./snapshot/docs/bolt/echo-pilot.js');
const original=Pilot.prototype.step;
function trial(opts,arm,gain=1,towardOnly=false) {
  if(arm==='baseline'||arm==='neutral') return run(opts,arm);
  if(arm==='removed') return run({...opts,history:false},'neutral');
  if(!['direct','expanded','off','all'].includes(arm)) throw Error(arm);
  Pilot.prototype.step=function(packet) {
    if(this.initialGain===undefined) this.initialGain=this.gain;
    this.gain=this.brain.memory.late&&gain!=='brake'?gain:this.initialGain;
    const out=original.call(this,packet);
    const admitted=arm==='all'?out.prior:this.brain.memory.late;
    if(gain==='brake' && !out.fault && admitted && this.age<5 && !this.goal) {
      const {th,velocity:[vx,vy]}=packet.pose;
      const forward=vx*Math.cos(th)+vy*Math.sin(th);
      if(Math.abs(forward)>.015 && (!towardOnly || vx*out.direction[0]+vy*out.direction[1]>0)) {
        const b=-100*Math.sign(forward);
        out.wheels=this.wheels=[b,b];
      }
    }
    return out;
  };
  function modify(memory,pulse,p,q,z) {
    if(pulse) {
      const late=Number(z>0 && memory.line.subarray(40,50).some(Boolean));
      const extra=q.slice();
      extra[2] += (arm==='off'?0:late)*16/6;
      memory.late=Number(vote(extra)-vote(q)>.5);
    }
    return vote(q);
  }
  try { return arm==='all'?run(opts):run(opts,arm,modify); }
  finally { Pilot.prototype.step=original; }
}
function firstDiff(a,b) {
  const tick=a.findIndex((r,i)=>r.wheels.some((v,j)=>v!==b[i].wheels[j]));
  if(tick<0) return null;
  return {tick,old:a[tick],changed:b[tick]};
}
function compare(opts,includeRemoval=true,gain=1) {
  const base=trial(opts,'baseline').rows;
  const expanded=trial(opts,'expanded',gain).rows;
  const direct=trial(opts,'direct',gain).rows;
  const off=trial(opts,'off').rows;
  assert.deepEqual(off,base);
  assert.deepEqual(expanded,direct);
  assert(expanded.every(r=>r.wheels.every(v=>Number.isInteger(v)&&Math.abs(v)<=255)));
  const record={opts,base:stats(base,opts),expanded:stats(expanded,opts),
    first:firstDiff(base,expanded)};
  if(includeRemoval) record.removed=stats(trial(opts,'removed').rows,opts);
  return record;
}
function report(records) {
  const wins=arm=>records.filter(r=>r[arm].final<0).length;
  console.log(records.length,'baseline',wins('base'),'expanded',wins('expanded'),
    'rescued',records.filter(r=>r.base.final>=0&&r.expanded.final<0).length,
    'lost',records.filter(r=>r.base.final<0&&r.expanded.final>=0).length,
    'wall',records.filter(r=>r.expanded.wall).length,
    'extra pulses',records.filter(r=>String(r.expanded.events)!==String(r.opts.taps)).length,
    'unexpired',records.filter(r=>!r.expanded.expired).length);
}
if(require.main===module) {
  const records=[];
  for(const gap of [45,49]) {
    const rows=Array.from(worlds(78100,6,.19),o=>compare({...o,taps:[105,105+gap]}));
    report(rows);
    records.push(...rows);
  }
  fs.writeFileSync(process.argv[2],JSON.stringify(records),{flag:'wx'});
}
module.exports={trial,compare,report,firstDiff};
