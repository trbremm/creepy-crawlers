import {test} from 'node:test';
import assert from 'node:assert/strict';
import {plan,rebuild} from './hive_school.mjs';

const score=(mask,places)=>({mask,places,stalls:0});
test('a change only in the target observation changes the next class',()=>{
  const warm=score(0,12);
  assert.equal(plan([warm,score(7,7)]).next,6);
  assert.equal(plan([warm,score(7,8)]).next,1);
  assert.equal(plan([warm,{...score(7,8),stalls:13}]).next,6);
});
test('failure descends and a success changes which branch is tested',()=>{
  const root=[score(0,10),score(7,4)];
  assert.deepEqual(plan([...root,score(6,5)]).path,[7,6,4]);
  const a=[...root,score(6,10),score(5,5)];
  assert.deepEqual(plan(a).path,[7,5,1]);
  assert.equal(plan([...a,score(1,7)]).next,7);
  const conflict=plan([...a,score(1,7),score(7,12)]);
  assert.equal(conflict.status,'conflict');
  assert.equal(conflict.next,null);
});
test('frozen review distinguishes every allowed cause and rejects bad inputs',()=>{
  for(let m=0;m<9;m++){
    const rows=Array.from({length:8},(_,i)=>score(i,(m&i)===m?1:12));
    const review=plan(rows,true);
    assert.deepEqual(review.candidates,[m]);
    assert.equal(review.next,null);
    assert.throws(()=>plan(rows));
  }
  for(const a of [score(8,10),score(1,0),score(1,NaN)])assert.throws(()=>plan([a]));
});
test('the frozen diagnosis changes the actual school and can abstain',()=>{
  const data=m=>Array.from({length:8},(_,i)=>score(i,(m&i)===m?4:10));
  assert.deepEqual(rebuild(data(5)).schedule,[0,1,5,7,7,7]);
  assert.deepEqual(rebuild(data(1)).schedule,[0,1,5,7,7,7]);
  assert.deepEqual(rebuild(data(6)).schedule,[0,2,6,7,7,7]);
  assert.equal(rebuild(data(8)).schedule,null);
  assert.equal(rebuild(data(5).slice(1)).schedule,null);
});
