import {Runner} from '../docs/bolt/recall/course.js';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import {randomStream} from '../docs/bolt/recall/experience.js';
import {targetTolerance} from '../docs/bolt/recall/target.js';
import {centerMotor} from '../docs/bolt/recall/center-motor.js';
const base=models.find(m=>m.seed===11&&m.recurrent&&m.relief);
function exam(scale,reach,seed,count){
  const weights=centerMotor(base,scale,reach), random=randomStream(seed);
  let hits=0,ticks=0,worst=0;
  for(let i=0;i<count;i++){
    const goal=[.16+1.68*random(),.16+1.18*random()];
    const r=new Runner({...twin,...sensors,...motors,weights},true);
    r.ball.th=random()*Math.PI*2;
    for(let n=0;n<750&&!r.index;n++)r.step([goal]);
    if(r.index){
      const error=Math.hypot(r.ball.pos[0]-goal[0],r.ball.pos[1]-goal[1]);
      if(error>targetTolerance)throw Error('Premature arrival');
      hits++;worst=Math.max(worst,error);
    }
    ticks+=Math.round(r.time/twin.dt);
  }
  return {scale,reach,hits,ticks,worst};
}
const train=[1,4,6,8,12,16].flatMap(k=>[.04,.08,.16,.32].map(reach=>exam(k,reach,933,24)));
train.sort((a,b)=>b.hits-a.hits||a.ticks-b.ticks);
console.log(train.slice(0,4));
console.log('unseen',exam(train[0].scale,train[0].reach,19317,96));
console.log('fresh confirmation',exam(train[0].scale,train[0].reach,732849,96));
