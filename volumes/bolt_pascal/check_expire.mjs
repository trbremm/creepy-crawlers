import fs from 'node:fs';
import {save} from './local_port.mjs';
import {sim} from './expire.mjs';
import assert from 'node:assert/strict';
const data=JSON.parse(fs.readFileSync(new URL('./results/expire.json',import.meta.url)));
const old=JSON.parse(fs.readFileSync(new URL('./results/retry_push.json',import.meta.url)));
const report=[];
for(const fresh of [false,true]){
 const fixtures=data.filter(r=>r.fresh===fresh);
 const eligible=fixtures.filter(r=>r.drop.local.stops[0].slots[0].request);
 const collisions=eligible.filter(r=>JSON.stringify(r.drop.local.seen)===JSON.stringify(r.lost.local.seen));
 const info={fresh,eligible:eligible.length,collisions:collisions.map(r=>r.opts),n:fixtures.length};
 console.log(fresh,eligible.length,info.collisions.map(x=>[x.world,x.floor]));
 for(const r of fixtures){
  for(const channel of ['reject','drop','lost']){
   const {local,expire,explicit,latch}=r[channel];
   assert.deepEqual(local.stops[0],expire.stops[0]);
   assert.equal(expire.stale.length,0);
   assert.deepEqual(explicit.stops[0],channel==='reject'?latch.stops[0]:{...expire.stops[0],slots:expire.stops[0].slots.map(({charge,...s})=>s)});
   if(!fresh&&channel!=='reject'){
    const ref=old.find(q=>q.fault===channel&&q.opts.floor===r.opts.floor&&q.opts.world===r.opts.world);
    for(const [i,{final,...s}] of local.stops.entries())assert.deepEqual(s,ref.local.stops[i]);
   }
  }
 }
 for(const r of collisions){
  assert.notEqual(r.drop.local.stops[0].slots[0].sent,r.lost.local.stops[0].slots[0].sent);
  for(const arm of ['local','expire','explicit','latch']){
   assert.deepEqual(r.drop[arm].seen,r.lost[arm].seen);
   assert.equal(r.drop[arm].stops[0].slots[1].request,r.lost[arm].stops[0].slots[1].request);
  }
 }
 const n=f=>fixtures.filter(f).length;
 info.second=['local','expire'].map(k=>n(r=>r.drop[k].stops[1].slots[0].sent));
 console.log('second',info.second);
 for(const channel of ['reject','drop','lost']){
  const a=eligible.map(r=>r[channel]);
  const count=f=>a.filter(r=>f(r.expire.stops[0],r.latch.stops[0])).length;
  const mean=f=>a.reduce((z,r)=>z+f(r.expire.stops[0],r.latch.stops[0]),0)/a.length;
  info[channel]={delivered:a.filter(r=>r.latch.stops[0].slots[1].sent).length,explicit:a.filter(r=>r.explicit.stops[0].slots[1].sent).length,
   noRetrySuccess:count(s=>s.final<0),retrySuccess:count((s,t)=>t.final<0),saved:count((s,t)=>s.final>=0&&t.final<0),lost:count((s,t)=>s.final<0&&t.final>=0),
   further:count((s,t)=>s.final>t.final),mm:mean((s,t)=>(s.final-t.final)*1000),travelSaved:mean((s,t)=>s.travel-t.travel),
   wrong:a.reduce((z,r)=>z+r.latch.stops[0].slots[1].wrong,0)};
  console.log(channel,info[channel]);
 }
 report.push(info);
}
save(process.argv[2],report);

