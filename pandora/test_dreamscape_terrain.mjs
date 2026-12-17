import {test} from 'node:test';
import assert from 'node:assert/strict';
import {terrainTwin} from './dreamscape_terrain.mjs';
import {packet} from './dreamscape_health.mjs';
import {level} from '../docs/sphero/spatial.mjs';

const options={parameters:{width:.30,height:.23,observeEvery:20},start:[.15,.115]};
const dry={height:level,friction:()=>.32};
const push={speed:.021,heading:0},idle={speed:0,heading:0};
const force={surfaceDrag:0,surfaceAcceleration:[0,0]};
const next=(t,c=push)=>t.interval(c,force,20);
test('still level and a push on dry ground',()=>{
  const t=terrainTwin(options,null,dry);
  assert.deepEqual(next(t,idle).imu,{accelerometer:[0,0,1],gyroscope:[0,0,0]});
  const s=next(t);
  assert(s.velocity[0]>0);
  assert(Math.abs(s.omega[1]*t.config.radius-s.velocity[0])<1e-12);
  assert.equal(s.imu.accelerometer[2],1);
  assert.equal(t.metrics.slipping,0);
});
test('downhill reversal, free spin on ice and wall impulse',()=>{
  for(const sign of [-1,1]){
    const s=next(terrainTwin(options,null,{...dry,height:([x])=>sign*.01*x}),idle);
    assert(sign*s.velocity[0]<0);
    assert(s.imu.accelerometer[2]<1);
  }
  const ice=next(terrainTwin(options,null,{height:level,friction:()=>0}));
  assert.equal(ice.velocity[0],0);
  assert(ice.omega[1]>next(terrainTwin(options,null,dry)).omega[1]);
  const t=terrainTwin({...options,start:[.2639,.11],velocity:[.04,0]},null,dry);
  const hit=next(t);
  assert(t.metrics.contacts>0&&hit.acceleration[0]<0&&hit.position[0]<=.264);
});
test('relief survives restart and only the sensor contract crosses',()=>{
  const t=terrainTwin(options),a=next(t);
  assert.notEqual(a.imu.accelerometer[2],1);
  assert.notEqual(a.imu.gyroscope[2],0);
  const restored=terrainTwin({...options,start:a.position,velocity:a.velocity},JSON.parse(JSON.stringify(a)));
  const b=next(t),c=next(restored);
  for(const k of ['velocity','position','omega','imu'])assert.deepEqual(c[k],b[k]);
  const p=packet(a,.1,35,[.021,0],.036,null);
  assert.deepEqual(Object.keys(p).sort(),['light','ports','t','velocity']);
  assert.deepEqual(Object.keys(p.ports).sort(),['acceleration','accelerometer','applied_roll','gyroscope','ir','speed','velocity']);
  assert.deepEqual(p.ports.accelerometer,a.imu.accelerometer);
  assert.deepEqual(p.ports.gyroscope,a.imu.gyroscope);
  assert.throws(()=>packet({...a,imu:{}},.1,35,[.021,0],.036,null));
});
