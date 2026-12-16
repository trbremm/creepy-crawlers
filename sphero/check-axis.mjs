import assert from 'node:assert/strict';
import {trial, ring} from './axis-fixtures.mjs';
import {heldOut} from './energy-pace-fixtures.mjs';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';
import {forwardProjection} from '../docs/bolt/recall/target.js';
import {start} from '../docs/bolt/recall/course.js';

const axis=makeAxis(records);
const nearest=(p,g)=>forwardProjection(p,g)<0;
const swapped=makeAxis(records.map(([x,v,a,b])=>[x,v,b,a]));
const fresh=[...ring(.207,203,8),...ring(.247,211,-7),...ring(.254,223,12)];
const moving=fresh.flatMap(f=>[-.12,.12].map(speed=>({...f,speed})));
let changed=0, motion=0;
for(const {course:[goal]} of fresh){
  const choose=speed=>{
    const pose={pos:start,th:-Math.PI/2,velocity:[0,-speed]};
    assert.notEqual(axis(pose,goal),swapped(pose,goal));
    assert.equal(axis(pose,goal),axis(pose,[1-goal[0],goal[1]]));
    return axis(pose,goal);
  };
  if(choose(0)!==nearest({pos:start,th:-Math.PI/2},goal))changed++;
  if(choose(.12)!==choose(-.12))motion++;
}
console.log({changed,motion});
assert.ok(motion>0);
for(const [name,fixtures] of Object.entries({fresh,moving,courses:heldOut})){
  const totals=[null,nearest,axis].map(policy=>{
    const rows=fixtures.map(f=>trial(f,policy));
    return Object.fromEntries(['targets','hits','seconds','yaw','drive'].map(key=>
      [key,+rows.reduce((s,row)=>s+row[key],0).toFixed(3)]));
  });
  console.log(name,totals);
  assert.ok(totals[2].targets>=totals[0].targets && totals[2].hits<=totals[0].hits);
  if(name==='fresh')assert.ok(totals[2].yaw<totals[0].yaw);
}
