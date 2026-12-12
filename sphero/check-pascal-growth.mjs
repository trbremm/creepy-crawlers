import {apartment} from '../docs/bolt/light-loop.js';
import {recognize} from '../docs/bolt/light-place.js';
import {makePolicy} from '../docs/bolt/mood-policy.js';
import {pool} from '../docs/bolt/mood-memory.js';
import assert from 'node:assert/strict';

// Each control point is a vector. Preserve the curve for every blend t.
function blend(a,b,t){return a.map((v,j)=>v*(1-t)+b[j]*t);}
function elevate(points){
  const n=points.length;
  return Array.from({length:n+1},(_,i)=>i===0?points[0]:i===n?points[n-1]:
    blend(points[i],points[i-1],i/n));
}
function collapse(points,t){
  while(points.length>1)points=points.slice(1).map((v,i)=>blend(points[i],v,t));
  return points[0];
}
function grow(rows,keep){
  const points=[1,2,4,8].map(span=>{
    const a=rows.slice(0,span);
    return rows[0].map((_,k)=>a.reduce((s,v)=>s+v[k]/a.length,0));
  });
  const next=keep?elevate(points):[...points,points.at(-1)];
  return collapse(next,.5);
}
for(const t of [0,.1,.25,.5,.75,.9,1]){
  const points=[[1,4],[3,-2],[0,9],[8,1]];
  const original=collapse(points,t);
  let p=points;
  for(let n=5;n<=16;n++){
    p=elevate(p);
    assert(collapse(p,t).every((v,k)=>Math.abs(v-original[k])<1e-12));
  }
}
let count=0;
const changes=[0,0],maxVote=[0,0];
for(let seed=9120;seed<9128;seed++)for(const scene of ['day','steady','extra','pace']){
  const obs=apartment({seed,scene}).path.map(f=>f.reading);
  const map=obs.slice(0,101),lux=map.map(v=>v.lux);
  let grown=false;
  const versions=[makePolicy(),... [true,false].map(keep=>
    makePolicy(0,rows=>grown?grow(rows,keep):pool(rows)))];
  for(let i=112;i<=300;i++){
    grown=i>=150;
    const walk=obs.slice(i-11,i+1);
    const [base,...other]=versions.map(v=>v(map,walk,()=>recognize(lux,walk.map(w=>w.lux))));
    if(!grown)continue;
    count++;
    other.forEach((v,j)=>{
      if(v.index!==base.index||v.action!==base.action)changes[j]++;
      maxVote[j]=Math.max(maxVote[j],...v.state.map((p,k)=>Math.abs(p-base.state[k])));
    });
  }
}
console.log({count,changes,maxVote});
assert(changes[0]===0&&maxVote[0]<1e-10);
