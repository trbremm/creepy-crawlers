import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import load from '../docs/tentacle/mujoco.js';
import {Sea,crossflow} from '../docs/kraken/free.js';
const json=p=>JSON.parse(readFileSync(p));
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],json('docs/kraken/birth.json').nodes);
const {m,d,mj,ids}=sea;
for(let j=0;j<67;j++){
  d.qpos[j]=.5*Math.sin(j+1);
  d.qvel[j]=2*Math.cos(.7*j);
}
const eps=1e-6;
function points(dt){
  for(let j=0;j<67;j++)d.qpos[j]+=dt*d.qvel[j];
  mj.mj_forward(m,d);
  return [...d.xipos];
}
const x=points(-eps),y=points(2*eps);
points(-eps);
const loss=crossflow(d,ids,12,24);
let measured=0;
for(const b of ids.flat()){
  const work=[0,2].reduce((s,j)=>s+d.xfrc_applied[b*6+j]*(y[b*3+j]-x[b*3+j])/(2*eps),0);
  assert(work<=1e-7);
  measured-=work;
}
assert(Math.abs(measured-loss)<1e-5);
const results={loss,measured};
for(const drive of ['arms','off','jet']){
  sea.drive=drive;sea.reset();
  const origin=sea.massCenter;
  const path=[];
  for(let i=0;i<800;i++){
    sea.step();
    if(drive!=='jet'){
      assert.equal(sea.cmd.jet,0);
      assert.equal(sea.cmd.steer,0);
      assert(d.xfrc_applied.slice(6,12).every(v=>v===0));
    }
    if(i%50===49)path.push(Math.hypot(...sea.massCenter.map((v,k)=>v-origin[k])));
  }
  const state=sea.save();
  results[drive]={path,energy:sea.energy,meals:sea.meals};
  for(let i=0;i<20;i++)sea.step();
  const later=sea.save();
  sea.drive=drive==='jet'?'arms':'jet';
  sea.restore(state);
  assert.equal(sea.drive,drive);
  for(let i=0;i<20;i++)sea.step();
  assert.deepEqual(sea.save(),later);
}
console.log(JSON.stringify(results,null,2));
sea.close();
