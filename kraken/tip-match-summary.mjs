// Audit the saved distances without rerunning the swimmer.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read=name=>JSON.parse(readFileSync('kraken/results/'+name+'.json'));
const fixture=read('tip-pairing');
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const median=x=>{
  const v=x.slice().sort((a,b)=>a-b);
  return (v[v.length/2-1]+v[v.length/2])/2;
};
console.log('rad mode sites n mean median below/total ratioOfMeans minSolo cell7 cell6 field');
for(const {rotation,rows,starts,checks,zeros} of read('tip-match')){
  assert.equal(checks.identity,9*starts);
  assert.equal(checks.exchange,24*starts-16*zeros.length);
  if(!rotation)assert.deepEqual(rows.filter(r=>r.mode==='natural')
    .map(({t,a,b,torque})=>({t,a,b,...torque})),fixture);
  for(const mode of ['natural','independent','low','high'])for(const site of [77,76,67,66]){
    const sample=rows.filter(r=>r.mode===mode && 10*r.a+r.b===site);
    const values=(key,kind)=>sample.flatMap(r=>r[key][kind]);
    const ratios=key=>values(key,'paired').flatMap((p,i)=>{
      const s=sample[i>>1][key].solo[i%2];
      return s?[p/s]:[];
    });
    const motor=ratios('torque'),solo=values('torque','solo');
    assert.equal(motor.length,2*sample.length);
    const fixed=x=>Number.isFinite(x)?x.toFixed(4):'-';
    console.log(rotation,mode,site,sample.length,fixed(mean(motor)),fixed(median(motor)),
      motor.filter(x=>x<1).length+'/'+motor.length,
      fixed(mean(values('torque','paired'))/mean(solo)),Math.min(...solo).toExponential(2),
      ...['cell7','cell6','field'].map(k=>fixed(mean(ratios(k)))));
  }
}
