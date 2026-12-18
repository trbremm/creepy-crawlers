// Follow-up after seeing the six-sample minimum. Neither a metronome
// nor any selected period is connected to the simulated controller.
import {readFileSync} from 'node:fs';
import {relay} from '../volumes/compass-cord.mjs';
const g=JSON.parse(readFileSync(0,'utf8'));
function test(period,lag,amplitude=1,split=false){
  const field=relay(g,g.cord.motor,undefined,{split});
  const run=[];
  for(let i=0;i<720;i++){
    const u=j=>amplitude*Math.sin(j*2*Math.PI/period);
    const {near}=field.step([[u(i),0],[.4*u(i-lag),0]]);
    if(i>=360)run.push(near.map(x=>x[0]));
  }
  const mean=f=>run.reduce((a,[x,y])=>a+f(x,y),0)/run.length;
  const a=Math.sqrt(mean(x=>x*x)),b=Math.sqrt(mean((x,y)=>y*y));
  return {period,lag,amplitude,split,a,b,imbalance:Math.abs(a-b)/(a+b),
    correlation:mean((x,y)=>x*y)/(a*b)};
}
console.log(JSON.stringify([
  ...[5.5,6,6.5].flatMap(p=>[-1,0,1].map(lag=>test(p,lag))),
  ...[.25,.5,1,1.5].flatMap(a=>[test(6,0,a),test(6,0,a,true)])]));
