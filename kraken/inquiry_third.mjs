// Synthetic counterexample only. The first two candidates have identical
// replies. Only a weaker third candidate can be separated by a purchase.
import {question,answer,teach} from '../volumes/inquiry.mjs';
import reader from '../mendel/inquiry.cjs';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const parent=JSON.parse(readFileSync('kraken/results/rhythm-v1/genome.json'));
const make=distinct=>{
  const o=reader.read({parent,version:3,seed:42,floor:2,explore:.8}).organ;
  for(const [label,x] of [0,.5,1,20].entries()){
    for(const ask of [0,1])teach(o,{x:[x,0],ask},distinct&&label===2&&ask===0?20:0,0,label);
  }
  return o;
};
const control=make(false),changed=make(true);
const q=o=>question(o,[0,0],.1,false);
const a=q(control),b=q(changed),c=q({...changed,compact:true});
assert.deepEqual(a.d,b.d);
assert.deepEqual(a.pred[0].slice(0,2),b.pred[0].slice(0,2));
assert.deepEqual([a.ask,b.ask,c.ask],[-1,0,-1]);
assert.equal(answer(changed,b,20),2);
assert.equal(answer(changed,c,null),0);
console.log(JSON.stringify({control:a.values,full:b.values,compact:c.values}));
