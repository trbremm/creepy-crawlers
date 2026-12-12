// Both experts may be run by the teacher. At inference only the selected one runs.
import {apartment} from '../docs/bolt/light-loop.js';
import {recognize} from '../docs/bolt/light-place.js';
import {search} from '../docs/bolt/light-mood.js';
import {starts} from '../docs/bolt/mood-weights.js';
import {scratch} from '../docs/bolt/mood-memory.js';
import {logits} from '../docs/bolt/mood-policy.js';
import {readFileSync} from 'node:fs';
const routers=process.argv.includes('--follow')?JSON.parse(readFileSync(0,'utf8')):null;
const scenes=['day','day','extra','diffuse','outage','steady','pace','pace','window','dark','uniform','permanent','detour'];
let state=23421;
const draw=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/2**32);
for(let r=0;r<234;r++){
  const scene=routers&&r%2===0?'day':scenes[r%scenes.length];
  const path=apartment({scene,seed:(routers?1040001:940001)+157*r,drift:[0,6,12,18,24][r%5]}).path;
  const obs=path.map(f=>f.reading),map=obs.slice(0,101),lux=map.map(s=>s.lux);
  const memory=scratch(map);
  const rows=[];
  for(let i=112;i<=300;i++){
    const walk=obs.slice(i-11,i+1),sense=memory.sense(walk);
    const rel=search(map,walk,starts[0].params);
    const raw=recognize(lux,walk.map(w=>w.lux));
    const ids=[raw,rel.index],conf=[Number(raw>=0),rel.confidence];
    const candidates=ids.map((id,k)=>id>=0?memory.inspect(walk,id,k===0,conf[k]):null);
    const errors=ids.map(id=>id<0?10:Math.hypot(path[i].pos[0]-path[id].pos[0],path[i].pos[1]-path[id].pos[1]));
    rows.push([sense,candidates.map(c=>c?.x??null),errors]);
    // Expose successful, failed and skipped histories without the teacher's answer.
    if(routers){
      const votes=logits(sense,routers[r%routers.length]);
      const k=votes.indexOf(Math.max(...votes));
      if(k<2)memory.remember(candidates[k],!k,conf[k]);
    }else if(draw()<.8){
      const k=draw()<.5?0:1;
      memory.remember(candidates[k],!k,conf[k]);
    }
  }
  console.log(JSON.stringify(rows));
}
