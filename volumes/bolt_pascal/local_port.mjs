import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const rev='99e4e9e9d11b1e4472e054f47658c811a1f83b2e';
function blob(file,hash){
 const b=execFileSync('git',['show',rev+':docs/memory/'+file],{maxBuffer:1e7});
 assert.equal(createHash('sha1').update('blob '+b.length+'\0').update(b).digest('hex'),hash);
 return b;
}
const source=blob('local-reflex.mjs','ae8ee2db428873e138798d36605fa1d5ab639574');
const data=JSON.parse(blob('local-reflex-data.json','49f729d558845cb185d81c294ff7831fe63f161b'));
export const {makeSchooledReflex,simulateLocalReflex}=await import('data:text/javascript;base64,'+source.toString('base64'));
export const fits=data.accepted;
export const save=(file,x)=>fs.writeFileSync(file,JSON.stringify(x),{flag:'wx'});
function bench(){
 const out=[];
 for(const {seed,part} of fits){
  const run=(fixture,acceptance=true)=>simulateLocalReflex(makeSchooledReflex(part),fixture,{acceptance})
    .flatMap((r,i)=>r.action?[[i,r.action]]:[]);
  for(const f of data.fixtures){
    const a=run(f);
    if(f.kind!=='spaced')assert.deepEqual(a,f.attempts);
    out.push({seed,f,a});
  }
  const signed=[];
  for(const strength of [.5,1,2,3.5,4,5,6,7,8,9,12,16])for(const sign of [-1,1]){
    const a=run({strength,sign,start:0,delay:9,blocked_until:0,kind:'clear'});
    assert.equal(a[0][1],sign);
    signed.push({strength,sign,tick:a[0][0],ms20:a[0][0]*20,ms100:a[0][0]*100});
  }
  const stress=[];
  for(const delay of [1,3,9])for(const acceptance of [true,false])for(const kind of ['clear','two','spaced']){
    const acts=run({strength:8,sign:1,start:0,delay,blocked_until:0,kind},acceptance);
    stress.push({delay,acceptance,kind,acts});
  }
  out.push({seed,signed,stress});
  if(seed===11)console.log(signed.filter(x=>x.sign===1).map(x=>[x.strength,x.tick]),JSON.stringify(stress));
 }
 console.log('identical tables',fits.map(x=>[x.seed,JSON.stringify(x.part)===JSON.stringify(fits[0].part)]));
 return out;
}
if(process.argv[2]==='bench')save(process.argv[3],bench());
