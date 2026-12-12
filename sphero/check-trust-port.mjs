import assert from 'node:assert/strict';
import {controllers} from '../docs/bolt/light-trust-weights.js';
import {replay} from '../docs/bolt/light-loop.js';
import {evidence,trust} from '../docs/bolt/light-trust.js';

const zero=x=>Array.isArray(x)?x.map(zero):0;
const muted=replay({seed:251},'trust',undefined,zero(controllers[0])).path;
assert(muted.some(f=>f.nomination>=0));
assert(muted.every(f=>f.match===undefined&&f.error===f.before));
const incident=replay({seed:1609,scene:'outage'}).path;
assert.equal(incident[119].nomination,13);
assert.equal(incident[119].decision.use,false);
assert.equal(incident[211].decision.use,true);

// Keep nominations and estimated poses fixed. Vary only the resolution of
// the two strips used by the trust network, keeping the endpoints aligned.
function strip(path,end,n){
  return Array.from({length:n},(_,i)=>{
    const t=i===n-1?11:i===0?0:11*(i+.1*Math.sin(i+end))/(n-1);
    const j=Math.floor(t),a=path[end-11+j].reading,b=path[end-11+Math.min(j+1,11)].reading;
    const turn=b.yaw-a.yaw;
    return {step:a.step+(t-j)*(b.step-a.step),lux:a.lux+(t-j)*(b.lux-a.lux),
      yaw:a.yaw+(t-j)*Math.atan2(Math.sin(turn),Math.cos(turn))};
  });
}
const sizes=[1,6,12,24,36];
for(const model of controllers){
  let total=0;
  const stats=sizes.map(n=>({n,used:0,far:0,same:0}));
  for(const scene of ['steady','detour','outage'])for(let seed=500;seed<508;seed++){
    const path=replay({scene,seed},'trust',undefined,model).path;
    path.forEach((f,i)=>{
      const id=f.nomination;
      if(!(id>=0))return;
      total++;
      const p=path[i-1],s=path[id],heading=f.reading.yaw+p.bias;
      const gap=Math.hypot(s.fixed[0]-p.fixed[0]-f.reading.step*Math.cos(heading),
        s.fixed[1]-p.fixed[1]-f.reading.step*Math.sin(heading));
      const a=s.reading.yaw-heading,turn=Math.atan2(Math.sin(a),Math.cos(a));
      const far=Math.hypot(s.pos[0]-f.pos[0],s.pos[1]-f.pos[1])>.4;
      for(const row of stats){
        const {n}=row;
        const {use}=trust(evidence(strip(path,id,n),strip(path,i,n),gap,turn),model);
        row.used+=use;
        row.far+=use&&far;
        row.same+=use===f.decision.use;
      }
    });
  }
  console.log(total,JSON.stringify(stats));
}
