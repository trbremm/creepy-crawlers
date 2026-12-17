// node kraken/tip-pairing.mjs
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {nodes} from './touch-donors.mjs';
const json=p=>JSON.parse(readFileSync(p));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes);
const {rises}=json('kraken/results/relative-phase.json')[0];
const snapshots=[],senses=[],jets=[],rows=[];
const send=[4,6], saved=JSON.stringify(nodes);
for(let t=0;t<rises[6]+10;t++){
  if(t>=rises[0])snapshots[t]=sea.save();
  sea.step();
  senses[t]=sea.last;
  jets[t]=sea.cmd.jet;
}
// Compare a second signal at the same or a different segment.
for(let t=rises[0];t<rises[6];t++){
  if(send.some(i=>senses[t].touch[i][6]||senses[t].touch[i][7]))continue;
  for(const a of [7,6])for(const b of [7,6]){
    const [none,left,right,both]=[0,1,2,3].map(mask=>{
      const c=new Cortex(nodes);
      c.lobes=structuredClone(snapshots[t].lobes);
      const touch=senses[t].touch.map(v=>v.slice());
      if(mask&1)touch[4][a]=1;
      if(mask&2)touch[6][b]=1;
      return Array.from({length:10},(_,i)=>c.step(i?senses[t+i]:{...senses[t],touch}).torque[5]).flat();
    });
    const dist=(x,y)=>Math.hypot(...x.map((v,i)=>v-y[i]))/Math.sqrt(x.length);
    rows.push({t,a,b,solo:[dist(left,none),dist(right,none)],
      paired:[dist(both,right),dist(both,left)],combined:dist(both,none)});
  }
}
sea.close();
assert.equal(JSON.stringify(nodes),saved);
for(const a of [7,6])for(const b of [7,6]){
  const set=rows.filter(r=>r.a===a&&r.b===b);
  const mean=f=>set.reduce((s,r)=>s+f(r),0)/set.length;
  console.log(a,b,set.length,...[0,1].map(i=>mean(r=>r.paired[i]/r.solo[i])),mean(r=>r.combined));
}
writeFileSync('kraken/results/tip-pairing.json',JSON.stringify(rows)+'\n');
