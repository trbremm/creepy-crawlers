const {worlds}=require('./pilot.cjs');
const {compare,report}=require('./drive.cjs');
const fs=require('node:fs');
const records=[];
for(const gap of [45,49]) {
  const rows=Array.from(worlds(78100,6,.19),o=>compare({...o,taps:[105,105+gap]},false,'brake'));
  report(rows);
  records.push(...rows);
}
fs.writeFileSync(process.argv[2],JSON.stringify(records),{flag:'wx'});
