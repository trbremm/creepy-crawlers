import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import twin from '../docs/bolt/twin.js';
import { fingerprint, limit, scenes, rollout } from './first-entry-rollout.mjs';

const original=fingerprint();
const exam=scenes(915271,96);
const objectives=['speed','placement','joint'];
const mean=(rows,key)=>rows.reduce((s,r)=>s+r[key],0)/rows.length;

function evaluate(scene,{near,far,urgency}) {
  // The field can respond to remaining range and elapsed pursuit time.
  // The evaluator alone sees the actual first crossing and subsequent error.
  const row=rollout(scene,(_,range,time)=>{
    const mix=Math.min(1,range/0.5);
    return near*(1-mix)+far*mix+urgency*Math.min(1,time/3);
  },15);
  const hit=row.status==='hit';
  const seconds=(hit?row.entry:limit)*twin.dt;
  const speed=hit?Math.exp(-seconds/3):0;
  const placement=hit?Math.exp(-((row.rms/0.07)**2)):0;
  return {status:row.status,seconds,rms:row.rms,speed,placement,joint:speed*placement};
}
const schools=[];
for(const seed of [11,23,47]) {
  const train=scenes(seed,24);
  const candidates=[];
  for(const near of [0.5,1,2,4]) for(const far of [1,2,4]) for(const urgency of [0,1]) {
    const policy={near,far,urgency};
    const rows=train.map(s=>evaluate(s,policy));
    candidates.push({policy,...Object.fromEntries(objectives.map(k=>[k,mean(rows,k)]))});
  }
  const arms={};
  for(const key of objectives){
    const best=candidates.reduce((a,b)=>a[key]>=b[key]?a:b);
    const rows=exam.map(s=>evaluate(s,best.policy));
    const hits=rows.filter(r=>r.status==='hit');
    arms[key]={policy:best.policy,rows,summary:{hits:hits.length,seconds:mean(rows,'seconds'),
      rmsCm:hits.length?100*mean(hits,'rms'):null,joint:mean(rows,'joint')}};
    console.log(seed,key,JSON.stringify(arms[key].summary),JSON.stringify(best.policy));
  }
  schools.push({seed,candidates,arms});
}
assert.equal(fingerprint(),original);
writeFileSync(new URL('./results/bolt-arrival-satisfaction.json.gz',import.meta.url),
  gzipSync(JSON.stringify({motorHash:original,exam,schools})));
