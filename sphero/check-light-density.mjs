import {replay} from '../docs/bolt/light-loop.js';
import {recognize} from '../docs/bolt/light-place.js';
import {weights} from '../docs/bolt/light-place-weights.js';
import assert from 'node:assert/strict';

const zero=x=>Array.isArray(x)?x.map(zero):0;
const muted=replay({seed:251},'learned',zero(weights[0])).path;
assert(muted.every(f=>f.match===undefined&&f.before===f.error));
for(const density of [.5,1,2,3]){
  const count=weights.map(()=>0);
  let queries=0;
  for(let seed=500;seed<508;seed++){
    const trace=replay({seed},'dead').path.map(f=>f.reading.lux);
    function sample(i){
      const t=i/density+(i%density===0&&i/density%100===0?0:.15*Math.sin(i*31+seed)/density);
      const j=Math.floor(t);
      return trace[j]+(trace[j+1]-trace[j])*(t-j);
    }
    const length=100*density;
    const lux=Array.from({length:2*length+1},(_,i)=>sample(i));
    for(let i=12;i<=length;i++){
      const q=lux.slice(length+i-11,length+i+1);
      weights.forEach((w,k)=>{
        const id=recognize(lux.slice(0,length+1),q,w);
        if(id>=0&&Math.abs(id-i)<=2*density)count[k]++;
      });
      queries++;
    }
  }
  console.log({density,count,queries});
}
