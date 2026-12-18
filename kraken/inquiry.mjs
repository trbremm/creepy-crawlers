import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import reader from '../mendel/inquiry.cjs';
import {question,answer,teach,sense,sample,reply} from '../volumes/inquiry.mjs';
import {tank,stream} from './inquiry_world.mjs';
const {genome,train,test,fixture,layout,price,span=4,episodes=false}=JSON.parse(readFileSync(0));
assert.throws(()=>reader.read({...genome,labels:[1,2,5,6]}));
const body=reader.read(genome);
const t=await tank(body,layout);
const {targets,ports}=fixture;
assert.equal(new Set([...targets,...ports]).size,8);
let o=body.organ;
const bridge=ports.length>=5;
assert.equal(bridge,!!o.bridge);
const ratio=genome.version===4;
const digest=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
function run(trial,school){
  const {label,forces}=trial;
  if(trial.birth){
    t.sea.reset();t.sea.drive='arms';
    const a=trial.phase;
    t.sea.food.forEach(([x,z],i)=>t.sea.place(i,[Math.cos(a)*x-Math.sin(a)*z,Math.sin(a)*x+Math.cos(a)*z]));
    t.sea.mj.mj_forward(t.sea.m,t.sea.d);
    for(let n=0;n<trial.warm;n++)t.run(0,{},()=>{});
  }
  const trace=[[],[],[],[]];
  let q;
  const frame=t.run(targets[label],forces,(k,v)=>{
    if(k<=4){
      for(const j of [0,1])trace[j].push(v[ports[j]]);
      if(k===4)q=question(o,trace.slice(0,2).map(sense),price,school);
    }else if(q.ask>=0)trace[q.ask+2].push(sample(v,q.ask,ports,bridge,ratio));
  });
  assert.equal(trace[2].length+trace[3].length,q.ask<0?0:5);
  const reading=q.ask<0?null:reply(trace[q.ask+2],ratio);
  const report=answer(o,q,reading);
  if(school){
    teach(o,q,reading,report,label);
    return;
  }
  // Score other apertures on captured traces after commitment. No feedback.
  const optional=[0,1].map(j=>reply(frame.slice(5).map(v=>sample(v,j,ports,bridge,ratio)),ratio));
  const alternatives=optional.map((y,ask)=>answer(o,{...q,ask},y));
  assert.equal(report,q.ask<0?q.first:alternatives[q.ask]);
  return {label,first:q.first,rival:q.rival,ask:q.ask,report,alternatives,
    x:q.x,optional,overlap:q.overlap,values:q.values};
}
function sequence(seed,n){
  const rng=stream(seed);
  if(episodes){
    const init=stream(seed+113);
    return Array.from({length:n},(_,i)=>({birth:i%60===0,phase:init()*6.28,
      warm:10+Math.floor(init()*20),label:Math.floor(4*rng()),forces:{4:20-span+2*span*rng(),9:35}}));
  }
  return Array.from({length:n},()=>({label:Math.floor(4*rng()),forces:{4:20-span+2*span*rng(),9:35}}));
}
const lessons=sequence(layout*333+1,train),exam=sequence(layout*523+7,test);
for(let i=0;i<train;i++){
  if(i===311){
    const checkpoint={o:structuredClone(o),world:t.sea.save()};
    for(let k=i;k<i+5;k++)run(lessons[k],true);
    const expected=digest([o,t.sea.save()]);
    o=checkpoint.o;t.sea.restore(checkpoint.world);
    for(let k=i;k<i+5;k++)run(lessons[k],true);
    assert.equal(digest([o,t.sea.save()]),expected);i+=4;
  }else run(lessons[i],true);
}
const fixed=digest(o);
const prefix=episodes?exam.splice(0,11).map(x=>run(x,false)):[];
const restart=t.sea.save();
const rows=exam.map(x=>run(x,false));
assert.equal(digest(o),fixed);
const end=t.sea.save();
t.sea.restore(restart);
assert.deepEqual(exam.slice(0,8).map(x=>run(x,false)),rows.slice(0,8));
t.close();
console.log(JSON.stringify({layout,fixture,train,test,price,episodes,o,rows:prefix.concat(rows),fixed,body:digest(end)}));
