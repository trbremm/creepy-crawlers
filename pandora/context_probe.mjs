import {readFileSync} from 'node:fs';
import {context} from '../volumes/cord-context.mjs';
const {g,series}=JSON.parse(readFileSync(0,'utf8'));
export function assay(g,train,test){
  const brain=context(g);
  train.forEach(v=>brain.observe(v));
  const saved=brain.save();
  const fixed=Array.from({length:101},(_,i)=>i/100);
  const loss=(a,b)=>(a-b)**2;
  const frozen=context(g,saved,{freeze:true});
  const base=fixed.map(rate=>{
    let x=test[0],sum=0;
    test.forEach((v,i)=>{if(i>20)sum+=loss(x,v);x+=rate*(v-x);});
    return sum;
  });
  const errors=test.map(v=>frozen.observe(v)).slice(21);
  const sum=errors.reduce((s,r)=>s+loss(r.forecast,r.y),0);
  return {best:fixed[base.indexOf(Math.min(...base))],gain:1-sum/Math.min(...base),w:saved.weights};
}
for(const [body,sets] of Object.entries(series)){
  for(let k=0;k<3;k++)for(const scale of [.02,.045,.09]){
    console.log(body,k,scale,sets.map(data=>{
      const rows=data.map(x=>x[k]);
      return Math.round(1000*assay({...g,scale},rows.slice(0,500),rows.slice(500)).gain)/10;
    }));
  }
}
