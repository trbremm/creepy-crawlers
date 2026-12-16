// Replay one bounded roll using the existing planar twin. No hardware imports.
import {createTwin} from '../docs/sphero/twin.mjs';
const [speed, seconds, horizon, scale] = process.argv.slice(2).map(Number);
if (![speed, seconds, horizon, scale].every(Number.isFinite) ||
    !(seconds > 0 && seconds <= horizon && horizon <= 6 && speed > 0 && scale > 0))
  throw Error('Invalid pulse');
const world = createTwin({start:[5,5],parameters:{width:10,height:10,observeEvery:1}});
let peak=0;
for(let t=0;t<horizon;t+=world.config.dt){
  world.step({speed:t<seconds?speed*scale:0,heading:0});
  peak=Math.max(peak,world.observe().position[0]-5);
}
console.log(peak*1000);
