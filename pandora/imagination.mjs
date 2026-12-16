import {readFileSync} from 'node:fs';
import net from 'node:net';
import assert from 'node:assert/strict';
import {createTwin} from '../docs/sphero/twin.mjs';
import {create} from '../volumes/extrapolator.mjs';

let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
const {board,seed,ticks}=JSON.parse(readFileSync(0,'utf8'));
const dimensions={width:.30,height:.18};
const world=createTwin({parameters:{...dimensions,accelerationNoise:.01,velocityNoise:.001},
  seed,start:[.15,.09]});
const command=([x,y])=>({speed:Math.min(.65,Math.hypot(x,y)),heading:Math.atan2(y,x)});
const vector=({speed,heading})=>[Math.cos(heading)*speed,Math.sin(heading)*speed];
function evaluate(pose,branch){
  const copy=createTwin({parameters:dimensions,start:pose.position,velocity:pose.velocity});
  return branch.map(({action})=>{
    const cmd=command(action);
    assert.ok(Math.hypot(...action)<=.65);
    const {acceleration}=copy.interval(cmd,{},4);
    return {acceleration,hits:copy.contactCount('wall')};
  });
}
let h=create(board);
const lives=[],probes=[];
for(let t=0;t<ticks;t++){
  const {acceleration}=world.observe();
  const decision=h.sense(acceleration);
  const allowed=command(decision.request), delivered=vector(allowed);
  if(t>=500&&t%50===0){
    const choices=[delivered,[0,0],delivered.map(v=>-v)];
    const pose=world.snapshot().robot;
    const plans=[];
    for(const hold of [false,true]){
      for(const first of choices){
        const path=h.rollout(first,hold);
        const stale=path.map(({action})=>h.imagine(action));
        assert.deepEqual(stale[0],path[0].forecast);
        plans.push({hold,path,stale});
      }
    }
    assert.deepEqual(world.snapshot().robot,pose);
    if(t===500)assert.deepEqual(plans[0].path,h.rollout(choices[0]));
    for(const plan of plans)plan.actual=evaluate(pose,plan.path);
    probes.push({t,plans});
  }
  const forecast=h.commit(delivered);
  const after=world.interval(allowed,{},4);
  lives.push({t,acceleration,...decision,allowed,delivered,forecast,next:after.acceleration,position:after.position});
  if(t+1===ticks/2)h=create(board,JSON.parse(JSON.stringify(h.save())));
}
console.log(JSON.stringify({lives,probes,attempts}));
