import {readFileSync,writeFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';

import mendel from '../mendel/kraken_rhythm.cjs';
import {Sea,angles} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';

let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const folder=process.argv[2],id=Number(process.argv[3]),angle=[0,.37,-.29][id];
const genome={...json(folder+'/genome.json'),seed:[11,29,47][id]};
assert.throws(()=>mendel.read({...genome,target:1}));
const {nodes,plasticity}=mendel.read(genome);
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,plasticity);

sea.drive='arms';

const cells=()=>sea.brain.lobes.flatMap(l=>l.material);

function start(mode,learned){
  sea.reset();
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],i)=>sea.place(i,[a*x-b*z,b*x+a*z]));
  sea.mj.mj_forward(sea.m,sea.d);
  if(mode==='readOnly')sea.brain.lobes.flatMap(l=>l.rhythm).forEach((c,j)=>c.weights=learned[j].slice());
  sea.brain.cut[mode]=true;
}
const learned=json(folder+'/live'+id+'.json').weights;
const {held}=json('kraken/results/active-v1/normal.json');
const results={};
for(const mode of id?['learned']:['learned','zero']){
  const g=mode==='learned'?learned:learned.map(()=>[0,0,0]);
  const rows=[];
  for(const [arm,delta,r] of held){
    start('readOnly',g);
    sea.foodCount=1;
    for(let i=1;i<8;i++)sea.place(i,[20+i,20]);
    const a=angles[arm]+delta;
    sea.place(0,[r*Math.cos(a),r*Math.sin(a)]);
    sea.mj.mj_forward(sea.m,sea.d);
    let streak=0,longest=0;
    for(let t=0;t<120;t++){
      sea.step();
      const touch=sea.last.touch.some(row=>row.some(Boolean));
      if(!t)assert.ok(!touch);
      streak=touch?streak+1:0;
      longest=Math.max(longest,streak);
    }
    rows.push(longest);
  }
  results[mode]=rows;
  console.log(id,mode,rows.filter(n=>n>=25).length);
}
sea.close();
assert.equal(attempts,0);
writeFileSync(folder+'/reach'+id+'.json',JSON.stringify(results)+'\n');
