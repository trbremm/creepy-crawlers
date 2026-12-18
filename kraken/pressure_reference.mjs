// Reproduce Gauss 790571140, gauss/moire_flow.mjs against the serializable geometry.
// Continuous drive. Keep the same junction alive throughout each run.
import assert from 'node:assert/strict';
import {chambers} from '../docs/kraken/power_cells.mjs';

const n=128,tau=2*Math.PI;
function run(kind,k,amp,phase=0){
  const cell=chambers({kind},.18);
  let volumes=[1,1,1];
  const values=[];
  for(let t=0;t<10*n;t++){
    const a=amp*(1+Math.cos(7*tau*t/n)), b=amp*(1+Math.cos(k*tau*t/n+phase));
    const pressure=[1+a-volumes[0],1+b-volumes[1],1-volumes[2]];
    volumes=cell.step(pressure);
    if(t>=9*n) values.push(42*(1-volumes[2]));
  }
  function at(f){
    const c=values.reduce((s,v,t)=>s+v*Math.cos(f*tau*t/n),0)*2/n;
    const d=values.reduce((s,v,t)=>s-v*Math.sin(f*tau*t/n),0)*2/n;
    return {c,d,amplitude:Math.hypot(c,d)};
  }
  return {beat:at(k-7),one:at(1),left:at(7),right:at(k),sum:at(k+7)};
}
const scores=[];
for(const k of [8,10]){
  const live=run('junction',k,.11),reverse=run('junction',k,.11,Math.PI);
  const straight=run('straight',k,.11),half=run('junction',k,.055);
  assert.ok(straight.beat.amplitude<1e-10);
  assert.ok(live.beat.amplitude>1e-6);
  assert.ok(Math.hypot(live.beat.c+reverse.beat.c,live.beat.d+reverse.beat.d)<1e-6);
  if(k===10) assert.ok(live.one.amplitude<live.beat.amplitude*.01);
  scores.push({k,live,reverse,straight,half});
}
console.log(JSON.stringify(scores,null,2));
