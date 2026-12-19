import {readFileSync,createReadStream} from 'node:fs';
import {createInterface} from 'node:readline';
import {pair} from '../volumes/hemispheres.mjs';
import {align} from '../volumes/compass-ink.mjs';
import assert from 'node:assert/strict';

const {board,practice}=JSON.parse(readFileSync(0,'utf8'));
board.body.ink.rate=0;
const frozen=pair(board,practice,{rebid:true,offset:true,reverse:true,express:true});
const writes=new Map(),commands=new Map();
let sample;
for await(const line of createInterface({crlfDelay:Infinity,input:createReadStream(process.argv[2])})){
  const r=JSON.parse(line);
  if(r.event==='session')assert.equal(r.protocol,'compass-cord-1-reverse');
  if(r.event==='sample')sample=r.sample;
  if(r.event!=='command')continue;
  assert.ok(sample.light.panel);
  const c=frozen.step(sample),m=r.requested.mind;
  assert.equal(c.mind.action,m.action);
  assert.ok(Math.abs(c.heading-r.requested.heading)<1e-8);
  assert.deepEqual(c.mind.ink.rgb,m.ink.rgb);
  commands.set(m.ink.id,{frozen:c.mind.ink.line,heading:c.heading});
  const lamp=m.lamp.applied;
  if(lamp)writes.set(lamp.id,{...commands.get(lamp.id),actual:lamp.line});
}
const a=[...writes.values()];
assert.ok(a.length>=400);
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
for(const group of [a.slice(0,200),a.slice(-200),a]){
  const score=(k,d=0)=>mean(group.map((r,i)=>align(r[k],group[(i+d)%group.length].heading)));
  console.log({n:group.length,actual:score('actual'),frozen:score('frozen'),shift:score('actual',89)});
}
