import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea} from '../docs/kraken/free.js';
const json=file=>JSON.parse(readFileSync(new URL('../'+file+'.json',import.meta.url)));
export const nodes=json('docs/kraken/birth').nodes,N=400;
export async function donors(){
  const sea=new Sea(await load(),json('docs/tentacle/tent').xml[8],nodes);
  const old=json('kraken/results/quiet');
  for(let t=0;t<N;t++)sea.step();
  const start=sea.save(),live=[],a=[],b=[];
  for(let t=0;t<N;t++){sea.step();live.push(sea.last);}
  for(const rows of [a,b]){
    sea.restore(start);
    const step=sea.brain.step.bind(sea.brain);
    for(let t=0;t<N;t++){
      sea.brain.step=s=>{
        const {turn,angle,speed,effort}=live[t];
        const v={...s,turn,angle,speed};
        // Save effort from the original swim in both fixed backgrounds.
        rows.push({...v,effort});
        const cmd=step(rows===a?v:rows[t]);
        assert.equal(cmd.jet,old[rows===a?'motionTape':'motionEffort'].jet[t]);
        return {...cmd,torque:cmd.torque.map(row=>row.map(()=>0))};
      };
      sea.step();
    }
  }
  sea.close();
  return {lobes:start.lobes,a,b};
}
