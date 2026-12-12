import {visit,difference} from '../docs/bolt/shared-light.js';
import {school} from '../docs/bolt/shared-weights.js';
import {encode,read,mean,predict,pascal} from '../docs/bolt/shared-read.js';
import assert from 'node:assert/strict';

const mae=(a,b)=>mean(a.map((x,i)=>Math.abs(x-b[i])));
const round=x=>+x.toFixed(3);
const median=a=>a.sort((x,y)=>x-y).slice(3,5).reduce((a,b)=>a+b)/2;
function corr(a,b){
  const u=mean(a),v=mean(b);
  const cov=(x,y,s,t)=>mean(x.map((val,i)=>(val-s)*(y[i]-t)));
  return cov(a,b,u,v)/Math.sqrt(cov(a,a,u,u)*cov(b,b,v,v));
}
const check=visit(10512,0).rooms;
for(const arm of school.arms)arm.models.forEach((m,k)=>{
  const {shift}=predict(check.slice(0,8),check[8].first,arm,k);
  assert(Math.max(...shift.map((v,i)=>Math.abs(v-m.check[i])))<.002);
});
assert.deepEqual(pascal(4),[.125,.375,.375,.125]);
console.log('Python parity',school.arms.length*3,'models. Frozen arm',school.pick);
const chosen=school.arms[school.pick];
let ok=true;
const extension=process.argv.includes('--pascal');
for(const scene of extension?['shared']:['shared','shuffled','independent','local','electric','rotated']){
  const cases=[];
  const begin=extension?121001:82001;
  for(let seed=begin;seed<begin+96;seed++){
    const block=Array.from({length:12},(_,i)=>visit(seed,i,scene));
    block.forEach(({rooms,intensity},i)=>{
      const visible=(scene==='shuffled'?block[(i+5)%12].rooms:rooms).slice(0,8);
      const target=difference(rooms[8]),observed=visible.map(r=>mean(difference(r)));
      cases.push({intensity,visible,target,avg:mean(observed),med:median(observed)});
    });
  }
  const score=f=>round(mean(cases.map(o=>mae(o.target,f(o)))));
  const night=score(()=>Array(8).fill(0)),prior=score(()=>school.mean);
  console.log(scene,JSON.stringify({night,prior,avg:score(o=>Array(8).fill(o.avg)),median:score(o=>Array(8).fill(o.med))}));
  for(const name of (scene==='shared'?['flat','tree','overlap']:[chosen.name])){
    const inputs=cases.map(o=>encode(o.visible,name));
    for(const arm of school.arms.filter(a=>a.name===name&&(extension||a.alpha!=='pascal')&&(scene==='shared'||chosen===a))){
      const stats=arm.models.map((m,k)=>{
        const results=inputs.map(x=>read(x,arm,k));
        const error=mean(results.map((r,i)=>mae(r.shift,cases[i].target)));
        const r=corr(results.map(o=>o.latent),cases.map(o=>o.intensity));
        if(scene==='shared'&&arm===chosen)ok&&=error<.7*night&&error<prior&&Math.abs(r)>.85;
        return [round(m.val),round(error),round(r),round(mean(results.map(o=>mean(o.shift))))];
      });
      console.log(name,arm.alpha,JSON.stringify(stats));
    }
  }
}
assert(ok);
