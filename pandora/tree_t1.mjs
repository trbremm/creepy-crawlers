import {createInterface} from 'node:readline';
import net from 'node:net';
import assert from 'node:assert/strict';
import {createTwin} from '../docs/sphero/twin.mjs';
import {create} from '../volumes/extrapolator.mjs';
let attempts=0;
globalThis.fetch=net.Socket.prototype.connect=()=>{attempts++;throw Error('offline');};
const lines=createInterface({input:process.stdin})[Symbol.asyncIterator]();
async function receive(){return JSON.parse((await lines.next()).value);}
const {board,seed,cut,ticks}=await receive();
const world=createTwin({parameters:{width:.30,height:.18,accelerationNoise:.01,velocityNoise:.001},
  seed,start:[.15,.09]});
let h=create(board),signal=null,other;
const rows=[];
for(let t=0;t<ticks;t++){
  const {acceleration}=world.observe();
  if(t===ticks/2){
    other=h;
    h=create(board,JSON.parse(JSON.stringify(h.save())));
  }
  const decision=h.sense(acceleration,false,signal);
  if(other)assert.deepEqual(decision,other.sense(acceleration,false,signal));
  const [x,y]=decision.request;
  const allowed={speed:Math.min(.65,Math.hypot(x,y)),heading:Math.atan2(y,x)};
  const delivered=[Math.cos(allowed.heading)*allowed.speed,Math.sin(allowed.heading)*allowed.speed];
  signal=null;
  if(t%board.tree.period===0){
    const future=h.rollout(delivered);
    console.log(JSON.stringify({t,forecast:future.at(-1).forecast}));
    const answer=await receive();
    if(!cut)signal=answer.signal;
  }
  const forecast=h.commit(delivered);
  if(other){
    assert.deepEqual(forecast,other.commit(delivered));
    if(t===ticks/2+30){assert.deepEqual(h.save(),other.save());other=null;}
  }
  const after=world.interval(allowed,{},4);
  assert.deepEqual(after.command,allowed);
  rows.push({t,acceleration,...decision,allowed,delivered,forecast,next:after.acceleration,position:after.position});
}
console.log(JSON.stringify({attempts,rows}));
