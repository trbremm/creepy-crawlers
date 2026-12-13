'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {trial,firstDiff}=require('./drive.cjs');

function evaluate(rows,opts) {
  const {angle,mode,taps}=opts, t=taps.at(-1), gap=t-taps[0];
  const axis=([x,y])=>x*Math.cos(angle)+y*Math.sin(angle);
  const targetSign=mode==='tired'?0:mode==='fed'||gap<=49?-1:1;
  const span=rows.slice(t,t+81);
  const admission=span.find(r=>r.target);
  const final=span.at(-1).projection;
  const drift=Math.max(0,...span.map(r=>-targetSign*r.projection));
  const beyond=admission?Math.max(0,...span.filter(r=>r.tick>=admission.tick)
    .map(r=>targetSign*(r.projection-axis(admission.target)))):null;
  const events=rows.filter(r=>r.pulse).map(r=>r.tick);
  assert(rows.every(r=>!r.fault && r.wheels.every(v=>Number.isInteger(v)&&Math.abs(v)<=255)));
  return {final,drift,beyond,correct:targetSign?final*targetSign>0:null,
    events,clean:String(events)===String(taps),prior:rows[t].prior,
    firstMotor:rows[taps[0]+5].motor,motor:rows[t+5].motor,
    wall:rows.some(r=>r.wall),expired:rows.slice(t+75).every(r=>!r.wheels.some(Boolean)),
    pre:rows.slice(0,taps[0]).some(r=>r.wheels.some(Boolean)),
    pending:span.slice(0,5).filter(r=>r.wheels.some(Boolean)).length,
    travel:Math.max(...rows.map(r=>Math.hypot(...r.pos))),
    effort:rows.reduce((sum,r)=>sum+r.wheels[0]**2+r.wheels[1]**2,0)};
}
function match(opts) {
  const base=trial(opts,'baseline').rows;
  const rec={opts,base:evaluate(base,opts)};
  for (const [name,arm] of [['late','direct'],['all','all']]) {
    const rows=trial(opts,arm,'brake').rows;
    const d=firstDiff(base,rows);
    if (d) {
      assert(d.tick>=opts.taps.at(-1));
      assert.deepEqual(rows.slice(0,d.tick),base.slice(0,d.tick));
    } else assert.deepEqual(rows,base);
    rec[name]={...evaluate(rows,opts),first:d?{tick:d.tick,old:d.old.wheels,new:d.changed.wheels}:null};
  }
  return rec;
}
function run() {
  const records=[];
  for(let gap=6;gap<=55;gap++) {
    const angle=2*Math.PI*((gap*.61803398875+.137)%1);
    for(const seed of [1,2,3]) for(const floor of ['nominal','slick'])
      for(const mode of ['hungry','fed','tired'])
        records.push(match({seed,floor,mode,taps:[105,105+gap],strength:.24,length:245,world:82300+gap,angle}));
    if(gap%10===5) console.log('finished gap',gap);
  }
  return records;
}
if(require.main===module) fs.writeFileSync(process.argv[2],JSON.stringify(run()),{flag:'wx'});
module.exports={match,evaluate};
