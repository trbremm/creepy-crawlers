import {writeFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import {Runner,onIce} from '../docs/bolt/recall/course.js';
import {centerMotor} from '../docs/bolt/recall/center-motor.js';
import {randomStream} from '../docs/bolt/recall/experience.js';
import {Disk} from './shear-disk.mjs';

const ports={...twin,...sensors,...motors,weights:centerMotor(models.find(v=>v.seed===11&&v.recurrent&&v.relief))};
const frame=([x,y],th)=>[x*Math.cos(th)+y*Math.sin(th),-x*Math.sin(th)+y*Math.cos(th)];
const error=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1];
function encounters(seed,n){
  const random=randomStream(seed),rows=[];
  for(let i=0;i<n;i++){
    const tap=[.18+1.64*random(),.18+1.14*random()],r=new Runner(ports,true);
    r.calibrate=true;
    // Sample one moving approach per world, at varying ranges.
    const range=.07+.14*random();
    for(let t=0;t<750 && !r.index;t++){
      if(t>=5&&error(r.ball.pos,tap)<=range)break;
      r.step([tap]);
    }
    if(r.index||r.ball.hitWall||error(r.ball.pos,tap)>range)continue;
    const obs=r.observations[0],v=frame(obs.velocity,obs.th);
    const clone=r.ball.copy();
    for(const pulse of r.queue){
      clone.floor=onIce(clone.pos)?twin.floors.slick:twin.floors.nominal;
      clone.step(...pulse);
    }
    if(clone.hitWall)continue;
    const displacement=frame(clone.pos.map((v,k)=>v-obs.pos[k]),obs.th);
    rows.push({v,displacement});
  }
  return rows;
}
function fit(rows){
  return rows.reduce((a,r)=>a+dot(r.v,r.displacement),0)/rows.reduce((a,r)=>a+dot(r.v,r.v),0);
}
const disk=new Disk(),calibration=[11,23,47].map(seed=>fit(encounters(seed,64)));
const horizon=calibration.reduce((a,b)=>a+b)/3;
const test=encounters(91623,192);
// Exactly the same hidden targets for every incoming motion, fixed to the
// delayed pose. Truth and all readouts use that same frame (no yaw extrapolator).
const targets=[];
for(let x=-.09;x<=.0901;x+=.015)for(let y=-.06;y<=.0601;y+=.015)targets.push([x,y]);
function forecast(mode,face=disk){
  let sse=0,tp=0,tn=0,p=0,n=0,side=0,lateral=0,total=0;
  for(const {v,displacement} of test)for(const t of targets){
    const expected=t.map((value,i)=>value-displacement[i]);
    const k=mode==='reverse'?-horizon:mode==='fixed'?0:mode==='arithmetic'?.14:horizon;
    let xy,hit;
    if(mode==='arithmetic'){
      xy=t.map((value,i)=>value-k*v[i]);hit=Math.hypot(...xy)<=.018;
    }else{
      const socket=face.read(face.transfer(face.patch(...t),-k*v[0],-k*v[1]));
      xy=[socket.x,socket.y];hit=socket.center>=.5;
    }
    sse+=error(xy,expected)**2;total++;
    if(Math.hypot(...expected)<=.018){p++;tp+=hit;}else{n++;tn+=!hit;}
    if(Math.abs(expected[1])>.003){lateral++;side+=Math.sign(xy[1])===Math.sign(expected[1]);}
  }
  return {rmseCm:100*Math.sqrt(sse/total),sensitivity:tp/p,specificity:tn/n,balanced:(tp/p+tn/n)/2,side:side/lateral,positive:p,total};
}
const forecasts=Object.fromEntries(['fixed','shear','reverse','arithmetic'].map(k=>[k,forecast(k)]));
console.log('forecast',test.length,calibration,forecasts);
function handoff(h,settles,clocked){
  const d=new Disk(h),start=[.012,0];let field=d.patch(...start);
  const samples=[];
  for(const [speed,ticks] of [[.13,20],[0,20],[-.13,20]]){
    for(let i=0;i<ticks;i++)for(let j=0;j<settles;j++)
      if(!clocked||j===0)field=d.transfer(field,speed*.02,0);
    samples.push(d.read(field));
  }
  return samples;
}
const handoffs=[];
for(const h of [.003,.006,.012])for(const settles of [1,2]){
  for(const clocked of [true,false])handoffs.push({h,settles,clocked,samples:handoff(h,settles,clocked)});
}
console.log('handoff',handoffs.filter(r=>r.h===.006).map(r=>[r.settles,r.clocked,r.samples.map(s=>[s.x,s.spread,s.center])]));
const density=[.012,.006,.003].map(h=>({h,...forecast('shear',new Disk(h))}));
function race(tap,mode){
  const r=new Runner(ports,true);r.calibrate=true;
  const face=new Disk(.006,3),motor=r.recall.motor,step=motor.step.bind(motor);
  let previous=null;
  motor.step=(pose,goal,prev)=>{
    const target=frame(tap.map((v,i)=>v-pose.pos[i]),pose.th);
    const fromSamples=previous?pose.pos.map((v,i)=>(v-previous[i])/twin.dt):[0,0];
    previous=pose.pos.slice();
    const v=frame(mode==='sampled'?fromSamples:pose.velocity,pose.th);
    const k=mode==='fixed'?0:mode==='reverse'?-horizon:horizon;
    if(mode==='direct')return step(pose,goal.map((g,i)=>g-k*pose.velocity[i]),prev);
    const projected=face.read(face.transfer(face.patch(...target),-k*v[0],-k*v[1]));
    const correction=frame([projected.x-target[0],projected.y-target[1]],-pose.th);
    return step(pose,goal.map((g,i)=>g+correction[i]),prev);
  };
  let entered=false,exited=false;
  for(let n=0;n<750&&!r.index;n++){
    const d=error(tap,r.ball.pos);
    if(d<=.10)entered=true;
    if(entered&&d>.10)exited=true;
    r.step([tap]);
  }
  return {hit:r.index,first:Number(r.index&&!exited),walls:r.hits,time:r.time};
}
function liveExam(seed){
  const rng=randomStream(seed);
  const scenes=Array.from({length:192},()=>[.16+1.68*rng(),.16+1.18*rng()]);
  const report={};
  for(const mode of ['fixed','shear','reverse','sampled','direct']){
    const rows=scenes.map(t=>race(t,mode));
    report[mode]=Object.fromEntries(['hit','first','walls','time'].map(k=>[k,rows.reduce((s,r)=>s+r[k],0)/(k==='time'?rows.length:1)]));
  }
  return report;
}
const live=liveExam(31601),confirmation=liveExam(912347);
console.log('fresh',confirmation);
console.log('live',live,'density',density.map(d=>[d.h,d.sensitivity]));
assert.ok(forecasts.shear.rmseCm<forecasts.fixed.rmseCm && forecasts.fixed.rmseCm<forecasts.reverse.rmseCm);
for(const trial of [live,confirmation]){
  assert.ok(trial.shear.first>trial.fixed.first && trial.sampled.first>trial.fixed.first);
  assert.equal(trial.direct.first,trial.shear.first);
}
for(const {clocked,samples} of handoffs){
  if(clocked)assert.ok(Math.abs(samples[0].x-.064)<1e-6);
  assert.ok(Math.abs(samples[1].x-samples[0].x)<1e-9);
  if(clocked)assert.ok(Math.abs(samples[2].x-.012)<1e-6);
}
const result={calibration,horizon,worlds:test.length,forecasts,handoffs,density,live,confirmation};
writeFileSync(new URL('./results/bolt-shear-disk.json',import.meta.url),JSON.stringify(result,null,2));
