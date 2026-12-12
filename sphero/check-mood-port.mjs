import {apartment,replay} from '../docs/bolt/light-loop.js';
import {compareStrip} from '../docs/bolt/mood-strip.js';
import {score} from '../docs/bolt/light-mood.js';
import {starts} from '../docs/bolt/mood-weights.js';
import assert from 'node:assert/strict';

const training=apartment({seed:410001,scene:'day',drift:0}).path.map(f=>f.reading);
for(const {params,probe} of starts)for(let end=11;end<=100;end++){
  const x=compareStrip(training,end,training.slice(101,113)).x;
  assert(Math.abs(score(x,params)-probe[end-11])<.001);
}
console.log('Torch parity on 3 x 90 scores');

// Change the sample density inside each 12-step history while keeping
// distance per original tick, endpoints, and the set of addresses fixed.
function strip(obs,end,n){
  return Array.from({length:n},(_,i)=>{
    const t=i===n-1?11:i===0?0:11*(i+.05*Math.sin(13*i+end))/(n-1);
    const j=Math.floor(t),a=obs[end-11+j],b=obs[end-11+Math.min(11,j+1)];
    const yaw=b.yaw-a.yaw;
    return {yaw:a.yaw+(t-j)*Math.atan2(Math.sin(yaw),Math.cos(yaw)),
      step:a.step+(t-j)*(b.step-a.step),lux:a.lux+(t-j)*(b.lux-a.lux)};
  });
}
for(const n of [6,12,24,36]){
  const stats=starts.map(()=>({near:0,far:0,silent:0}));
  for(let seed=570001;seed<=570008;seed++){
    const path=apartment({seed,scene:'day'}).path;
    const obs=path.map(f=>f.reading);
    const survey=Array.from({length:90},(_,j)=>strip(obs,j+11,n));
    for(let i=112;i<=200;i++){
      const query=strip(obs,i,n);
      const features=survey.map(s=>compareStrip(s,n-1,query).x);
      starts.forEach(({params},k)=>{
        const logits=features.map(x=>score(x,params));
        const best=Math.max(...logits);
        const j=logits.indexOf(best)+11;
        const d=Math.hypot(path[j].pos[0]-path[i].pos[0],path[j].pos[1]-path[i].pos[1]);
        stats[k][best<=0?'silent':d>.4?'far':'near']++;
      });
    }
  }
  console.log(n,JSON.stringify(stats));
}
for(const drift of [0,6,12,24,30])for(const mode of ['trust','mood']){
  const frames=Array.from({length:8},(_,i)=>replay({seed:600001+i,scene:'day',drift},mode).path.slice(101,201)).flat();
  const cm=frames.map(f=>f.error*100).sort((a,b)=>a-b);
  console.log('drift',drift,mode,((cm[399]+cm[400])/2).toFixed(2),frames.filter(f=>f.alias).length);
}
const p=replay({seed:220174,scene:'day'},'mood').path;
for(const i of [2,16]){
  const dark=replay({seed:310001+181*i,scene:'dark'},'mood',undefined,undefined,2);
  assert(dark.path.slice(101,201).every(f=>f.match===undefined));
}
assert(!p[187].alias);
for(const i of [112,150,187,189,212,250]){
  const f=p[i];
  console.log(i,f.feeling.action,f.nomination,f.match,Math.round(f.error*100));
}
