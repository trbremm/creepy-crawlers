import {replay} from '../docs/bolt/light-loop.js';
import assert from 'node:assert/strict';
const seeds=Array.from({length:48},(_,i)=>220001+173*i);
const median=xs=>{
  xs.sort((a,b)=>a-b);
  return (xs[xs.length/2-1]+xs[xs.length/2])/2;
};
const cm=(frames,key)=>+(100*median(frames.map(f=>f[key]))).toFixed(1);
const base=seeds.map(seed=>replay({seed}).path);
for(const scene of ['steady','outage','day','diffuse','dark','window','extra','permanent']){
  const paths=seeds.map((seed,i)=>{
    const p=scene==='steady'?base[i]:replay({seed,scene}).path;
    p.forEach((f,j)=>{
      assert.equal(f.before,base[i][j].before);
      if(!f.pass||f.pass===2&&scene!=='permanent')
        assert.equal(f.reading.lux,base[i][j].reading.lux);
    });
    return p;
  });
  for(const pass of [1,2]){
    const groups=paths.map(p=>p.filter(f=>f.pass===pass)),all=groups.flat();
    const used=f=>f.match!==undefined;
    const active=groups.filter(g=>g.some(used));
    const hits=all.filter(used);
    if(pass===1&&scene==='dark')assert.equal(hits.length,0);
    if(pass===2&&scene!=='permanent')assert.equal(active.length,seeds.length);
    console.log(scene,pass,JSON.stringify({drift:cm(all,'before'),error:cm(all,'error'),
      guesses:all.filter(f=>f.nomination>=0).length,hits:hits.length,
      far:hits.filter(f=>f.alias).length,active:active.length,
      first:active.length?Math.min(...active.map(g=>g.findIndex(used)+1)):null,
      wins:groups.filter(g=>median(g.map(f=>f.error))<median(g.map(f=>f.before))).length}));
  }
}
