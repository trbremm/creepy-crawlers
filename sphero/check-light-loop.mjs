import {replay} from '../docs/bolt/light-loop.js';
import assert from 'node:assert/strict';
function median(xs){
  xs.sort((a,b)=>a-b);
  return (xs[Math.floor(xs.length/2)]+xs[Math.floor((xs.length-1)/2)])/2;
}
const fresh=process.argv.includes('--fresh');
const seeds=Array.from({length:fresh?24:8},(_,i)=>fresh?251+97*i:11+i);
for(const scene of ['steady','outage','detour','pace','uniform'])for(const mode of ['single','strict','trail']){
  const paths=seeds.map(seed=>replay({seed,scene},mode).path);
  const rows=paths.flat();
  const last=rows.filter(v=>v.pass===2),middle=rows.filter(v=>v.pass===1);
  const cm=(xs,key)=>Math.round(100*median(xs.map(v=>v[key])));
  const matched=xs=>xs.filter(v=>v.match!==undefined).length;
  console.log(scene,mode,'mid',cm(middle,'before'),cm(middle,'error'),'last',cm(last,'before'),cm(last,'error'),
    'matches',matched(middle),matched(last),'false',rows.filter(v=>v.alias).length,
    'wins',paths.filter(p=>median(p.slice(-100).map(v=>v.before))>median(p.slice(-100).map(v=>v.error))).length);
  assert(rows.filter(v=>v.pass===0).every(v=>v.before===v.error));
  if(scene==='uniform'&&mode==='trail')assert(rows.every(v=>v.match===undefined&&v.error===v.before));
  if(scene==='steady'&&mode==='trail')assert(cm(last,'error')<cm(last,'before'));
}
