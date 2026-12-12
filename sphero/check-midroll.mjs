import assert from 'node:assert/strict';
import {trial} from './axis-fixtures.mjs';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';
const axis=makeAxis(records);
function test(seed,kind,side,balance,tick){
  let count=0, label, error=0, delay, start;
  const r=trial({seed,balance,course:[[.5,.28]],observe(p,t){
    if(t===tick){
      start=p.ball.pos[0];
      if(kind)p.disturb(kind,side);
    }
    if(t>tick && t<=tick+50){
      const b=p.ball;
      error+=kind==='slip'?b.slip:kind==='brush'?Math.abs(b.yawRate):Math.abs(b.pos[0]-start);
      if(p.midroll.count && !delay){delay=t-tick;label=p.midroll.label;}
    }
    count=p.midroll.count;
  }},axis);
  return {count,label,error,delay,arrived:r.targets};
}
const labels={slip:'Regain grip',brush:'Counter-turn',nudge:'Rebalance'};
for(const kind of ['slip','brush','nudge',null]){
  let count=0, better=0, on=0, off=0;
  for(const seed of [11,23,47])for(const tick of [55,78])for(const side of (kind==='slip'||!kind?[1]:[-1,1])){
    const a=test(seed,kind,side,true,tick), b=test(seed,kind,side,false,tick);
    count++;
    if(a.error<b.error)better++;
    on+=a.error;
    off+=b.error;
    assert.equal(a.arrived,1);
    assert.equal(b.arrived,1);
    assert.equal(a.count,kind?1:0);
    if(kind){
      assert.equal(a.label,labels[kind]);
      assert.ok(a.delay<=6);
    }
  }
  console.log({kind,count,better,on,off});
  assert.ok(kind?on<off:on===off);
}
