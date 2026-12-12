// Teacher only. True distances supply the correct survey address or silence.
import {apartment} from '../docs/bolt/light-loop.js';
import {compareStrip} from '../docs/bolt/mood-strip.js';
import {once} from 'node:events';

const scenes=['day','day','day','diffuse','extra','permanent','outage','dark','uniform','steady','window','detour','pace'];
const records=Buffer.alloc(24*(90*8+1)*4);
for(let r=0;r<520;r++){
  const scene=scenes[r%scenes.length];
  const {path}=apartment({seed:410001+137*r,scene,drift:[0,6,12,18,24,30][r%6]});
  const obs=path.map(f=>f.reading);
  let byte=0;
  const put=x=>{records.writeFloatLE(x,byte);byte+=4;};
  for(let t=0;t<24;t++){
    const i=112+(17*t+31*r)%189,walk=obs.slice(i-11,i+1);
    let best=.18,label=0;
    for(let end=11;end<=100;end++){
      const d=Math.hypot(path[end].pos[0]-path[i].pos[0],path[end].pos[1]-path[i].pos[1]);
      if(d<best){best=d;label=end-10;}
      for(const value of compareStrip(obs,end,walk).x)put(value);
    }
    put(path[i].dark||scene==='uniform'?0:label);
  }
  if(!process.stdout.write(Buffer.from(records)))await once(process.stdout,'drain');
}
