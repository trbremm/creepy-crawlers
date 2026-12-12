import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import {Runner} from '../docs/bolt/recall/course.js';
import {centerMotor} from '../docs/bolt/recall/center-motor.js';
import {randomStream} from '../docs/bolt/recall/experience.js';

const ports={...twin,...sensors,...motors,weights:centerMotor(models.find(v=>v.seed===11&&v.recurrent&&v.relief))};
function trial(tap,mode){
  const r=new Runner(ports,true);
  r.calibrate=true;
  const distance=()=>Math.hypot(r.ball.pos[0]-tap[0],r.ball.pos[1]-tap[1]);
  for(let n=0;n<750 && distance()>0.10;n++)r.step([tap]);
  if(distance()>0.10)return null;
  const fork=[r.time,...r.ball.pos,r.ball.th,...r.ball.velocity,...r.tuner.response];
  if(mode==='cold'){
    const {pos,th}=r.ball;
    r.respawn(pos);
    r.ball.th=th;
    for(const obs of r.observations)obs.th=th;
  }
  if(mode==='brake'){
    const pose=r.observations[0];
    const power=-160*Math.sign(pose.velocity[0]*Math.cos(pose.th)+pose.velocity[1]*Math.sin(pose.th));
    const pursuit=r.recall.motor.step.bind(r.recall.motor);
    let ticks=0;
    r.recall.motor.step=(...args)=>{
      const command=pursuit(...args);
      return ticks++<5?[power,power]:command;
    };
  }
  let ticks=0,left=false,speedAt180ms=null;
  for(;ticks<750 && !r.index;ticks++){
    r.step([tap]);left ||= distance()>0.10;
    if(ticks===8)speedAt180ms=r.ball.speed;
  }
  return {fork,first:!!r.index&&!left,hit:!!r.index,seconds:ticks*twin.dt,speedAt180ms};
}
const rows=[];
for(const seed of [76123,51283]){
  const random=randomStream(seed);
  const set=[];
  for(let i=0;i<96;i++){
    const tap=[.16+1.68*random(),.16+1.18*random()];
    const arms=Object.fromEntries(['normal','brake','cold'].map(k=>[k,trial(tap,k)]));
    if(!arms.normal){assert.equal(arms.brake,null);assert.equal(arms.cold,null);}
    else for(const arm of Object.values(arms))assert.deepEqual(arm.fork,arms.normal.fork);
    set.push({seed,tap,...arms});
  }
  rows.push(...set);
  const matched=set.filter(r=>r.normal);
  const median=values=>{const s=values.sort((a,b)=>a-b);return (s[Math.floor((s.length-1)/2)]+s[Math.floor(s.length/2)])/2;};
  for(const k of ['normal','brake','cold']){
    console.log(seed,k,matched.length,matched.filter(r=>r[k].first).length,matched.filter(r=>r[k].hit).length,
      median(matched.map(r=>r[k].seconds)),matched.reduce((s,r)=>s+r[k].seconds,0)/matched.length);
  }
  const moving=matched.filter(r=>r.normal.speedAt180ms!==null&&r.brake.speedAt180ms!==null);
  console.log('speed at 180 ms, paired',moving.length,...['normal','brake'].map(k=>median(moving.map(r=>r[k].speedAt180ms))));
}
writeFileSync(new URL('./results/bolt-brake-cold.json',import.meta.url),JSON.stringify(rows));
