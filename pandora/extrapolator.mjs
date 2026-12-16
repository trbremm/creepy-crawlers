import {readFileSync} from 'node:fs';
import net from 'node:net';
import assert from 'node:assert/strict';
import {createTwin} from '../docs/sphero/twin.mjs';
import {create,predictor} from '../volumes/extrapolator.mjs';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
const {board,seed,cut,ticks,resume}=JSON.parse(readFileSync(0,'utf8'));
if(resume){
  const h=create(board,resume.checkpoint);
  for(const row of resume.rows){
    const state=h.sense(row.acceleration,cut);
    for(const k of Object.keys(state))assert.deepEqual(state[k],row[k]);
    assert.deepEqual(h.commit(row.delivered),row.forecast);
  }
  console.log(JSON.stringify({attempts,continued:resume.rows.length}));
  process.exit(0);
}
const dimensions={width:.30,height:.18};
const world=createTwin({parameters:{...dimensions,accelerationNoise:.01,velocityNoise:.001},
  seed,start:[.15,.09]});
const zero=[0,0];
const command=([x,y])=>({speed:Math.min(.65,Math.hypot(x,y)),heading:Math.atan2(y,x)});
function vector({speed,heading}){return [Math.cos(heading)*speed,Math.sin(heading)*speed];}
// Only the independent evaluator can create alternate physical futures.
function evaluate(pose,action){
  const copy=createTwin({parameters:dimensions,start:pose.position,velocity:pose.velocity});
  return copy.interval(command(action),{},4).acceleration;
}
const sensory=predictor(board);
let h=create(board),original,checkpoint;
const rows=[],branches=[];
for(let t=0;t<ticks;t++){
  if(t===ticks/2){
    checkpoint=JSON.parse(JSON.stringify(h.save()));
    original=h;
    h=create(board,checkpoint);
  }
  const {acceleration}=world.observe();
  const decision=h.sense(acceleration,cut);
  const {request,estimate}=decision;
  if(original)assert.deepEqual(decision,original.sense(acceleration,cut));
  sensory.learn(acceleration);
  const blind=sensory.predict(acceleration,estimate,zero,true);
  const allowed=command(request),delivered=vector(allowed);
  if(t>=500&&t%10===0){
    const choices=[delivered,zero,delivered.map(v=>-v)];
    const imagined=choices.map(a=>h.imagine(a));
    const pose=world.snapshot().robot;
    const actual=choices.map(a=>evaluate(pose,a));
    branches.push({t,choices,imagined,actual});
  }
  const forecast=h.commit(delivered);
  if(original){
    assert.deepEqual(forecast,original.commit(delivered));
    if(t===ticks/2+63){assert.deepEqual(h.save(),original.save());original=null;}
  }
  const after=world.interval(allowed,{},4);
  assert.deepEqual(vector(after.command),delivered);
  rows.push({t,acceleration,...decision,allowed,delivered,forecast,blind,
             next:after.acceleration,position:after.position});
}
console.log(JSON.stringify({attempts,rows,branches,checkpoint}));
