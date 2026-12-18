// Frozen snapshots only. No path from pupil to animal.
import {observer} from './observer.mjs';
import {coefficients} from './spectrum.mjs';
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const dir=process.argv[2], groups=JSON.parse(readFileSync(0,'utf8'));
const records=[];
for(let id=0;id<3;id++){
  const cases=JSON.parse(readFileSync(dir+'/trace'+id+'.json')).filter(x=>x.bits===3);
  assert.deepEqual(cases.map(r=>r.world),[1,-1]);
  const spans=cases.map(({trace,replay,weights})=>{
    const {full,original}=trace.variants;
    return weights.flatMap((w,i)=>{
      const terms=coefficients({weights:w}).map((v,j)=>Math.abs(v*(original.hold[j]-full.hold[j])));
      const plane=name=>replay[name].steps[2].layers[i];
      const motor=plane('original').map((v,j)=>Math.abs(v[2]-plane('full')[j][2]));
      return [...terms,...motor];
    });
  });
  assert.equal(spans[0].length,256);
  for(const group of groups){
    const reader=observer(group);
    for(let t=0;t<240;t++){
      reader.choose();
      reader.observe(spans[Number(t>=180)],t);
    }
    const test=reader.rows.slice(180);
    const counts=[0,1,2].map(j=>test.filter(row=>row[j][1]>.25).length);
    records.push({id,seed:group.seed,counts,rows:reader.rows});
  }
}
writeFileSync(dir+'/pupils.json',JSON.stringify(records)+'\n');
console.log(records.map(r=>r.counts));
