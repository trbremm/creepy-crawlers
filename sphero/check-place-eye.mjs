import assert from 'node:assert/strict';
import twin from '../docs/bolt/twin.js';
import sensors from '../docs/bolt/sensors.js';
import {experiment} from '../docs/bolt/moving-eye.js';

function signature(index,seed,heading,offset=0,shift=0){
  const angle=index*Math.PI/4;
  const lamp=[1+shift,.75];
  const start=[lamp[0]+.44*Math.cos(angle),lamp[1]+.44*Math.sin(angle)];
  const r=experiment(twin,sensors,{lamp,start,seed,heading,offset});
  let lux;
  while(!r.done&&!r.pilot.scans.length){
    r.step();
    if(lux===undefined&&r.pilot.samples.length===6)
      lux=r.pilot.samples.reduce((a,b)=>a+b)/6;
  }
  assert(!r.ball.hitWall);
  return {lux,bearing:r.pilot.scans[0].bearing};
}

function match(bank,query,feature){
  if(query[feature]==null)return -1;
  const delta=v=>feature==='lux'?Math.abs(v):1-Math.cos(v);
  const errors=bank.map(row=>row[feature]==null?Infinity:delta(row[feature]-query[feature]));
  return errors.indexOf(Math.min(...errors));
}
const bank=Array.from({length:8},(_,i)=>signature(i,41+97*i,-1.2));
const scores={lux:0,bearing:0,rotated:0,alias:0};
for(const [j,seed] of [337,657,997].entries())for(let i=0;i<8;i++){
  const args=[i,seed+i*89,[.5,1.8,-2.5][j]];
  const q=signature(...args);
  for(const key of ['lux','bearing'])scores[key]+=Number(match(bank,q,key)===i);
  scores.rotated+=Number(match(bank,signature(...args,45),'bearing')===i);
  const alias=signature(...args,0,.2);
  assert(Math.abs(q.lux-alias.lux)<1e-8&&Math.abs(q.bearing-alias.bearing)<1e-8);
  scores.alias+=Number(match(bank,q,'bearing')===match(bank,alias,'bearing'));
}
console.log('Out of 24',scores);
assert(scores.bearing>scores.lux&&scores.alias===24);
