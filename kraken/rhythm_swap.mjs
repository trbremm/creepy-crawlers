import {readFileSync,writeFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';

import mendel from '../mendel/kraken_rhythm.cjs';
import {Sea} from '../docs/kraken/free.js';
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
const rows=[];
const learned=json(folder+'/live'+id+'.json').weights;
for(const shift of [0,1,2]){
  // Each cell retains exactly the same weights and DC sum.
  const g=learned.map(w=>w.map((_,j)=>w[(j+shift)%3]));
  start('readOnly',g);
  let prev,changes=0,power=0;
  const [x,z]=sea.massCenter;
  for(let t=0;t<800;t++){
    sea.step();
    const a=sea.brain.lobes.flatMap(l=>l.history[0]);
    if(t>=400)for(let k=0;k<256;k++){
      if(a[k]*prev[k]<0)changes++;
      power+=a[k]*a[k];
    }
    prev=a;
  }
  const rest=cells().map(m=>m.rest);
  const sat=rest.filter(v=>Math.abs(v)>=.34999).length;
  if(!shift)assert.equal(sat,json(folder+'/readOnly'+id+'.json').stats[15].sat);
  rows.push({shift,sat,rest,changes:changes/102400,rms:Math.sqrt(power/102400),net:Math.hypot(sea.massCenter[0]-x,sea.massCenter[1]-z)});
}
sea.close();
assert.equal(attempts,0);
writeFileSync(folder+'/swap'+id+'.json',JSON.stringify(rows)+'\n');
console.log(id,rows.map(r=>[r.shift,r.sat,r.changes,r.rms]));
