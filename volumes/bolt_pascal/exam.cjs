'use strict';
const fs=require('node:fs');
const assert=require('node:assert/strict');
const {worlds}=require('./pilot.cjs');
const {trial,compare,report}=require('./drive.cjs');
const records=[];
let preserved=0, first=null;
for(const gap of [45,49]) {
  const rows=[];
  for(const fixture of worlds(79200,12,.71)) {
    const opts={...fixture,taps:[105,105+gap]};
    const row=compare(opts,true,'brake');
    rows.push(row);
    if(!first && row.base.final>=0 && row.expanded.final<0) {
      first={opts,baseline:trial(opts,'baseline').rows,brake:trial(opts,'expanded','brake').rows};
    }
  }
  report(rows);
  records.push(...rows);
}
for(const fixture of worlds(79200,12,.71)) {
  for(const opts of [{taps:[105]},{taps:[105],mode:'fed'},{taps:[105,141]},{taps:[105,160]}]) {
    const params={...fixture,...opts};
    assert.deepEqual(trial(params,'baseline').rows,trial(params,'expanded','brake').rows);
    preserved++;
  }
}
console.log('preserved',preserved,'first',first?.opts);
fs.writeFileSync(process.argv[2],JSON.stringify({records,preserved,first}),{flag:'wx'});
