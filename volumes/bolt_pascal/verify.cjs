'use strict';
const assert=require('node:assert/strict');
const {trial,firstDiff}=require('./drive.cjs');
const {records,preserved,first}=require('./results/exam.json');
assert.equal(records.length,144);
assert.equal(preserved,288);
for(const seed of [1,2,3]) for(const floor of ['nominal','slick']) {
  const g=records.filter(r=>r.opts.seed===seed && r.opts.floor===floor);
  assert.equal(g.length,24);
  console.log(seed,floor,...['base','expanded','removed'].map(a=>g.filter(r=>r[a].final<0).length),
    'lost',g.filter(r=>r.base.final<0 && r.expanded.final>=0).length);
}
const a=trial(first.opts,'baseline').rows;
const b=trial(first.opts,'expanded','brake').rows;
assert.equal(JSON.stringify(a),JSON.stringify(first.baseline));
assert.equal(JSON.stringify(b),JSON.stringify(first.brake));
const d=firstDiff(a,b);
assert.deepEqual(a.slice(0,d.tick),b.slice(0,d.tick));
const end=first.opts.taps[1]+80;
console.log(first.opts,d.tick,d.old.wheels,d.changed.wheels,d.old.prior,
  a[end].projection,b[end].projection);
console.log('motor sign failures',records.filter(r=>r.expanded.motor>=0).length);
console.log('unresolved',records.filter(r=>r.expanded.final>=0).map(r=>[r.opts.seed,r.opts.floor,
  r.opts.world,r.opts.taps[1]-105,r.expanded.final]));
