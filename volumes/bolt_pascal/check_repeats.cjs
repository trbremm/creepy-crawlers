'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {match}=require('./repeats.cjs');
const gap=r=>r.opts.taps[1]-r.opts.taps[0];
function summarize(data) {
  const report={};
  for(const mode of ['hungry','fed','tired']) {
    const group=data.filter(r=>r.opts.mode===mode);
    report[mode]={};
    for(const key of ['base','late','all']) {
      const rows=group.map(r=>r[key]);
      const count=p=>group.filter(p).length;
      const maxmm=f=>Math.max(...rows.map(f))*1000;
      const target=r=>mode==='fed'||gap(r)<=49?-1:1;
      if(mode!=='tired') assert(group.every(r=>r[key].correct===(target(r)*r[key].final>0)));
      report[mode][key]={n:group.length,correct:mode==='tired'?null:count(r=>r[key].correct),
        rescue:count(r=>r[key].correct&&!r.base.correct),lost:count(r=>!r[key].correct&&r.base.correct),
        changed:count(r=>r[key].first),wrongMotor:count(r=>mode!=='tired'&&r[key].motor*target(r)<=0),
        changedSign:count(r=>Math.sign(r[key].motor)!==Math.sign(r.base.motor)),
        before:count(r=>r[key].pre),pending:count(r=>r[key].pending>0),dirty:count(r=>!r[key].clean),
        wall:count(r=>r[key].wall),expired:count(r=>r[key].expired),
        maxTravel:maxmm(r=>r.travel),maxWrong:maxmm(r=>r.drift),maxBeyond:maxmm(r=>r.beyond||0),
        moreBeyond5mm:count(r=>r[key].beyond-r.base.beyond>.005),
        meanEffort:rows.reduce((s,r)=>s+r.effort,0)/rows.length};
    }
    const extra=group.filter(r=>r.all.correct&&!r.late.correct);
    const loss=group.filter(r=>!r.all.correct&&r.late.correct);
    report[mode].extra=extra.map(r=>[gap(r),r.opts.seed,r.opts.floor]);
    report[mode].loss=loss.map(r=>[gap(r),r.opts.seed,r.opts.floor]);
    report[mode].first=group.find(r=>r.all.first&&!r.late.first)?.opts;
  }
  return report;
}
if(require.main===module) {
  const rows=JSON.parse(fs.readFileSync(process.argv[2]));
  assert.equal(rows.length,900);
  for(const r of rows) {
    if(gap(r)>=40 || !r.base.prior) assert.deepEqual(r.all,r.late);
    if(gap(r)<40 || gap(r)>49) assert(!r.late.first);
  }
  for(const mode of ['hungry','fed','tired']) {
    const sample=rows.find(r=>r.opts.mode===mode&&r.all.first&&!r.late.first) ||
                 rows.find(r=>r.opts.mode===mode);
    assert.equal(JSON.stringify(match(sample.opts)),JSON.stringify(sample));
  }
  const report=summarize(rows);
  console.log(JSON.stringify(report));
  fs.writeFileSync(process.argv[3],JSON.stringify(report,null,2),{flag:'wx'});
}
module.exports={summarize};
