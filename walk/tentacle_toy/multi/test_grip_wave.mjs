/** Exercise the production reader and deliberately miswired laboratory copies. */
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {gripWave} from '../../../docs/tentacle/grip-wave.mjs';

const source=readFileSync(new URL('../../../docs/tentacle/grip-wave.mjs',import.meta.url),'utf8');
async function altered(from,to) {
  assert.equal(source.split(from).length,2);
  const text=source.replace(from,to);
  return (await import('data:text/javascript;base64,'+Buffer.from(text).toString('base64'))).gripWave;
}
// Replay the original clocked arrangement with a sign change on
// transmission and a matched sign at the next read. No toy settings.
async function phased(toggle) {
  const text=source.replace('const field=new', 'let sign=-1; const field=new')
    .replace('1+delayed','1+sign*delayed')
    .replace('loaded=load>','loaded=sign*load>')
    .replace('field.fill(0);', (toggle?'sign=-sign;':'')+'field.fill(0);')
    .replace('add(field,request[candidate]);','add(field,request[candidate].map(x=>sign*x));')
    .replace('add(field,support[i]);','add(field,support[i].map(x=>sign*x));');
  return (await import('data:text/javascript;base64,'+Buffer.from(text).toString('base64'))).gripWave;
}
const count=8;
const masks=Array.from({length:256},(_,m)=>Array.from({length:count},(_,i)=>(m>>i)&1));
function exercise(make,mirror=false) {
  const index=k=>mirror && k>=0 ? count-1-k : k;
  let pairs=0,repeats=0,misses=0,falseStarts=0,badLoads=0,maxError=0;
  for(let from=-1;from<count;from++) for(let to=-1;to<count;to++) for(const mask of masks) {
    const wave=make(count), donor=to===0?1:to-1;
    const loaded=mirror?mask.slice().reverse():mask;
    const first=wave.listen(index(from),index(from===0?1:from-1));
    assert(first.power<=.5);
    wave.finish(loaded,loaded,0);
    const result=wave.listen(index(to),index(donor));
    const repeat=to>=0 && from===to;
    const expected=to<0?0:repeat?1:.25;
    const both=to>=0 && !!mask[donor] && !!mask[to];
    maxError=Math.max(maxError,Math.abs(result.power-expected));
    pairs++;
    repeats+=Number(repeat);
    misses+=Number(repeat && result.power<=.5);
    falseStarts+=Number(!repeat && result.power>.5);
    badLoads+=Number(result.loaded!==both);
  }
  return {pairs,repeats,misses,falseStarts,badLoads,maxError};
}
const results={};
for(const [name,fn] of Object.entries({
  aligned:gripWave,
  alternating:await phased(true),
  reversed:await altered('1+delayed','1-delayed'),
  collapsed:await altered('support:axes(Math.sin)','support:axes(Math.cos)'),
  noSpatialSeparation:await altered('k+.5','0+.5'),
  twoReversals:await altered('1+delayed','1-(-delayed)'),
  commonPolarity:await phased(false)
})) results[name]=exercise(fn);
results.mirrored=exercise(gripWave,true);
for(const key of ['aligned','alternating','twoReversals','commonPolarity','mirrored']) {
  const row=results[key];
  assert.equal(row.misses+row.falseStarts+row.badLoads,0);
  assert(row.maxError<1e-12);
}
assert.equal(results.reversed.misses,results.aligned.repeats);
assert(results.collapsed.falseStarts>0 && results.collapsed.badLoads>0);
assert(results.noSpatialSeparation.falseStarts>0);
// Move only the support transmitter away from quadrature. Keep all
// request and receiver axes fixed, so this models actual phase error.
for(const degrees of [15,25,35]) {
  const angle=degrees*Math.PI/180;
  const shifted=await altered('add(field,support[i]);',
    `{add(field,support[i].map(x=>x*${Math.cos(angle)}));add(field,request[i].map(x=>x*${Math.sin(angle)}));}`);
  results[degrees+'deg']=exercise(shifted);
}

// Exercise continuous traffic, partial
// suction, and unequal amplitudes. No resets between samples.
const stream=gripWave(count);
let last=-1, prior=[];
for(let t=0;t<8192;t++) {
  const request=Math.floor(t/3)%9-1;
  const donor=request===0?1:request-1;
  const v=stream.listen(request,donor);
  assert.equal(v.power>.5,request>=0 && request===last);
  assert.equal(v.loaded,request>=0 && !!prior[request] && !!prior[donor]);
  const pressure=masks[t%256].map(x=>x*37);
  const suction=masks[(t*73+11)%256].map(x=>x*.01);
  stream.finish(pressure,suction,0);
  prior=pressure.map((x,i)=>x*suction[i]);
  last=request;
}
console.log(JSON.stringify(results,null,2));
