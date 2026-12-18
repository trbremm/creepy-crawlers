import {readFileSync,writeFileSync} from 'node:fs';
import {Socket} from 'node:net';
import assert from 'node:assert/strict';
import {observer} from '../cajal/observer.mjs';
import mendel from '../mendel/kraken_material.cjs';
import {Sea} from '../docs/kraken/free.js';
import load from '../docs/tentacle/mujoco.js';
import {deform} from '../docs/kraken/material.js';
import {createHash} from 'node:crypto';
let attempts=0;
globalThis.fetch=globalThis.WebSocket=Socket.prototype.connect=function denied(){
  attempts++; throw Error('Disconnected');
};
const json=p=>JSON.parse(readFileSync(p));
const folder=process.argv[2],id=Number(process.argv[3]),angle=[0,.37,-.29][id];
const genome=json(folder+'/genome.json');
assert.throws(()=>mendel.read({...genome,gain:2}));
const {nodes,plasticity}=mendel.read(genome);
const sea=new Sea(await load(),json('docs/tentacle/tent.json').xml[8],nodes,plasticity);
const groups=json(0);
sea.drive='arms';
function start(mode){
  sea.reset();
  const a=Math.cos(angle),b=Math.sin(angle);
  sea.food.forEach(([x,z],i)=>sea.place(i,[a*x-b*z,b*x+a*z]));
  sea.mj.mj_forward(sea.m,sea.d);
  sea.brain.cut[mode]=true;
}
const digest=()=>createHash('sha256').update(JSON.stringify(sea.save())).digest('hex');
const cells=()=>sea.brain.lobes.flatMap(l=>l.material);
const values=()=>sea.brain.lobes.flatMap(l=>l.history[0]);
const result={angle},tape=[],film=[];
for(const mode of ['full','elasticOnly','rigid']){
  start(mode);
  const [x,z]=sea.massCenter;
  let saved,check;
  for(let t=0;t<2800;t++){
    sea.step();
    assert.equal(sea.cmd.jet,0);
    if(t===599)saved=sea.save();
    if(t===649)check=digest();
    if(mode==='full'){
      tape.push(values());
      if(t%2===1&&t<800)film.push({center:sea.center,arms:sea.arms,angle:sea.d.qpos[2],food:sea.food,
        bend:cells().map(m=>m.bend),rest:cells().map(m=>m.rest)});
    }
  }
  const [u,v]=sea.massCenter;
  result[mode]={digest:digest(),net:Math.hypot(u-x,v-z),meals:sea.meals,energy:sea.energy,
    written:cells().filter(m=>m.rest!==0).length};
  if(mode==='full'){
    result.rest=cells().map(m=>m.rest);
    const final=sea.save();
    // Same body and history. Relax only the material before reading, block new writes.
    for(const key of ['retained','erased']){
      sea.restore(final);
      sea.brain.cut.holdMaterial=true;
      for(const m of cells())m.bend=m.rest=key==='retained'?m.rest:0;
      const motor=[];
      for(let j=0;j<50;j++){sea.step();motor.push(sea.cmd.torque.flat());}
      result[key]=motor;
    }
  }else assert.equal(result[mode].written,0);
  sea.restore(saved);
  sea.brain.cut[mode]=true;
  for(let t=0;t<50;t++)sea.step();
  assert.equal(digest(),check);
}
sea.close();
assert.equal(attempts,0);
// Cajal is isolated from the swimmer. Only anonymous spans enter each viewer.
result.eyes=groups.map(g=>{
  const eye=observer(g,180);
  for(let i=0;i<240;i++){
    eye.choose();
    const block=tape.slice(10*i,10*i+10);
    eye.observe(block[0].map((_,k)=>{
      const x=block.map(r=>r[k]);
      return Math.max(...x)-Math.min(...x);
    }),i);
  }
  return {seed:g.seed,rows:eye.rows};
});
const ms=Array.from({length:256},()=>({bend:0,rest:0}));
for(const row of tape)row.forEach((v,j)=>deform(ms[j],v));
assert.deepEqual(ms.map(m=>m.rest),result.rest);
for(let t=0;t<100;t++)ms.forEach(m=>deform(m,0));
assert.deepEqual(ms.map(m=>m.rest),result.rest);
assert.ok(ms.every(m=>Math.abs(m.bend-m.rest)<1e-9));
writeFileSync(folder+'/run'+id+'.json',JSON.stringify(result)+'\n');
writeFileSync(folder+'/tape'+id+'.bin',new Uint8Array(new Float64Array(tape.flat()).buffer));
if(!id)writeFileSync(folder+'/film.json',JSON.stringify(film));
console.log(id,result.full,result.elasticOnly,result.rigid);
