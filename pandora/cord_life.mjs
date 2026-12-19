import {createInterface} from 'node:readline';
import {lifetime} from '../volumes/cord-life.mjs';
let lives;
for await(const line of createInterface({input:process.stdin})){
  const q=JSON.parse(line);
  if(q.config)lives=[0,1].map(i=>lifetime(q.config,q.states?.[i]));
  const result=q.samples?lives.map((b,i)=>{
    if(!q.samples[i])return null;
    const c=b.step(q.samples[i]);
    return {speed:c.speed,heading:c.heading,ink:c.mind.ink,action:c.mind.action,
            outcomes:[c.mind.chorus.outcome,c.mind.other.chorus.outcome],vote:c.vote,leaf:c.mind.chorus.leaf};
  }):q.dream?lives.map(b=>b.dream(q.dream)):q.night?lives.map(b=>b.night(q.night)):q.save?lives.map(b=>b.save()):true;
  process.stdout.write(JSON.stringify(result)+'\n');
}
