import {visit,difference} from '../docs/bolt/shared-light.js';
import {predict,mean} from '../docs/bolt/shared-read.js';
import assert from 'node:assert/strict';

for(const intensity of [.25,.5,.75,1]){
  const rows=[];
  for(let seed=94001;seed<=94064;seed++){
    const [window,even,reverse]=['clean','even','reverse'].map(s=>visit(seed,0,s,intensity).rooms);
    for(let i=0;i<9;i++)for(const other of [even,reverse])
      assert(Math.abs(mean(window[i].now)-mean(other[i].now))<1e-8);
    const shifts=[window,even,reverse].map(rooms=>[0,1,2].map(k=>
      mean(predict(rooms.slice(0,8),rooms[8].first,undefined,k).shift)));
    rows.push([mean(difference(window[8])),...shifts.flat()]);
  }
  const avg=rows[0].map((_,i)=>+mean(rows.map(r=>r[i])).toFixed(2));
  const stronger=[1,2,3].map(i=>rows.filter(r=>r[i]>r[i+3]).length);
  console.log(intensity,JSON.stringify({avg,stronger}));
}
