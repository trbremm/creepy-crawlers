import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import motors from '../docs/bolt/motor-volume.js';
import models from '../docs/bolt/motor-volume-weights.js';
import {Runner} from '../docs/bolt/recall/course.js';
import {centerMotor} from '../docs/bolt/recall/center-motor.js';
import {randomStream} from '../docs/bolt/recall/experience.js';
import {fingerprint} from './first-entry-rollout.mjs';

const weights=centerMotor(models.find(v=>v.seed===11&&v.recurrent&&v.relief));
const ports={...twin,...sensors,...motors,weights};
const dt=twin.dt,limit=1,hash=fingerprint();
const range=(p,q)=>Math.hypot(q[0]-p[0],q[1]-p[1]);
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
function median(a){
  const n=a.length,s=a.slice().sort((x,y)=>x-y);
  assert.ok(n);
  return (s[Math.floor((n-1)/2)]+s[Math.floor(n/2)])/2;
}
function prefix(f){
  const r=new Runner(ports,true);
  for(let n=0;n<750&&!r.index&&range(r.ball.pos,f.start)>.22;n++)r.step([f.start]);
  if(r.index||range(r.ball.pos,f.start)>.22)return null;
  if(f.shove){
    const a=Math.atan2(r.ball.velocity[1],r.ball.velocity[0])+Math.PI/2;
    for(const v of [r.ball.velocity,r.ball.rim]){
      v[0]+=.31*f.side*Math.cos(a);v[1]+=.31*f.side*Math.sin(a);
    }
  }
  for(let n=0;n<5;n++)r.step([f.start]);
  return r.index||r.hits?null:r;
}
// Read exactly the point and delayed pose that enter LiveRecall on this tick.
function perception(pose,point){
  const x=point[0]-pose.pos[0],y=point[1]-pose.pos[1],d=Math.hypot(x,y);
  return {d,bearing:Math.atan2(y,x)-pose.th,closing:(pose.velocity[0]*x+pose.velocity[1]*y)/d};
}
function follow(r,point){
  const cue=perception(r.observations[0],point);
  let prev=cue.d,elapsed=0;
  // While running, the next item at the head of the observation queue is
  // next tick's available perception. Drain already acquired poses at arrival.
  function read(p){
    elapsed++;
    const d=range(p.pos,point);
    const kind=d<=.04?'enter':d>prev+1e-5?'recede':null;
    prev=d;
    return kind?{cue,time:elapsed*dt,kind}:null;
  }
  while(!r.index&&elapsed<Math.round(limit/dt)){
    r.step([point]);
    const event=read(r.observations[0]);if(event)return event;
  }
  if(r.index)for(const p of r.observations.slice(1)){
    if(elapsed>=Math.round(limit/dt))break;
    const event=read(p);if(event)return event;
  }
  return {cue,time:limit,kind:'timeout'};
}
function pairs(seed,count){
  const rand=randomStream(seed),rows=[];
  let attempts=0;
  while(rows.length<count){
    assert.ok(++attempts<count*30);
    const f={start:[.16+1.68*rand(),.16+1.18*rand()],side:rand()<.5?-1:1,shove:rows.length%2===1};
    const r=prefix(f);if(!r)continue;
    const p=r.observations[0];
    if(Math.hypot(...p.velocity)<.12)continue;
    const a=Math.atan2(p.velocity[1],p.velocity[0])+(rand()-.5)*Math.PI/5;
    const points=[.06+.04*rand(),.11+.04*rand()].map(d=>[p.pos[0]+d*Math.cos(a),p.pos[1]+d*Math.sin(a)]);
    if(points.some(([x,y])=>x<.09||x>1.91||y<.09||y>1.41))continue;
    const other=prefix(f);
    for(const property of ['ball','queue','observations','command'])
      assert.deepEqual(r[property],other[property]);
    assert.deepEqual(r.recall.motor.state,other.recall.motor.state);
    const near=follow(r,points[0]),far=follow(other,points[1]);
    assert.ok(Math.abs(near.cue.bearing-far.cue.bearing)<1e-12);
    assert.ok(Math.abs(near.cue.closing-far.cue.closing)<1e-12);
    rows.push({f,near,far});
  }
  return {rows,attempts};
}
const ordered=rows=>mean(rows.map(p=>Number(p.near.time<p.far.time)));
const flatten=rows=>rows.flatMap(p=>[p.near,p.far]);
const bin=d=>Math.max(0,Math.min(3,Math.floor((d-.06)/.025)));
function fit(rows){
  const data=flatten(rows);
  return {constant:median(data.map(r=>r.time)),bins:[0,1,2,3].map(i=>median(data.filter(r=>bin(r.cue.d)===i).map(r=>r.time)))};
}
function score(rows,model,method,swap){
  const errors=[],correct=[];
  for(const [i,p] of rows.entries()){
    const pair=[p.near,p.far];
    const predictions=pair.map((r,j)=>{
      if(method==='constant')return model.constant;
      if(method==='geometry')return Math.min(limit,Math.max(0,(r.cue.d-.04)/r.cue.closing));
      const cue=method==='shuffle'&&swap[i]?pair[1-j].cue:r.cue;
      return model.bins[bin(cue.d)];
    });
    errors.push(...pair.map((r,j)=>Math.abs(r.time-predictions[j])));
    correct.push(Number((predictions[1]-predictions[0])*(p.far.time-p.near.time)>0));
  }
  return {maeMs:1000*mean(errors),order:mean(correct)};
}
const training=[611,823,1047].map(seed=>{
  const sample=pairs(seed,32);return {seed,...sample,order:ordered(sample.rows)};
});
const identifiable=training.every(s=>s.order>=.75);
console.log('training order',training.map(s=>s.order));
const result={hash,identifiable,training};
if(identifiable){
  const exam=pairs(741113,96),rng=randomStream(493);
  const swap=exam.rows.map((_,i)=>i%2===0);
  for(let i=swap.length-1;i>0;i--){const j=Math.floor(rng()*(i+1));[swap[i],swap[j]]=[swap[j],swap[i]];}
  result.exam=exam;result.examOrder=ordered(exam.rows);
  result.schools=training.map(s=>{
    const model=fit(s.rows);
    const scores=Object.fromEntries(['range','constant','shuffle','geometry'].map(k=>[k,score(exam.rows,model,k,swap)]));
    console.log(s.seed,model,scores);
    return {seed:s.seed,model,scores,pass:scores.range.order>=.75&&
      scores.range.maeMs<=.8*Math.min(scores.constant.maeMs,scores.shuffle.maeMs)};
  });
  result.keep=result.schools.every(s=>s.pass);
  console.log('keep',result.keep,'timeout',flatten(exam.rows).filter(r=>r.kind==='timeout').length);
}
assert.equal(hash,fingerprint());
writeFileSync(new URL('./results/bolt-early-late-range.json.gz',import.meta.url),gzipSync(JSON.stringify(result)));
