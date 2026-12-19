// Isolate the same prediction update that runs in the swimmer. Hold the
// pressure and nested inputs fixed except for a controlled outcome pulse.
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_questions.cjs';
import {join} from '../docs/kraken/questions.mjs';
import {update,tissue} from '../docs/kraken/forecast.js';
import {empty} from '../docs/kraken/nest.mjs';
const parent=JSON.parse(readFileSync('kraken/results/childhood-v1/genome.json'));
const genome={version:Number(process.argv[2]??1),parent,depth:48,rate:.45};
for(const invalid of [{target:26},{depth:0},{rate:0},{rate:Infinity}])
  assert.throws(()=>mendel.read({...genome,...invalid}));
const {plasticity:p}=mendel.read(genome);
const zeros=n=>Array(n).fill(0);
const born=()=>p.ring.sectors.map(()=>({learn:tissue(p.depth),tree:p.nest.layout.map(empty),
  odor:{fast:zeros(9)},field:zeros(p.ring.sites.length),fluid:{fast:0,slow:0}}));
function tick(lobes,cue,outcome,cut={}){
  const field=lobes[0].field;
  const raw=lobes.map((l,i)=>{
    const a=p.ring.sectors[i];
    const at=k=>typeof outcome==='function'?outcome(i,k):outcome;
    field[a.eye]=cue;
    field[a.prediction]=0;
    field[a.up]=at(47);
    l.tree.forEach((v,k)=>{v.x[0]=at(32+k);v.error=v.x[0]-v.forecast;v.forecast=0});
    return zeros(32).map((_,k)=>at(k));
  });
  update(lobes,raw,p,cut);
  return lobes.flatMap(l=>[...l.learn.map(v=>v.forecast),...l.tree.map(v=>v.forecast),l.questions.pending]);
}
function train(delay,sign,cut={}){
  const l=born();
  for(let t=0;t<70;t++)tick(l,t===1?1:0,t===delay+1?sign*.5:0,cut);
  return l;
}
function probe(l,delay,cut={}){
  let y;
  for(let t=0;t<delay;t++)y=tick(l,t===0?1:0,0,{freeze:true,...cut});
  const pending=y.filter((_,k)=>k%48===47);
  tick(l,0,0,cut);
  p.ring.sectors.forEach((s,i)=>assert.equal(l[0].field[s.prediction],pending[i]));
  return y;
}
for(const [delay,sign] of [[6,1],[17,-1]]){
  const l=train(delay,sign);
  const copy=JSON.parse(JSON.stringify(l));
  const y=probe(l,delay);
  assert.deepEqual(probe(copy,delay),y);
  assert.equal(y.length,384);
  assert.ok(y.every(v=>v*sign>.05));
  for(const z of [probe(train(delay,sign),delay,{noAssociation:true}),
    probe(train(delay,sign,{freeze:true}),delay)])assert.ok(z.every(v=>Math.abs(v)<1e-8));
  console.log(delay,sign,y.length,Math.min(...y.map(Math.abs)));
}
const broken=born();
tick(broken,0,0);
broken[3].questions.rows.pop();
assert.throws(()=>tick(broken,0,0),/Missing projection/);


// Distinct values across adjacent questions, plus silent neighbors.
const pattern=(i,k)=>((i*3+k*7)%5-2)*.2;
const mix=born();
for(let t=0;t<70;t++)tick(mix,t===1?1:0,t===9?pattern:0,{freeze:t>9});
probe(mix,8).forEach((v,j)=>{
  const [a,b]=join(1,1,genome.depth);
  const energy=genome.version===3?[1+a*a,b*b]:[genome.version===2?1+1/25:2];
  const response=energy.reduce((s,v)=>s+v/(v+.01),0);
  const target=pattern(Math.floor(j/48),j%48);
  assert.ok(Math.abs(v-Math.tanh(.45*target*response))<1e-6,JSON.stringify({j,v,target,response}));
});
console.log('Mixed addresses passed');
