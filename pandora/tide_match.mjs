import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {returns} from '../volumes/cord-return.mjs';
const {g,body,seed,training,tests}=JSON.parse(readFileSync(0,'utf8'));
const learner=returns(g);
for(const v of training)learner.observe(v);
learner.gap();
const saved=learner.save();
const brains=[{}, {erase:true}, {vent:true}].map(c=>returns(g,saved,{...c,freeze:true}));
const events=[];
for(let i=0;i<tests.stay.length;i+=13){
  const pair=[];
  for(const rows of [tests.stay,tests.revert]){
    // Same observed prefix by construction, including noise and rounding.
    const rolls=[...tests.stay.slice(i,i+9),...rows.slice(i+9,i+13)];
    brains.forEach(b=>b.gap());
    const results=rolls.map(v=>brains.map(b=>b.observe(v)));
    pair.push({rolls,results});
  }
  assert.deepEqual(pair[0].results.slice(0,9),pair[1].results.slice(0,9));
  events.push(...pair);
}
function report(at){
  const errors=brains.map((_,j)=>events.reduce((a,{rolls,results})=>
    a+(results[at][j].forecast-rolls[at+1])**2,0));
  const oracle=Math.min(...Array.from({length:101},(_,k)=>events.reduce((a,{rolls})=>{
    let x=rolls[0];
    for(let i=1;i<=at;i++)x+=k/100*(rolls[i]-x);
    return a+(x-rolls[at+1])**2;
  },0)));
  return {errors,oracle};
}
const first=report(8),second=report(9),third=report(10);
const pooled=Array.from({length:101},(_,k)=>events.reduce((loss,{rolls})=>{
  let x=rolls[0];
  for(let i=1;i<=10;i++){
    x+=k/100*(rolls[i]-x);
    if(i>=8)loss+=(x-rolls[i+1])**2;
  }
  return loss;
},0));
console.log(JSON.stringify({body,seed,pairs:events.length/2,first,second,third,
  pooled:{oracle:Math.min(...pooled),errors:brains.map((_,j)=>
    first.errors[j]+second.errors[j]+third.errors[j])}}));
