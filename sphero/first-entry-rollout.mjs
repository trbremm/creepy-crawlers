import { createHash } from 'node:crypto';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import { LiveRecall } from '../docs/bolt/recall/live.js';

const model = models.find(m => m.recurrent && m.relief && m.seed === 11);
export const fingerprint = () => createHash('sha256').update(JSON.stringify(model)).digest('hex');

export const limit = 400;

export function scenes(seed, count) {
  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    return (seed + 0.5) / 2**32;
  }
  return Array.from({length:count}, (_, i) => {
    const angle = 2*Math.PI*random(), range = 0.22+0.45*random();
    return {goal:[1+range*Math.cos(angle), 0.75+range*Math.sin(angle)],
      heading:2*Math.PI*random(), slick:i%2 === 1, noise:Math.floor(random()*2**31)};
  });
}
export function rollout(scene, fieldGain, followTicks=0) {
  const b = new twin.RollingBall(scene.slick ? twin.floors.slick : twin.floors.nominal);
  b.pos=[1,0.75]; b.th=scene.heading;
  const snapshot = () => ({pos:b.pos.slice(), velocity:b.velocity.slice(), th:b.th, yawRate:b.yawRate});
  const observations=Array.from({length:3}, snapshot);
  const queue=Array.from({length:4}, () => [0,0]);
  const rig=new sensors.SensorRig({noisy:true,seed:scene.noise});
  const motor=new motors.MotorVolume(model,{delay:[60,80]});
  let previous=[0,0], total=0, confidence=0;
  let ticks=0, entry=null, squaredError=0, samples=0;
  const recall=new LiveRecall({step(pose, goal, last) {
    const range=Math.hypot(pose.pos[0]-scene.goal[0],pose.pos[1]-scene.goal[1]);
    const gain=fieldGain(confidence,range,ticks*twin.dt);
    const field=goal.map((g,i) => pose.pos[i]+gain*(g-pose.pos[i]));
    return motor.step(pose,field,last);
  }});
  let status='timeout';
  while(ticks < (entry === null ? limit : entry+followTicks)) {
    observations.push(snapshot());
    recall.receive(rig.capture(b));
    const [a,c]=recall.activity;
    confidence=Math.abs(a-c)/(a+c);
    total+=confidence;
    previous=recall.step(observations.shift(),scene.goal,previous);
    queue.push(previous);
    b.step(...queue.shift());
    ticks++;
    if(b.hitWall){status='wall'; break;}
    const distance=Math.hypot(...b.pos.map((v,i)=>v-scene.goal[i]));
    if(entry===null && distance<=0.105) entry=ticks;
    if(entry!==null){
      squaredError+=distance**2;
      samples++;
      if(ticks===entry+followTicks){status='hit';break;}
    }
  }
  return {status,ticks,cost:status==='hit'?ticks:limit,confidenceSum:total,entry,rms:samples ? Math.sqrt(squaredError/samples) : null};
}
