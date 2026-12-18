// Open-loop port audit. Interventions do not model a rotating body.
import {readFileSync} from 'node:fs';
import {create} from '../volumes/bolt-value.mjs';
const {board,experience,traces}=JSON.parse(readFileSync(0,'utf8'));
const fixture=Array.from({length:160},(_,i)=>({
  t:i/10,velocity:[i%20===10 ? .2 : 0,0],
  attitude:{yaw:(i*17)%360-180,pitch:12*Math.sin(i/4),roll:8*Math.cos(i/6)},
  accelerometer:{x:0,y:0,z:1}
}));
function audit(rows){
  if(!rows.length)throw Error('Missing samples');
  const baseline=create(board,experience);
  const changes={
    yaw:s=>({...s,attitude:{...s.attitude,yaw:0}}),
    gyro:(s,i)=>({...s,gyroscope:{x:40*Math.sin(i),y:-50,z:i%2?90:-90}}),
    tilt:s=>({...s,attitude:{...s.attitude,pitch:0,roll:0}})
  };
  const variants=Object.keys(changes).map(k=>[k,create(board,experience)]);
  const stats=Object.fromEntries(variants.map(([k])=>[k,{output:0,action:0,motor:0}]));
  const headings=new Set();
  let gyro=0,yawSteps=0;
  for(const [i,s] of rows.entries()){
    if(s.gyroscope)gyro++;
    if(i&&s.attitude.yaw!==rows[i-1].attitude.yaw)yawSteps++;
    const ref=baseline.step(s);
    if(ref.speed)headings.add(ref.heading);
    for(const [k,reader] of variants){
      const out=reader.step(changes[k](s,i));
      stats[k].output+=Number(JSON.stringify(out)!==JSON.stringify(ref));
      stats[k].action+=Number(out.mind.action!==ref.mind.action);
      stats[k].motor+=Number(out.speed!==ref.speed||out.heading!==ref.heading);
    }
  }
  return {samples:rows.length,gyro,yawSteps,headings:[...headings],stats};
}
console.log(JSON.stringify(Object.fromEntries(Object.entries({fixture,...traces})
  .map(([k,rows])=>[k,audit(rows)]))));
