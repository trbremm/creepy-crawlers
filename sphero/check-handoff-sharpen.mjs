import {Disk} from './shear-disk.mjs';
import {randomStream} from '../docs/bolt/recall/experience.js';
import {writeFileSync} from 'node:fs';

function exam(pitch,power,seed,count){
  const random=randomStream(seed),disk=new Disk(pitch,.24);
  let worst=0,passed=0,spread=0;
  for(let i=0;i<count;i++){
    const angle=random()*2*Math.PI,length=.035+.045*random(),steps=18+Math.floor(25*random());
    const start=[(random()-.5)*.014,(random()-.5)*.014];
    const delta=[Math.cos(angle)*length/steps,Math.sin(angle)*length/steps];
    let field=disk.patch(...start),maxError=0;
    for(const direction of [1,-1])for(let t=1;t<=steps;t++){
      field=disk.transfer(field,...delta.map(v=>direction*v));
      if(power!==1){
        let sum=0;
        for(const [k,v] of field){const w=v**power;field.set(k,w);sum+=w;}
        for(const [k,v] of field)field.set(k,v/sum);
      }
      const at=disk.read(field),index=direction===1?t:steps-t;
      maxError=Math.max(maxError,Math.hypot(at.x-start[0]-index*delta[0],at.y-start[1]-index*delta[1]));
    }
    const last=disk.read(field);
    passed+=Number(maxError<.003 && last.center>.5);
    spread+=last.spread;worst=Math.max(worst,maxError);
  }
  return {pitch,power,passed,count,worstCm:100*worst,spreadCm:100*spread/count};
}
const results=[];
for(const pitch of [.003,.006,.012])for(const power of [1,1.05,1.15,1.4]){
  results.push(exam(pitch,power,19031,24));
}
console.table(results);
writeFileSync(new URL('./results/bolt-handoff-sharpen.json',import.meta.url),JSON.stringify(results,null,2));
