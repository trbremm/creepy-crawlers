import {project} from '../docs/kraken/questions.mjs';
import {writeFileSync,mkdirSync} from 'node:fs';
import {g,stream,regulator} from './phase_stream.mjs';
function test(seed){
  const tape=stream(seed,0),sync=regulator(seed,false),spread=regulator(seed,true);
  const mean=[0,1].map(k=>sync.slice(0,512).reduce((a,v)=>a+v[k]/512,0));
  const slow=[.01,.01];
  const smoothed=sync.map(v=>v.map((x,k)=>slow[k]+=(x-slow[k])/48));
  const result={};
  for(const mode of ['local','sync','spread','swap','constant','stale','matched','smooth']){
    const l={},loss=[0,0],base=[0,0];
    let last=[0,0];
    tape.forEach(({x,target},t)=>{
      const error=target.map((v,k)=>v-last[k]);
      if(t>=2112)for(let k=0;k<2;k++){
        loss[k]+=error[k]**2;base[k]+=target[k]**2;
      }
      const tune=mode==='local'||t<512?null:mode==='constant'?mean:mode==='spread'?spread[t]:
        mode==='matched'?sync[t+1]:mode==='smooth'?smoothed[t]:mode==='swap'?sync[t].slice().reverse():mode==='stale'?sync[t-32]:sync[t];
      last=project(l,g,x,error,{freeze:t>=2048},tune);
    });
    result[mode]=loss.map((v,k)=>Math.sqrt(v/base[k]));
  }
  return result;
}
const results=[7,19,53].map(test);
for(const mode in results[0])console.log(mode,[0,1].map(k=>results.reduce((a,r)=>a+r[mode][k]/3,0)));
mkdirSync('kraken/results/interference-v1',{recursive:true});
writeFileSync('kraken/results/interference-v1/tuner.json',JSON.stringify(results,null,2)+'\n');
