import {createInterface} from 'node:readline';
import {symphony} from '../volumes/symphony.mjs';
import {pair} from '../volumes/hemispheres.mjs';

let config;
const brains=[];
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line);
  let result=true;
  const id=q.id??0,brain=brains[id];
  if(q.config)config=q.config;
  if(q.reset){
    brains[id]=q.tide?pair(config.board,config.practice,{rebid:true,offset:true,reverse:true,express:true}):
      symphony(config,q.state,q.cut);
  }else if(q.save)result=brain.save();
  else if(q.sample){
    const c=brain.step(q.sample),m=c.mind;
    if(!Number.isFinite(c.speed+c.heading))throw Error('Nonfinite output');
    result={speed:c.speed,heading:c.heading,mix:m.mix,ink:m.ink,
      velocity:m.velocity,write:m.chorus.outcome?.effectiveRate,
      leaf:m.chorus.leaf,wave:m.wave};
  }
  process.stdout.write(JSON.stringify(result)+'\n');
}
