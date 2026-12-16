// Same planar body as the pulse bench. No Bluetooth or device dependencies.
import {createTwin} from '../docs/sphero/twin.mjs';
const [units, ms, rollingDrag] = process.argv.slice(2).map(Number);
if (!(Number.isInteger(units) && units>=0 && units<=30 && [100,200,300].includes(ms)
      && [0.24,2.4].includes(rollingDrag))) throw Error('Invalid experiment');
const world = createTwin({start:[5,5],parameters:{width:10,height:10,observeEvery:1,rollingDrag}});
const frames = [];
for(let i=0;i<=400;i++){
  if(i%20===0){
    const {position,velocity}=world.observe();
    frames.push({t:i/200, position, velocity, radius_mm:1000*Math.hypot(position[0]-5,position[1]-5),
                 speed_mm_s:1000*Math.hypot(...velocity)});
  }
  world.step({speed:i*5<ms?units/200:0,heading:0});
}
console.log(JSON.stringify(frames));
