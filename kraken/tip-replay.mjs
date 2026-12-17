// Clamp both outgoing streams. Is there any remaining source preference?
import {readFileSync,writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,Cortex} from '../docs/kraken/free.js';
import {nodes} from './touch-donors.mjs';
const json=p=>JSON.parse(readFileSync(p));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes);
const {rises}=json('kraken/results/relative-phase.json')[0];
const states=[],senses=[];
for(let t=0;t<rises[6]+10;t++){
  if(t>=rises[0])states[t]=structuredClone(sea.brain.lobes);
  sea.step();
  senses[t]=sea.last;
}
sea.close();
const send=[4,6],report={pairs:0,maxField:0,maxMotor:0};
for(let b=0;b<6;b++){
  const start=rises[b],period=rises[b+1]-start;
  for(let j=0;j<period;j++){
    const t=start+j;
    if(send.some(i=>senses[t].touch[i][7]))continue;
    for(const q of [0,1,-1]){
      const history=[q,-q].map(x=>start+(j+period+x*Math.round(period/4))%period);
      const pair=send.map(source=>{
        const c=new Cortex(nodes);
        c.lobes=structuredClone(states[t]);
        const field=[],motor=[];
        for(let n=0;n<10;n++){
          send.forEach((i,k)=>{
            const msg=states[history[k]+n][i].history[0].slice();
            if(!n&&i===source)msg[7]+=.001;
            c.lobes[i].history[0]=msg;
          });
          const cmd=c.step(senses[t+n]);
          field.push(...c.lobes[5].history[0]);
          motor.push(...cmd.torque[5]);
        }
        return {field,motor};
      });
      const peak=k=>Math.max(...pair[0][k].map((v,i)=>Math.abs(v-pair[1][k][i])));
      report.pairs++;
      report.maxField=Math.max(report.maxField,peak('field'));
      report.maxMotor=Math.max(report.maxMotor,peak('motor'));
    }
  }
}
console.log(report);
assert(report.maxField<1e-10&&report.maxMotor<1e-10);
writeFileSync('kraken/results/tip-replay.json',JSON.stringify(report)+'\n');
