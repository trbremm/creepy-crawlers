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
  const body=r.ball, queue=r.queue;
  if(mode.includes('H')){
    r.respawn(body.pos);
    r.ball=body;
    // Give the newly initialized observer the current moving pose.
    r.observations=r.observations.map(()=>({pos:body.pos.slice(),th:body.th,
      velocity:mode.includes('B')?[0,0]:body.velocity.slice(),yawRate:mode.includes('B')?0:body.yawRate}));
    r.queue=queue;
  }
  if(mode.includes('B')){
    body.velocity=[0,0];body.rim=[0,0];body.yawRate=0;body.motors=[0,0];
  }
  if(mode.includes('Q'))r.queue=queue.map(()=>[0,0]);
  let left=false,n=0;
  while(n<750&&!r.index){r.step([tap]);n++;left ||= distance()>0.10;}
  return {fork,first:!!r.index&&!left,hit:!!r.index,seconds:n*twin.dt};
}
const modes=['normal','H','Q','HQ','B','BH','BQ','BHQ'];
const rows=[];
for(const seed of [76123,51283]){
  const random=randomStream(seed);
  for(let i=0;i<96;i++){
    const tap=[.16+1.68*random(),.16+1.18*random()];
    const arms=Object.fromEntries(modes.map(k=>[k,trial(tap,k)]));
    for(const arm of Object.values(arms))assert.deepEqual(arm.fork,arms.normal.fork);
    rows.push({seed,tap,...arms});
  }
}
for(const k of modes){
  const times=rows.map(r=>r[k].seconds).sort((a,b)=>a-b);
  console.log(k,rows.filter(r=>r[k].first).length,rows.filter(r=>r[k].hit).length,(times[95]+times[96])/2);
}
writeFileSync(new URL('./results/bolt-arrival-state.json',import.meta.url),JSON.stringify(rows));
