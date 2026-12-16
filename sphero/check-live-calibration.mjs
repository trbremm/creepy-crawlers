import assert from 'node:assert/strict';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import {DriveCalibration} from '../docs/bolt/recall/drive-calibration.js';
import {Runner,gates} from '../docs/bolt/recall/course.js';
import {randomStream} from '../docs/bolt/recall/experience.js';

const ports={...twin,...sensors,...motors,weights:models.find(m=>m.recurrent&&m.relief&&m.seed===11)};
function heldOut(body,response,seed){
  const ideal=new twin.RollingBall(),actual=new twin.RollingBall(),tuner=new DriveCalibration(response);
  const random=randomStream(seed);
  let error=0,command;
  for(let t=0;t<240;t++){
    if(t%20===0)command=[0,1].map(()=>Math.round((random()-0.5)*200));
    ideal.step(...command);
    actual.step(...tuner.issue(command).map((v,i)=>v*body[i]));
    assert.ok(!ideal.hitWall&&!actual.hitWall);
    error+=(actual.yawRate-ideal.yawRate)**2;
  }
  return Math.sqrt(error/240);
}
function race(body,seed,enabled,response=[1,1]){
  class Rig extends sensors.SensorRig {
    constructor(options){super({...options,seed});}
  }
  const r=new Runner({...ports,SensorRig:Rig},true,response);
  r.bodyResponse=body;r.calibrate=enabled;
  for(let t=0;t<3000 && r.index<4;t++)r.step(gates,[0,0]);
  return {response:r.tuner.response,time:r.time,hits:r.hits,gates:r.index};
}
for(const seed of [11,23,47,83,101,149])for(const body of [[0.65,1],[1,0.65],[1,1]]){
  const plain=race(body,seed,false),trained=race(body,seed,true);
  const before=heldOut(body,[1,1],9081+seed),after=heldOut(body,trained.response,9081+seed);
  if(body.includes(0.65))assert.ok(after<before*0.5);else assert.ok(after<0.015);
  console.log(JSON.stringify({seed,body,plain,trained,before,after}));
}
