import {readFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import parent from '../mendel/kraken_curiosity.cjs';
import '../docs/style/inward-arbor.js';
import {Sea} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';

globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=()=>{throw Error('offline')};
const json=p=>JSON.parse(readFileSync(p));
const card=json(0);
const full=json('docs/kraken/inward.json');
assert.deepEqual(card,card.budget===12?{...full,interval:12,budget:12}:full);
const {nodes,plasticity}=parent.read(parent.genome);
assert.deepEqual(nodes,json('docs/kraken/birth.json').nodes);
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,plasticity);
sea.drive='arms';
function swim(angle,mode){
  sea.plasticity=mode==='parent'?plasticity:{...plasticity,arbor:{...card,
    origin:mode==='center'?'center':'edge',cut:mode==='cut'}};
  sea.reset();
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],k)=>sea.place(k,[x*a-z*b,z*a+x*b]));
  const origin=sea.massCenter;
  let mid,work=0,low=sea.energy,start,stop;
  for(let t=0;t<800;t++){
    if(t===73)start=sea.save();
    sea.step();
    assert.equal(sea.cmd.jet,0);
    if(t===160)stop=sea.save();
    if(t===399)mid=sea.massCenter;
    work+=sea.effort;
    low=Math.min(low,sea.energy);
  }
  const distance=p=>Math.hypot(...sea.massCenter.map((v,k)=>v-p[k]));
  const result={net:distance(origin),late:distance(mid),work,low,meals:sea.meals};
  const births=sea.brain.arbor?.state.births??[];
  assert.equal(births.length,mode==='parent'?0:card.budget);
  if(angle===0){
    sea.restore(start);
    for(let i=73;i<=160;i++)sea.step();
    assert.deepEqual(sea.save(),stop);
  }
  return {angle,mode,result,births};
}
for(const angle of [0,.37,-.61,.19,-.48,.82]){
  const base=swim(angle,'parent');
  console.log(JSON.stringify(base));
  for(const mode of ['edge','center','cut']){
    const row=swim(angle,mode);
    if(mode==='cut')assert.deepEqual(row.result,base.result);
    console.log(JSON.stringify(row));
  }
}
sea.close();
