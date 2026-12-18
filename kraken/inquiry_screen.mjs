// Design calibration only, never supplied to a learner.
import mendel from '../mendel/kraken_rhythm.cjs';
import {readFileSync} from 'node:fs';
import {tank,stream} from './inquiry_world.mjs';
import {sense} from '../volumes/inquiry.mjs';
const seed=149,body=mendel.read({...JSON.parse(readFileSync('kraken/results/rhythm-v1/genome.json')),seed});
const t=await tank(body,seed),rng=stream(2375);
const records=[];
for(let i=0;i<2400;i++){
  if(i%60===0){
    t.sea.reset();t.sea.drive='arms';
    const a=6.28*rng();
    t.sea.food.forEach(([x,z],i)=>t.sea.place(i,[Math.cos(a)*x-Math.sin(a)*z,Math.sin(a)*x+Math.cos(a)*z]));
    t.sea.mj.mj_forward(t.sea.m,t.sea.d);
    const n=10+Math.floor(rng()*20);
    for(let k=0;k<n;k++)t.run(0,{},()=>{});
  }
  const source=Math.floor(rng()*8);
  const x=t.run(source,{4:16+8*rng(),9:35},()=>{});
  const read=k=>Array.from({length:8},(_,j)=>sense(x.slice(k,k+5).map(v=>v[j])));
  records.push([source,...read(0),...read(5)]);
}
t.close();console.log(JSON.stringify(records));
