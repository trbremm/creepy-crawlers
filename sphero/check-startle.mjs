import assert from 'node:assert/strict';
import {Startle} from '../docs/bolt/recall/startle.js';
import habit from '../docs/habit/ring.js';
import engine from '../docs/habit/engine.js';
import {trial} from './axis-fixtures.mjs';
import {makeAxis} from '../docs/bolt/recall/axis.js';
import records from '../docs/bolt/recall/axis-weights.js';
const fresh=()=>new Startle(engine,habit);
const axis=makeAxis(records);
const m=fresh();
function pulse(turn){
  m.request([0,0],0,turn);
  for(let t=0;t<30;t++)m.step();
  return m.last.strength;
}
const repeats=Array.from({length:10},()=>pulse(1));
const opposite=pulse(-1);
for(let t=0;t<400;t++)m.step();
const rested=pulse(1);
console.log({first:repeats[0],tenth:repeats[9],opposite,rested});
assert.ok(repeats[9]<.3*repeats[0] && opposite>.8*repeats[0] && rested>2*repeats[9]);
m.clear();
assert.equal(pulse(1),repeats[0]);

for(const seed of [11,23,47])for(const kind of ['slip','brush','nudge']){
  const memory=fresh(), muted=fresh();
  function approach(selfMemory,balance,disturb){
    const trace=[];
    const result=trial({seed,selfMemory,balance,course:[[.5,.28]],observe(p,t){
      if(t===55 && disturb)p.disturb(kind);
      trace.push({ease:p.easing,speed:p.ball.speed,command:p.queue.at(-1)});
    }},axis);
    assert.ok(result.targets===1 && result.retries===0 && result.contacts===0);
    return trace;
  }
  approach(muted,false,true);
  assert.equal(muted.last,null);
  approach(memory,true,true);
  const mark=memory.last;
  assert.ok(mark.strength>.4);
  const withMark=approach(memory,true,false);
  assert.equal(memory.last,mark);
  memory.clear();
  const erased=approach(memory,true,false);
  const t=withMark.findIndex(x=>x.ease);
  assert.ok(t>0 && !erased.some(x=>x.ease));
  assert.deepEqual(withMark.slice(0,t),erased.slice(0,t));
  assert.notDeepEqual(withMark[t].command,erased[t].command);
  const at=t+20;
  console.log(seed,kind,t,mark.strength.toFixed(3),withMark[at].speed.toFixed(3),erased[at].speed.toFixed(3));
  assert.ok(withMark[at].speed<erased[at].speed);
}
