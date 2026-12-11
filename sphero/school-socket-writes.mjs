import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
import {fingerprint} from './first-entry-rollout.mjs';
import {race,horizon} from './socket-race.mjs';
import {randomStream} from '../docs/bolt/recall/experience.js';

const before=fingerprint();
const keys=['slowTime','fastTime','slowGain','fastGain'];
const events=['fromLaunch','ordinary','stop','shove'];
const initial={slowTime:.07,fastTime:.07,slowGain:.65,fastGain:.65};
const hand={slowTime:horizon,fastTime:horizon,slowGain:1,fastGain:1};
function scene(random,event){
  return {tap:[.16+1.68*random(),.16+1.18*random()],side:random()<.5?-1:1,event};
}
function run(s,policy){
  const row=race(s.tap,s.side,s.event,'sparseDirection',policy,false);
  assert.ok(row,'No matched fork');
  return row;
}
const reward=r=>r.hit*Math.exp(-r.time/4)*(.5+.5*r.first);
function alter(policy,key,logStep){
  const time=key.endsWith('Time');
  const value=policy[key]*Math.exp(logStep);
  return {...policy,[key]:Math.max(time?.02:.2,Math.min(time?.42:2.5,value))};
}
function train(seed){
  const random=randomStream(seed),trace=[];
  let policy={...initial};
  for(let n=0;n<80;n++){
    const key=keys[n%keys.length],step=n<48?.26:.15;
    const minus=alter(policy,key,-step),plus=alter(policy,key,step);
    let delta=0;
    for(const event of events){
      const s=scene(random,event);
      const a=run(s,minus),b=run(s,plus);
      assert.deepEqual(a.fork,b.fork);
      delta+=reward(b)-reward(a);
    }
    policy=alter(policy,key,step*.65*Math.tanh(5*delta));
    trace.push({key,delta,policy});
  }
  return {seed,policy,trace};
}
const schools=[11,23,47].map(seed=>{
  const school=train(seed);console.log('trained',seed,school.policy);return school;
});
const random=randomStream(903751);
const exam=Array.from({length:48},()=> {
  const common=scene(random,'fromLaunch');
  return events.map(event=>({...common,event}));
}).flat();
const cache=new Map();
function evaluate(policy){
  const id=JSON.stringify(policy);
  if(!cache.has(id))cache.set(id,exam.map(s=>run(s,policy)));
  return cache.get(id);
}
function summary(rows){
  const sum=f=>rows.reduce((a,r)=>a+f(r),0);
  return {n:rows.length,hits:sum(r=>r.hit),first:sum(r=>r.first),walls:sum(r=>r.walls),
    seconds:sum(r=>r.time)/rows.length,reward:sum(reward)/rows.length};
}
for(const school of schools){
  const p=school.policy;
  const policies={muted:{...hand,slowGain:0,fastGain:0},initial,hand,learned:p,
    handTime:{...p,slowTime:horizon,fastTime:horizon},handStrength:{...p,slowGain:1,fastGain:1},
    equalProduct:{slowTime:p.slowTime*.5,fastTime:p.fastTime*.5,slowGain:p.slowGain*2,fastGain:p.fastGain*2}};
  school.exam={};
  for(const [name,policy] of Object.entries(policies)){
    const rows=evaluate(policy);
    for(let i=0;i<rows.length;i++)assert.deepEqual(rows[i].fork,evaluate(hand)[i].fork);
    school.exam[name]={all:summary(rows),byEvent:Object.fromEntries(events.map(event=>
      [event,summary(rows.filter((_,i)=>exam[i].event===event))]))};
  }
  console.log(school.seed,JSON.stringify(Object.fromEntries(Object.entries(school.exam).map(([k,v])=>[k,v.all]))));
}
assert.equal(fingerprint(),before);
writeFileSync(new URL('./results/bolt-socket-school.json.gz',import.meta.url),
  gzipSync(JSON.stringify({before,horizon,exam,schools,rows:Object.fromEntries(cache)})));
