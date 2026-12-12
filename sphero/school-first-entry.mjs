import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import twin from '../docs/bolt/twin.js';
import { fingerprint, limit, scenes, rollout } from './first-entry-rollout.mjs';

const original=fingerprint();
const seeds=[11,23,47];
function trial(scene,policy,muted=false){
  const {status,ticks,cost,confidenceSum}=rollout(scene,confidence=>
    Math.max(0.1,policy.base+policy.slope*(muted?0:confidence-policy.center)));
  return {status,ticks,cost,confidenceSum};
}
const stock={base:1,slope:0,center:0};
const unseen=scenes(11032001,96);
const schools=[];
const sum=(list,fn)=>list.reduce((v,row)=>v+fn(row),0);
for(const seed of seeds) {
  const train=scenes(seed,24);
  const baseline=train.map(s=>trial(s,stock));
  const center=sum(baseline,r=>r.confidenceSum)/sum(baseline,r=>r.ticks);
  const candidates=[];
  for(const slope of [0,-4,4,-12,12]) for(const base of [1,2,4,8]) {
    const p={base,slope,center};
    candidates.push({...p,loss:sum(train,s=>trial(s,p).cost)});
  }
  candidates.sort((a,b)=>a.loss-b.loss);
  const best=candidates[0], constant=candidates.find(p=>p.slope===0);
  const rows=unseen.map(scene=>({on:trial(scene,best), muted:trial(scene,best,true),
    constant:trial(scene,constant), stock:trial(scene,stock)}));
  const stats=Object.fromEntries(['on','muted','constant','stock'].map(k=>[k,{
    seconds:sum(rows,r=>r[k].cost)*twin.dt/rows.length,
    hits:sum(rows,r=>Number(r[k].status==='hit')), walls:sum(rows,r=>Number(r[k].status==='wall'))}]));
  const faster=rows.filter(r=>r.on.cost<r.muted.cost).length;
  const slower=rows.filter(r=>r.on.cost>r.muted.cost).length;
  schools.push({seed,best,constant,candidates,rows,stats,faster,slower});
  console.log(JSON.stringify({seed,best,stats,faster,slower}));
}
assert.equal(fingerprint(),original);
writeFileSync(new URL('./results/bolt-first-entry-school.json.gz',import.meta.url),
  gzipSync(JSON.stringify({motorHash:original,dt:twin.dt,limit,unseen,schools})));
