import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
import {race,horizon} from './socket-race.mjs';
import {randomStream} from '../docs/bolt/recall/experience.js';
import {fingerprint} from './first-entry-rollout.mjs';

const dt=.02,hash=fingerprint();
const grid=[0,.035,.07,horizon,.21,.28,.42,.65];
const mean=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
const receipt=r=>r.hit*Math.exp(-r.time/4)*(.5+.5*r.first);
function fixtures(seeds,n){
  return seeds.flatMap(seed=>{
    const random=randomStream(seed),scenes=[];
    for(let i=0;i<n;i++){
      const tap=[.16+1.68*random(),.16+1.18*random()],side=random()<.5?-1:1;
      for(const event of ['ordinary','shove'])scenes.push({seed,i,tap,side,event});
    }
    return scenes;
  });
}
function cue(tap,pose){
  const x=tap[0]-pose.pos[0],y=tap[1]-pose.pos[1],range=Math.hypot(x,y);
  const closing=range?(x*pose.velocity[0]+y*pose.velocity[1])/range:0;
  const eligible=range>=.06&&range<=.15&&closing>=.12;
  return {range,forecast:eligible?Math.min(1,(range-.04)/closing):null};
}
function run(s,base,adaptive=false,record=false){
  const tape=[],policy={slowTime:base,fastTime:base,slowGain:2,fastGain:2};
  let used=0;
  const row=race(s.tap,s.side,s.event,'sparseDirection',policy,false,pose=>{
    const seen=cue(s.tap,pose);
    if(seen.forecast!==null)used++;
    if(adaptive)policy.fastTime=policy.slowTime=seen.forecast??base;
    if(record)tape.push(seen);
  });
  assert.ok(row,'Failed to reach the common fork.');
  return {...row,tape,used};
}
function events(tape){
  const rows=[];let censored=0;
  for(let t=0;t<tape.length;t++){
    if(tape[t].forecast===null)continue;
    let j=t+1;
    for(;j<tape.length&&j-t<50;j++){
      if(tape[j].range<=.04||tape[j].range>tape[j-1].range+1e-5)break;
    }
    if(j-t<50&&j===tape.length){censored++;continue;}
    rows.push({truth:(j-t)*dt,estimate:tape[t].forecast});
  }
  return {rows,censored};
}
function medianTime(trials){
  const weighted=trials.flatMap(t=>t.rows.map(r=>({time:r.truth,w:1/t.rows.length}))).sort((a,b)=>a.time-b.time);
  const half=trials.filter(t=>t.rows.length).length/2;
  let mass=0;
  for(const sample of weighted){mass+=sample.w;if(mass>=half)return sample.time;}
  throw Error('Missing training perceptions');
}
function timing(trials,constant){
  const valid=trials.filter(t=>t.rows.length);
  const mae=f=>1000*mean(valid.map(t=>mean(t.rows.map(r=>Math.abs(f(r)-r.truth)))));
  return {trials:valid.length,total:trials.length,samples:valid.reduce((s,t)=>s+t.rows.length,0),
    censored:trials.reduce((s,t)=>s+t.censored,0),constantMs:mae(()=>constant),geometryMs:mae(r=>r.estimate)};
}
function movement(rows){
  const sum=k=>rows.reduce((s,r)=>s+r[k],0);
  return {n:rows.length,first:sum('first'),hits:sum('hit'),walls:sum('walls'),seconds:mean(rows.map(r=>r.time))};
}
const train=fixtures([701,853,1013],12);
const candidates=grid.map(h=>({h,score:mean(train.map(s=>receipt(run(s,h))))}));
const best=candidates.reduce((a,b)=>a.score>=b.score?a:b).h;
const perceptionConstant=medianTime(train.map(s=>events(run(s,best,false,true).tape)));
console.log('Frozen constants',best,perceptionConstant);
const trials=fixtures([23531,37781,64817],32).map(s=>{
  const {tape,...constant}=run(s,best,false,true),{tape:discard,...adaptive}=run(s,best,true);
  assert.deepEqual(constant.fork,adaptive.fork);
  return {s,constant,adaptive,perception:events(tape)};
});
const reports={};
for(const event of ['ordinary','shove']){
  const rows=trials.filter(r=>r.s.event===event);
  const constant=movement(rows.map(r=>r.constant)),adaptive=movement(rows.map(r=>r.adaptive));
  reports[event]={constant,adaptive,timing:timing(rows.map(r=>r.perception),perceptionConstant)};
}
const pooled=mean(trials.map(r=>r.adaptive.first-r.constant.first));
const deploy=pooled>=.10&&Object.values(reports).every(({constant:a,adaptive:b})=>
  b.first>=a.first&&b.hits>=a.hits&&b.walls<=a.walls&&b.seconds<=1.05*a.seconds);
console.log(JSON.stringify({reports,pooled,deploy},null,2));
assert.equal(hash,fingerprint());
writeFileSync(new URL('./results/bolt-natural-geometric-timing.json.gz',import.meta.url),
  gzipSync(JSON.stringify({hash,grid,candidates,best,perceptionConstant,trials,reports,pooled,deploy})));
