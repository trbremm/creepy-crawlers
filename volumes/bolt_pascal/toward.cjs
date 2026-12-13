'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {trial,firstDiff}=require('./drive.cjs');
const {evaluate}=require('./repeats.cjs');
const old=require('./results/repeats.json').filter(r=>r.opts.taps[1]>=145&&r.opts.taps[1]<=154);
function run(opts,known) {
  const base=trial(opts,'baseline').rows;
  const late=trial(opts,'direct','brake').rows;
  const gated=trial(opts,'direct','brake',true).rows;
  if(known) {
    assert.deepEqual(evaluate(base,opts),known.base);
    const {first,...expected}=known.late;
    assert.deepEqual(evaluate(late,opts),expected);
  }
  const record={opts,split:known?'reviewed':'fresh'};
  for(const [name,rows] of Object.entries({base,late,gated})) {
    const d=firstDiff(base,rows);
    if(!d) assert.deepEqual(base,rows);
    else assert(d.tick>=opts.taps[1]);
    record[name]={...evaluate(rows,opts),first:d?.tick??null};
  }
  return record;
}
const data=old.map(r=>run(r.opts,r));
for(let i=0;i<6;i++) for(const gap of [42,47]) for(const seed of [1,2,3])
  for(const floor of ['nominal','slick']) for(const mode of ['hungry','fed','tired'])
    data.push(run({world:83700+i,angle:(i+.43)*Math.PI/3,taps:[105,105+gap],
      seed,floor,mode,length:245,strength:.24}));
for(const split of ['reviewed','fresh']) for(const mode of ['hungry','fed','tired']) {
  const g=data.filter(r=>r.split===split&&r.opts.mode===mode);
  console.log(split,mode,g.length,...['base','late','gated'].map(k=>[
    g.filter(r=>r[k].correct).length,g.filter(r=>r[k].first!=null).length]),
    'lost',g.filter(r=>r.late.correct&&!r.gated.correct).length);
}
fs.writeFileSync(process.argv[2],JSON.stringify(data),{flag:'wx'});
