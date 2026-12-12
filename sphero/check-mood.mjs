import {replay} from '../docs/bolt/light-loop.js';
import assert from 'node:assert/strict';
const fresh=process.argv.includes('--fresh');
const seeds=Array.from({length:fresh?32:8},(_,i)=>fresh?710001+197*i:11+i);
const median=xs=>{
  xs.sort((a,b)=>a-b);
  return +((xs[xs.length/2-1]+xs[xs.length/2])*50).toFixed(2);
};
const scenes=['day','diffuse','steady','dark','uniform','extra','cloud','outage','detour','pace','window','permanent'];
const tests=[['trust',0],['mood',0],['mood',1],['mood',2],['relative',0],['instant',0],['reactive',0]];
const table=[];
for(const [mode,start] of tests){
  const row={};
  for(const scene of scenes){
    const paths=seeds.map(seed=>replay({seed,scene},mode,undefined,undefined,start).path);
    const all=paths.flat(),mid=all.filter(f=>f.pass===1);
    const errors=p=>median(p.map(f=>f.error));
    const hits=mid.filter(f=>f.match!==undefined);
    row[scene]={cm:errors(mid),far:hits.filter(f=>f.alias).length,hits:hits.length,
      calls:mid.reduce((a,f)=>a+(f.feeling?.calls??Number(f.nomination!==undefined)),0)/paths.length,
      switches:paths.reduce((sum,p)=>sum+p.filter((f,i)=>i>112&&i<=200&&f.feeling?.action!==p[i-1].feeling?.action).length,0)/paths.length,
      last:errors(all.filter(f=>f.pass===2)),lastFar:all.filter(f=>f.pass===2&&f.alias).length};
  }
  table.push(row);
  console.log(mode,start,JSON.stringify(row));
}
const [old,...models]=table;
for(const m of models.slice(0,3)){
  const ok=m.day.cm<old.day.cm&&m.diffuse.cm<old.diffuse.cm&&m.day.far<old.day.far&&
    m.dark.hits===0&&m.uniform.hits===0&&m.steady.cm<=old.steady.cm+3&&m.dark.last<35;
  console.log('passed',ok);
  if(fresh)assert(ok);
}
