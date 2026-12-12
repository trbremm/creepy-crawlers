import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {randomStream} from '../docs/bolt/recall/experience.js';
import {race} from './socket-race.mjs';
const modes=['muted','centroid','direct','sparse','sparseDirection','reversed'];
const results=[];
for(const seed of [111,283,763,954,913,821]){
  const random=randomStream(seed);
  for(let n=0;n<32;n++){
    const tap=[.16+1.68*random(),.16+1.18*random()],side=random()<.5?-1:1;
    for(const event of (seed>800?['fromLaunch']:['ordinary','stop','shove'])){
      const arms={};
      for(const mode of modes){
        const row=race(tap,side,event,mode);
        if(!row){assert.ok(!arms.muted);break;}
        if(arms.muted)assert.deepEqual(row.fork,arms.muted.fork);
        arms[mode]=row;
      }
      if(arms.muted)results.push({seed,tap,event,arms});
    }
  }
}
for(const event of ['ordinary','stop','shove','fromLaunch']){
  const rows=results.filter(r=>r.event===event);
  console.log(event,rows.length);
  for(const mode of modes){
    const sum=k=>rows.reduce((s,r)=>s+r.arms[mode][k],0);
    console.log(mode,sum('first'),sum('hit'),sum('walls'),(sum('time')/rows.length).toFixed(3));
  }
}
writeFileSync(new URL('./results/bolt-direct-motor-sockets.json',import.meta.url),JSON.stringify(results));
