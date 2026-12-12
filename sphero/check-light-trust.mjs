import {replay} from '../docs/bolt/light-loop.js';
import {controllers} from '../docs/bolt/light-trust-weights.js';
import assert from 'node:assert/strict';
const fresh=process.argv.includes('--fresh');
const seeds=Array.from({length:fresh?48:8},(_,i)=>fresh?170001+157*i:11+i);
function median(xs){
  xs.sort((a,b)=>a-b);
  return (xs[xs.length/2-1]+xs[xs.length/2])/2;
}
const error=(p,key='error')=>100*median(p.slice(-100).map(f=>f[key]));
const rows=[];
for(const [i,model] of [null,...controllers].entries()){
  const scenes={};
  for(const scene of ['steady','detour','outage','uniform','pace']){
    const paths=seeds.map(seed=>replay({seed,scene},model?'trust':'learned',undefined,model).path);
    const hits=paths.flat().filter(f=>f.match!==undefined);
    const pass=k=>median(paths.flatMap(p=>p.filter(f=>f.pass===k).map(f=>100*f.error)));
    scenes[scene]={mid:+pass(1).toFixed(2),last:+pass(2).toFixed(2),
      wins:paths.filter(p=>error(p)<error(p,'before')).length,hits:hits.length,
      far:hits.filter(f=>f.alias).length,midFar:hits.filter(f=>f.alias&&f.pass===1).length};
    console.log(i?40+i:'hand',scene,JSON.stringify(scenes[scene]));
  }
  rows.push(scenes);
}
const [hand,...learned]=rows;
for(const s of learned){
  const pass=s.steady.last<=hand.steady.last+2&&s.steady.wins>=seeds.length*.875&&
    s.detour.far<hand.detour.far&&s.outage.far<hand.outage.far&&s.uniform.hits===0;
  console.log('passed',pass);
  if(fresh)assert(pass);
}
