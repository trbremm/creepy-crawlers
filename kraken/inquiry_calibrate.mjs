import mendel from '../mendel/kraken_rhythm.cjs';
import {readFileSync} from 'node:fs';
import {tank,stream,stimulus} from './inquiry_world.mjs';
const seed=71,body=mendel.read({...JSON.parse(readFileSync('kraken/results/rhythm-v1/genome.json')),seed});
const t=await tank(body,seed),rng=stream(912);
const records=[];
for(let i=0;i<512;i++){
  const {label,source,forces}=stimulus(rng);
  const x=t.run(source,forces,()=>{});
  const features=[];
  for(const end of [4,9])for(const w of [[1,-1],[1,-2,1],[1,-3,3,-1],[1,-4,6,-4,1]]){
    features.push([3,4,0,7].map(j=>w.reduce((s,v,i)=>s+v*x[end-i][j]*1000,0)));
  }
  records.push({label,features});
}
t.close();console.log(JSON.stringify(records));
