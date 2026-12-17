import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import mendel from '../mendel/kraken_reward.cjs';
import {Sea} from '../docs/kraken/free.js';
import {sample,organ} from '../docs/kraken/reward.js';
import load from '../docs/tentacle/mujoco.js';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const genome=json(process.argv[2]),angle=Number(process.argv[3]);
const {nodes,plasticity:g}=mendel.read(genome);
const {reward,...parent}=g;
assert.deepEqual(nodes,json('docs/kraken/birth.json').nodes);
if(genome.version===2)assert.deepEqual(reward,json('docs/kraken/reward.json'));
assert.deepEqual(parent,{...json('docs/kraken/plasticity.json'),glands:json('docs/kraken/glands.json')});
for(const patch of [{turn:1},{half:0},{limit:4}])
  assert.throws(()=>mendel.read({...genome,reward:{...reward,...patch}}));
function probe(path){
  const o=organ();
  let sum=0;
  for(let t=0;t<200;t++){sample(o,reward,path(t),true);sum+=o.level;}
  sample(o,reward,[1,2],false);
  assert.deepEqual(o,organ());
  return sum;
}
const forward=probe(t=>[t*.001,0]);
assert(forward>100);
assert.equal(forward,probe(t=>[0,-t*.001]));
assert.equal(probe(t=>[0,0]),0);
assert.equal(probe(t=>[Math.sin(2*Math.PI*(t%50)/50),0]),0);
for(const period of [24,25,26,50,75,100,150,200]){
  const o=organ();
  let total=0,late=0;
  for(let t=0;t<1000;t++){
    sample(o,reward,[.02*Math.sin(t*2*Math.PI/period),0],true);
    total+=o.level;
    if(t>=500)late+=o.level;
  }
  if(genome.version===2)assert(late<1e-10);
  else if(period===100)assert(total/1000>.3);
}
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,g);
sea.drive='arms';
function run(mode,dose){
  sea.plasticity=mode==='parent'?parent:g;
  sea.reset();
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],k)=>sea.place(k,[x*a-z*b,z*a+x*b]));
  const origin=sea.massCenter, trace=[];
  let sum=0,work=0,peak=0,mid,checkpoint;
  if(mode==='blocked')sea.brain.cut.blockReward=true;
  if(mode==='constant')sea.brain.cut.dose=dose;
  for(let t=0;t<800;t++){
    sum+=sea.brain.reward?.level??0;
    sea.step();
    assert.equal(sea.cmd.jet,0);
    work+=sea.effort;
    const level=sea.brain.reward?.level??0;
    peak=Math.max(peak,level);
    if(t===399)mid=sea.massCenter;
    if(t===759&&mode==='live')checkpoint=sea.save();
    if(t%50===49)trace.push([...sea.massCenter,level]);
  }
  const weights=sea.brain.lobes.flatMap(l=>l.contacts?.flat().map(c=>Math.abs(c.change))??[0]);
  const dist=p=>Math.hypot(...sea.massCenter.map((v,k)=>v-p[k]));
  const result={trace,net:dist(origin),late:dist(mid),work,meals:sea.meals,
    mean:sum/800,peak,maxChange:Math.max(...weights)};
  if(mode==='live'){
    const end=sea.save();
    sea.restore(checkpoint);
    for(let i=0;i<40;i++)sea.step();
    assert.deepEqual(sea.save(),end);
    assert(result.maxChange>0);
  }
  return result;
}
const live=run('live'),blocked=run('blocked'),base=run('parent'),constant=run('constant',live.mean);
assert.equal(blocked.maxChange,0);
for(const key of ['net','late','work','meals'])assert.equal(blocked[key],base[key]);
assert.deepEqual(blocked.trace.map(r=>r.slice(0,2)),base.trace.map(r=>r.slice(0,2)));
// A hand or the old jet must clear the signal before the first plastic update.
for(const mode of ['held','jet','silent','freeze']){
  sea.reset();
  sea.drive=mode==='jet'?'jet':'arms';
  if(mode==='held')sea.hand={i:0,k:0,p:sea.arms[0][0],load:0};
  sea.brain.reward.level=.8;
  sea.brain.cut.freeze=mode==='freeze';
  const c=sea.brain.lobes[0].contacts.flat()[0];
  c.trace=.5;
  sea.step(mode==='silent');
  assert.equal(c.change,0);
  if(mode!=='freeze')assert.equal(sea.brain.reward.level,0);
}
sea.close();
assert.equal(attempts,0);
console.log(JSON.stringify({angle,live,blocked,base,constant}));
