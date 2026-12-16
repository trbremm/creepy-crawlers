import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
import {race,horizon} from './socket-race.mjs';
import {fingerprint} from './first-entry-rollout.mjs';
import {randomStream} from '../docs/bolt/recall/experience.js';

const motorHash=fingerprint();
const horizons=[.035,.07,horizon,.21,.28,.42];
const gains=[.25,.5,1,1.5,2];
const mean=values=>values.reduce((sum,v)=>sum+v,0)/values.length;
const receipt=r=>r.hit*Math.exp(-r.time/4)*(.5+.5*r.first);
function fixtures(seed,n,event){
  const rng=randomStream(seed);
  return Array.from({length:n},()=>({tap:[.16+1.68*rng(),.16+1.18*rng()],side:rng()<.5?-1:1,event}));
}
function run(s,h,g,observe){
  const p={slowTime:h,fastTime:h,slowGain:g,fastGain:g};
  const r=race(s.tap,s.side,s.event,'sparseDirection',p,false,observe);
  assert.ok(r);return r;
}
function record(s){
  const poses=[];
  const base=run(s,horizon,1,p=>poses.push({pos:p.pos.slice(),v:p.velocity.slice()}));
  const dist=p=>Math.hypot(...p.pos.map((v,i)=>v-s.tap[i]));
  const start=poses.findIndex((p,i)=>i>0&&dist(p)<=.10&&dist(p)<dist(poses[i-1]));
  const end=start<0?-1:poses.findIndex((p,i)=>i>start&&(dist(p)<=.04||dist(p)>dist(poses[i-1])+1e-5));
  return {s,base,poses,start,end};
}
function exposures(rows,shuffle=false){
  const valid=rows.filter(r=>r.end>r.start);
  return valid.flatMap((r,i)=>{
    const donor=valid[(i+1)%valid.length];
    const end=shuffle?r.start+donor.end-donor.start:r.end;
    if(end>=r.poses.length)return [];
    const p=r.poses[r.start],q=r.poses[end];
    return [{v:p.v,displacement:q.pos.map((x,k)=>x-p.pos[k])}];
  });
}
function rmse(data,h){
  assert.ok(data.length);
  return 100*Math.sqrt(mean(data.map(({v,displacement})=>
    displacement.reduce((s,x,i)=>s+(x-h*v[i])**2,0))));
}
function bank(scenes){
  const rows=scenes.map(record),cache=new Map();
  function evaluate(h,g){
    const key=[h,g].join(',');
    if(!cache.has(key))cache.set(key,rows.map(r=>{
      if(h===horizon&&g===1)return r.base;
      const arm=run(r.s,h,g);assert.deepEqual(arm.fork,r.base.fork);return arm;
    }));
    return cache.get(key);
  }
  return {rows,evaluate,data:exposures(rows),shuffled:exposures(rows,true)};
}
function stats(b,h,g){
  const rows=b.evaluate(h,g);
  return {h,g,n:rows.length,graded:b.data.length,cm:rmse(b.data,h),receipt:mean(rows.map(receipt)),
    first:rows.filter(r=>r.first).length,hits:rows.filter(r=>r.hit).length,seconds:mean(rows.map(r=>r.time))};
}
const tests=Object.fromEntries(['shove','ordinary'].map(event=>[event,bank(fixtures(916043,32,event))]));
const schools=[];
for(const seed of [11,23,47]){
  const training=bank(fixtures(seed+3010,16,'shove'));
  const predictive=horizons.map(h=>({h,cm:rmse(training.data,h)})).sort((a,b)=>a.cm-b.cm);
  const shuffled=horizons.map(h=>({h,cm:rmse(training.shuffled,h)})).sort((a,b)=>a.cm-b.cm);
  const authority=horizons.map(h=>stats(training,h,horizon/h)).sort((a,b)=>b.receipt-a.receipt);
  const h=predictive[0].h;
  const strengths=gains.map(g=>stats(training,h,g)).sort((a,b)=>b.receipt-a.receipt);
  const fullGrid=horizons.flatMap(hh=>gains.map(gg=>stats(training,hh,gg))).sort((a,b)=>b.receipt-a.receipt);
  const g=strengths[0].g,policies={hand:[horizon,1],arrival:[authority[0].h,authority[0].g],
    arrivalFull:[fullGrid[0].h,fullGrid[0].g],sensory:[h,1],split:[h,g],compensated:[h/2,2*g],shuffled:[shuffled[0].h,1]};
  const exams=Object.fromEntries(Object.entries(tests).map(([event,b])=>[event,Object.fromEntries(
    Object.entries(policies).map(([name,[hh,gg]])=>[name,stats(b,hh,gg)]))]));
  console.log(seed,JSON.stringify(Object.fromEntries(Object.entries(exams.shove).map(([k,v])=>[k,[v.h,v.g,+v.cm.toFixed(2),v.first,+v.receipt.toFixed(3)]]))));
  schools.push({seed,predictive,shuffled,authority,fullGrid,strengths,exams});
}
assert.equal(fingerprint(),motorHash);
writeFileSync(new URL('./results/bolt-shove-timing-credit.json.gz',import.meta.url),
  gzipSync(JSON.stringify({motorHash,horizons,gains,schools,tests:Object.fromEntries(Object.entries(tests).map(([k,b])=>[k,{scenes:b.rows.map(r=>r.s),data:b.data}]))})));
